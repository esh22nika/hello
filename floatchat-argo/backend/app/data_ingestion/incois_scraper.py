"""
INCOIS scraper:
  - Downloads HTML pages and binary datasets (.nc, .csv, .pdf, .zip, .xlsx).
  - Stores metadata into MongoDB (default: mongodb://localhost:27017).
  - Optionally uploads files to S3/MinIO when S3 env vars provided.
  - Provides FastAPI endpoints to trigger scrape and list files/docs.

Usage examples:
  # run scraper via CLI
  python app/data_ingestion/incois_scraper.py --max-pages 8 --download-thredds

  # run as API
  uvicorn app.data_ingestion.incois_scraper:app --reload --port 8002
  GET  /crawl?max_pages=8&download_thredds=1

Environment:
  - MONGODB_URI (optional, default mongodb://localhost:27017)
  - MONGODB_DB (optional, default "floatchat")
  - S3_ENDPOINT, S3_KEY, S3_SECRET, S3_BUCKET (optional to push files to MinIO/S3)
"""

import argparse
import asyncio
import logging
import os
import json
from pathlib import Path
from datetime import datetime
from typing import List, Optional
from urllib.parse import urljoin, urlparse

import aiohttp
from bs4 import BeautifulSoup
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

# Async Mongo client
try:
    import motor.motor_asyncio as motor
except Exception:
    raise RuntimeError("Install motor: pip install motor") from None

# Optional S3 upload (MinIO)
try:
    import boto3
    from botocore.exceptions import ClientError
except Exception:
    boto3 = None

# -----------------------
# Config / paths / env
# -----------------------
BASE_URL = os.environ.get("INCOIS_BASE_URL", "https://incois.gov.in")
RAW_DIR = Path(os.environ.get("INCOIS_RAW_DIR", "data/raw/incois_web"))
HTML_DIR = RAW_DIR / "html"
FILES_DIR = RAW_DIR / "files"
PROCESSED_DIR = Path(os.environ.get("INCOIS_PROCESSED_DIR", "data/processed"))
JSONL_OUT = PROCESSED_DIR / "incois_documents.jsonl"

for d in [RAW_DIR, HTML_DIR, FILES_DIR, PROCESSED_DIR]:
    d.mkdir(parents=True, exist_ok=True)

MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.environ.get("MONGODB_DB", "floatchat")
MONGODB_COLLECTION = os.environ.get("MONGODB_COLLECTION", "incois_files")

S3_ENDPOINT = os.environ.get("S3_ENDPOINT")      # e.g. http://localhost:9000
S3_KEY = os.environ.get("S3_KEY")
S3_SECRET = os.environ.get("S3_SECRET")
S3_BUCKET = os.environ.get("S3_BUCKET", "incois-data")
S3_REGION = os.environ.get("S3_REGION", "us-east-1")

# Acceptable binary extensions to save
BINARY_EXTS = {".nc", ".zip", ".pdf", ".csv", ".xlsx", ".tar", ".gz"}

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s:%(name)s:%(message)s")
log = logging.getLogger("INCOIS-Scraper")

# -----------------------
# Helper utils
# -----------------------
def safe_filename(url: str) -> str:
    u = urlparse(url)
    name = u.path.replace("/", "_").strip("_")
    if u.query:
        name += "__" + u.query.replace("=", "_").replace("&", "_")
    # limit length
    return (name[:200] or "file")

async def stream_download(session: aiohttp.ClientSession, url: str, dest: Path, chunk_size: int = 1 << 20, timeout: int = 120) -> bool:
    """
    Stream large file to disk. Skip if file exists and size matches 'Content-Length' header.
    Returns True if file saved or already present, False otherwise.
    """
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        # Try HEAD to get content-length (some servers block HEAD)
        try:
            async with session.head(url, timeout=30) as head:
                if head.status == 200:
                    cl = head.headers.get("Content-Length")
                    if cl and dest.exists() and dest.stat().st_size == int(cl):
                        log.info(f"Skip download (exists & size ok): {dest}")
                        return True
        except Exception:
            pass

        async with session.get(url, timeout=timeout) as resp:
            if resp.status != 200:
                log.warning(f"Bad status {resp.status} for {url}")
                return False
            # write stream
            with open(tmp, "wb") as fh:
                async for chunk in resp.content.iter_chunked(chunk_size):
                    fh.write(chunk)
            tmp.replace(dest)
            log.info(f"Saved dataset {dest}")
            return True
    except Exception as e:
        log.warning(f"Download failed {url}: {e}")
        if tmp.exists():
            try:
                tmp.unlink()
            except Exception:
                pass
        return False

def extract_links(html: str, base: str) -> List[str]:
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("http"):
            links.append(href.split("#")[0])
        elif href.startswith("/"):
            links.append(urljoin(base, href))
        else:
            links.append(urljoin(base, href))
    return links

def compact_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    text = soup.get_text(separator=" ", strip=True)
    # compact multiple spaces
    return " ".join(text.split())

# -----------------------
# Storage helpers: Mongo & optional S3
# -----------------------
mongo_client = motor.AsyncIOMotorClient(MONGODB_URI)
mongo_db = mongo_client[MONGODB_DB]
mongo_col = mongo_db[MONGODB_COLLECTION]

s3_client = None
if boto3 and S3_ENDPOINT and S3_KEY and S3_SECRET:
    s3_client = boto3.client(
        "s3",
        aws_access_key_id=S3_KEY,
        aws_secret_access_key=S3_SECRET,
        endpoint_url=S3_ENDPOINT,
        region_name=S3_REGION,
    )
    # ensure bucket exists (best effort)
    try:
        s3_client.head_bucket(Bucket=S3_BUCKET)
    except Exception:
        try:
            s3_client.create_bucket(Bucket=S3_BUCKET)
        except Exception as e:
            log.warning(f"Could not ensure S3 bucket: {e}")

async def save_metadata_record(rec: dict):
    """Write metadata to MongoDB and append JSONL for backup."""
    rec["inserted_at"] = datetime.utcnow().isoformat() + "Z"
    try:
        # use filepath or url as unique key
        filter_q = {"url": rec.get("url"), "saved_file": rec.get("saved_file")}
        await mongo_col.update_one(filter_q, {"$set": rec}, upsert=True)
    except Exception as e:
        log.warning(f"Mongo write failed: {e}")
    # append JSONL backup
    try:
        with open(JSONL_OUT, "a", encoding="utf-8") as jf:
            jf.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass

async def upload_to_s3(local_path: Path, key: Optional[str] = None) -> Optional[str]:
    """Upload to S3/MinIO; returns object key or None."""
    if not s3_client:
        return None
    if not key:
        key = safe_filename(str(local_path))
    try:
        s3_client.upload_file(str(local_path), S3_BUCKET, key)
        # generate a presigned URL valid for 24h
        url = s3_client.generate_presigned_url('get_object', Params={'Bucket': S3_BUCKET, 'Key': key}, ExpiresIn=24*3600)
        return url
    except ClientError as e:
        log.warning(f"S3 upload failed: {e}")
        return None

# -----------------------
# Scraper class
# -----------------------
DEFAULT_START = ["/OON/index.jsp"]

class INCOISScraper:
    def __init__(self, base_url: str = BASE_URL, max_pages: int = 10, concurrency: int = 6):
        self.base_url = base_url.rstrip("/")
        self.max_pages = max_pages
        self.concurrency = concurrency
        self.visited = set()
        self.to_visit = []

    async def fetch_bytes(self, session: aiohttp.ClientSession, url: str):
        try:
            async with session.get(url, timeout=30) as resp:
                if resp.status != 200:
                    log.warning(f"Bad status {resp.status} for {url}")
                    return None, resp.status, resp.headers.get("Content-Type", "")
                data = await resp.read()
                ctype = resp.headers.get("Content-Type", "")
                return data, resp.status, ctype
        except Exception as e:
            log.warning(f"Failed fetch for {url}: {e}")
            return None, None, None

    async def scrape(self, start_paths: Optional[List[str]] = None, download_thredds: bool = True, only_pattern: Optional[str] = None):
        start_paths = start_paths or DEFAULT_START
        headers = {"User-Agent": "ARGO-Hackathon-INCOIS-Scraper/1.0"}
        async with aiohttp.ClientSession(headers=headers) as session:
            for p in start_paths:
                if p.startswith("http"):
                    self.to_visit.append(p)
                else:
                    self.to_visit.append(self.base_url + "/" + p.lstrip("/"))

            docs_written = 0
            files_written = 0

            while self.to_visit and (docs_written < self.max_pages or download_thredds):
                url = self.to_visit.pop(0)
                if url in self.visited:
                    continue
                self.visited.add(url)
                log.info(f"Fetching {url}")

                data, status, ctype = await self.fetch_bytes(session, url)
                if data is None:
                    continue

                ext = Path(urlparse(url).path).suffix.lower()
                # treat binary-like content
                if ext in BINARY_EXTS or ("application/x-netcdf" in (ctype or "")) or (only_pattern and only_pattern.lower() in url.lower()):
                    fname = safe_filename(url)
                    dest = FILES_DIR / fname
                    # if we already fetched raw bytes (content) and it's a small binary, save it
                    # else stream download for large content
                    saved = False
                    try:
                        # If data length equals content-length, write directly
                        if isinstance(data, (bytes, bytearray)) and len(data) > 0:
                            with open(dest, "wb") as fh:
                                fh.write(data)
                            saved = True
                        else:
                            # fallback to streaming download
                            saved = await stream_download(session, url, dest)
                    except Exception as e:
                        log.warning(f"Could not save binary direct {url}: {e}")
                        saved = False

                    if saved:
                        files_written += 1
                        # optional S3 upload
                        s3_url = await upload_to_s3(dest)
                        rec = {
                            "url": url,
                            "saved_file": str(dest),
                            "file_size": dest.stat().st_size,
                            "content_type": ctype,
                            "s3_url": s3_url,
                        }
                        await save_metadata_record(rec)
                        log.info(f"Saved binary file {dest} ({files_written})")
                    else:
                        log.warning(f"Skipping binary (failed save): {url}")
                    continue

                # treat as HTML text
                try:
                    html = data.decode("utf-8", errors="ignore")
                except Exception:
                    html = str(data)

                # save raw html file
                safe_name = url.replace("https://", "").replace("http://", "").replace("/", "_").replace("?", "_")
                html_fname = HTML_DIR / f"{safe_name}_{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}.html"
                try:
                    html_fname.write_text(html, encoding="utf-8")
                except Exception:
                    log.debug("Could not write html file.")

                # extract compact text and save metadata
                text = compact_text(html)
                if text:
                    doc = {
                        "url": url,
                        "title": (BeautifulSoup(html,'html.parser').title.string if BeautifulSoup(html,'html.parser').title else url),
                        "scraped_at": datetime.utcnow().isoformat() + "Z",
                        "content_preview": text[:20000],
                        "saved_file": str(html_fname),
                    }
                    await save_metadata_record(doc)
                    docs_written += 1
                    log.info(f"Wrote HTML doc ({docs_written}/{self.max_pages})")

                # find links; prioritize .nc / thredds / metop / avhrr / groundstation
                links = extract_links(html, url)
                prioritized = []
                normal = []
                for l in links:
                    if l in self.visited:
                        continue
                    ll = l.lower()
                    if ".nc" in ll or "thredds" in ll or "metop" in ll or "avhrr" in ll or "groundstation" in ll or (only_pattern and only_pattern.lower() in ll):
                        prioritized.append(l)
                    else:
                        normal.append(l)
                # add prioritized first (so datasets are discovered earlier)
                self.to_visit = prioritized + normal + self.to_visit

                # optionally try immediate streaming of some prioritized dataset links (async, limited)
                if download_thredds and prioritized:
                    tasks = []
                    # limit concurrency per page
                    for link in prioritized[:6]:
                        dest = FILES_DIR / safe_filename(link)
                        if dest.exists():
                            log.info(f"Already downloaded {dest}")
                            continue
                        tasks.append(stream_download(session, link, dest))
                    if tasks:
                        await asyncio.gather(*tasks)

            log.info(f"Scrape finished. docs_written={docs_written}, files_written={files_written}")
            return {"docs_written": docs_written, "files_written": files_written}

# -----------------------
# FastAPI app
# -----------------------
app = FastAPI(title="INCOIS Scraper API")

@app.get("/crawl")
async def api_crawl(max_pages: int = Query(5), download_thredds: int = Query(1), only_pattern: Optional[str] = Query(None)):
    scraper = INCOISScraper(max_pages=max_pages)
    res = await scraper.scrape(download_thredds=bool(download_thredds), only_pattern=only_pattern)
    return JSONResponse(content=res)

@app.get("/files")
async def api_files(limit: int = Query(100)):
    docs = []
    async for doc in mongo_col.find().sort("inserted_at", -1).limit(limit):
        docs.append(doc)
    return {"count": len(docs), "items": docs}

@app.get("/local-files")
def api_local_files(limit: int = Query(100)):
    files = []
    for p in sorted(FILES_DIR.glob("*"))[:limit]:
        files.append({"file": str(p), "size": p.stat().st_size})
    return {"count": len(files), "files": files}

# -----------------------
# CLI entrypoint
# -----------------------
def main():
    parser = argparse.ArgumentParser(description="INCOIS scraper (HTML + datasets). Stores metadata in MongoDB.")
    parser.add_argument("--max-pages", type=int, default=5)
    parser.add_argument("--download-thredds", action="store_true")
    parser.add_argument("--start-paths", nargs="*", help="Start URLs or paths (relative to base)")
    parser.add_argument("--only-pattern", type=str, help="Only download links matching a substring")
    args = parser.parse_args()

    start_paths = args.start_paths if args.start_paths else None
    scraper = INCOISScraper(max_pages=args.max_pages)
    asyncio.run(scraper.scrape(start_paths, download_thredds=args.download_thredds, only_pattern=args.only_pattern))

if __name__ == "__main__":
    main()

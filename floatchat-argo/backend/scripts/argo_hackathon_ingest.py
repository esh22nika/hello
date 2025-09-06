# =====================================================================================
# FILE: backend/app/scripts/argo_hackathon_ingest.py
# PURPOSE: Hackathon-ready ARGO ingestion: metadata + sampled NetCDFs + FAISS index
# =====================================================================================

import os
import re
import json
import math
import faiss
import asyncio
import logging
import argparse
import datetime as dt
from typing import List, Dict, Any, Optional, Tuple

# Networking / parsing
import aioftp
import xarray as xr
import numpy as np

# Embeddings
from sentence_transformers import SentenceTransformer
import torch

# -----------------------------
# Logging
# -----------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s:%(name)s:%(message)s",
)
log = logging.getLogger("ARGO-HACKATHON")

# -----------------------------
# Defaults & paths
# -----------------------------
FTP_HOST = "ftp.ifremer.fr"
ROOT_DAC = "/ifremer/argo/dac"

DATA_ROOT = "./data"
NC_ROOT = os.path.join(DATA_ROOT, "raw", "argo", "netcdf")
META_ROOT = os.path.join(DATA_ROOT, "raw", "argo", "meta")
JSONL_PATH = os.path.join(DATA_ROOT, "argo_profiles.jsonl")

VEC_ROOT = os.path.join(DATA_ROOT, "vector")
FAISS_INDEX_PATH = os.path.join(VEC_ROOT, "argo_faiss.index")
FAISS_META_PATH = os.path.join(VEC_ROOT, "argo_faiss_meta.json")

os.makedirs(NC_ROOT, exist_ok=True)
os.makedirs(META_ROOT, exist_ok=True)
os.makedirs(VEC_ROOT, exist_ok=True)

# -----------------------------
# Helpers
# -----------------------------
def safe_float(x) -> Optional[float]:
    try:
        return float(x)
    except Exception:
        return None

def np_datetime_to_iso(x) -> Optional[str]:
    try:
        if isinstance(x, (np.datetime64,)):
            return np.datetime_as_string(x, timezone="UTC")
        if isinstance(x, (dt.datetime,)):
            return x.replace(tzinfo=dt.timezone.utc).isoformat()
        return str(x)
    except Exception:
        return None

def extract_ids_from_filename(fname: str) -> Tuple[Optional[str], Optional[int]]:
    m = re.search(r"[DR](\d{7})_(\d{3})\.nc$", os.path.basename(str(fname)))
    if not m:
        return None, None
    return m.group(1), int(m.group(2))

def summarize_profile_text(p: Dict[str, Any]) -> str:
    parts = []
    parts.append(f"Float {p.get('float_id','unknown')} cycle {p.get('cycle_number','?')}")
    parts.append(f"Date {p.get('date','unknown')}")
    lat, lon = p.get("latitude"), p.get("longitude")
    if lat is not None and lon is not None:
        parts.append(f"Position ({lat:.3f}, {lon:.3f})")
    if p.get("temperature"):
        t = p["temperature"]
        parts.append(f"TEMP mean {np.nanmean(t):.2f}C min {np.nanmin(t):.2f} max {np.nanmax(t):.2f}")
    if p.get("salinity"):
        s = p["salinity"]
        parts.append(f"PSAL mean {np.nanmean(s):.2f} min {np.nanmin(s):.2f} max {np.nanmax(s):.2f}")
    if p.get("pressure"):
        pr = p["pressure"]
        parts.append(f"Max depth ~ {np.nanmax(pr):.1f} dbar")
    return " | ".join(parts)

# -----------------------------
# FTP Crawler
# -----------------------------
class ArgoHackathonCrawler:
    def __init__(
        self,
        ftp_host: str = FTP_HOST,
        root_dir: str = ROOT_DAC,
        nc_root: str = NC_ROOT,
        meta_root: str = META_ROOT,
        jsonl_path: str = JSONL_PATH,
        files_per_float: int = 5,
        max_floats: int = 100,
        concurrency: int = 20,
        only_latest: bool = True,
    ):
        self.ftp_host = ftp_host
        self.root_dir = root_dir
        self.nc_root = nc_root
        self.meta_root = meta_root
        self.jsonl_path = jsonl_path
        self.files_per_float = files_per_float
        self.max_floats = max_floats
        self.semaphore = asyncio.Semaphore(concurrency)
        self.only_latest = only_latest

        # fresh run → clear JSONL
        open(self.jsonl_path, "w").close()

    async def run(self):
        profiles_written = 0

        # 1) collect DAC dirs
        async with aioftp.Client.context(self.ftp_host) as client:
            log.info("Listing DAC directories…")
            dacs = [str(p) async for p in client.list(self.root_dir) if p[1].type == "dir"]
            dacs.sort()

        floats_seen = 0
        for dac_path in dacs:
            if floats_seen >= self.max_floats:
                break

            dac_name = os.path.basename(str(dac_path).rstrip("/"))
            try:
                async with aioftp.Client.context(self.ftp_host) as client:
                    log.info(f"DAC: {dac_name}")
                    float_dirs = [str(p) async for p in client.list(dac_path) if p[1].type == "dir"]
            except Exception as e:
                log.warning(f"Skip DAC {dac_name} due to error: {e}")
                continue

            for fdir in float_dirs:
                if floats_seen >= self.max_floats:
                    break

                float_id = os.path.basename(str(fdir).rstrip("/"))
                log.info(f"🌊 Float {float_id} @ {dac_name}")

                try:
                    await self._download_float_meta(dac_name, float_id)
                except Exception as e:
                    log.debug(f"Meta fetch skipped for {float_id}: {e}")

                profiles_dir = os.path.join(str(fdir), "profiles")
                try:
                    async with aioftp.Client.context(self.ftp_host) as client:
                        nc_files = [
                            os.path.join(profiles_dir, os.path.basename(str(path)))
                            async for path, info in client.list(profiles_dir)
                            if info.type == "file" and str(path).lower().endswith(".nc")
                        ]
                except Exception as e:
                    log.warning(f"⚠️ Could not list profiles for float {float_id}: {e}")
                    continue

                if not nc_files:
                    continue

                nc_files.sort()
                if self.only_latest:
                    chosen = nc_files[-self.files_per_float :]
                else:
                    step = max(1, math.floor(len(nc_files) / self.files_per_float))
                    chosen = nc_files[::step][: self.files_per_float]

                tasks = [self._download_and_parse(dac_name, float_id, remote_nc) for remote_nc in chosen]
                results = await asyncio.gather(*tasks, return_exceptions=True)

                written_now = 0
                with open(self.jsonl_path, "a", encoding="utf-8") as f:
                    for res in results:
                        if isinstance(res, dict) and res.get("_ok"):
                            f.write(json.dumps(res["profile"], ensure_ascii=False) + "\n")
                            written_now += 1

                log.info(f"✅ {written_now}/{len(chosen)} profiles written for float {float_id}")
                profiles_written += written_now
                floats_seen += 1

        log.info(f"📦 Finished: {profiles_written} profiles total written to {self.jsonl_path}")

    async def _download_float_meta(self, dac: str, float_id: str):
        meta_dir_remote = os.path.join(self.root_dir, dac, float_id, "meta")
        os.makedirs(os.path.join(self.meta_root, dac, float_id), exist_ok=True)

        try:
            async with aioftp.Client.context(self.ftp_host) as client:
                async for path, info in client.list(meta_dir_remote):
                    if info.type == "file" and str(path).lower().endswith(".json"):
                        local_path = os.path.join(self.meta_root, dac, float_id, os.path.basename(str(path)))
                        if not os.path.exists(local_path):
                            log.info(f"🗂️  meta: {dac}/{float_id}/{os.path.basename(str(path))}")
                            await client.download(path, local_path)
        except Exception:
            pass

    async def _download_and_parse(self, dac: str, float_id: str, remote_nc_path: str) -> Dict[str, Any]:
        local_dir = os.path.join(self.nc_root, dac, float_id)
        os.makedirs(local_dir, exist_ok=True)
        local_nc_path = os.path.join(local_dir, os.path.basename(str(remote_nc_path)))

        if not os.path.exists(local_nc_path):
            try:
                async with self.semaphore:
                    async with aioftp.Client.context(self.ftp_host) as client:
                        log.info(f"⬇️  {dac}/{float_id}/{os.path.basename(str(remote_nc_path))}")
                        await client.download(remote_nc_path, local_nc_path)
            except Exception as e:
                log.warning(f"Download failed: {remote_nc_path} -> {e}")
                return {"_ok": False}

        profile = self._parse_netcdf(local_nc_path)
        if not profile:
            return {"_ok": False}

        pid, cycle = extract_ids_from_filename(local_nc_path)
        if pid and "float_id" not in profile:
            profile["float_id"] = pid
        if cycle is not None and "cycle_number" not in profile:
            profile["cycle_number"] = cycle
        profile["source"] = {"dac": dac, "float_id": float_id, "file": os.path.basename(local_nc_path)}
        return {"_ok": True, "profile": profile}

    def _parse_netcdf(self, path: str) -> Optional[Dict[str, Any]]:
        try:
            ds = xr.open_dataset(path, decode_times=True)
            lat = float(ds["LATITUDE"].values[0]) if "LATITUDE" in ds else None
            lon = float(ds["LONGITUDE"].values[0]) if "LONGITUDE" in ds else None

            if "JULD" in ds:
                juld = ds["JULD"].values
                when = juld[0] if np.ndim(juld) else juld
                date_iso = np_datetime_to_iso(when)
            else:
                date_iso = None

            def take(vname):
                if vname not in ds:
                    return []
                v = ds[vname]
                arr = v.values
                if arr.ndim == 2:
                    arr = arr[:, 0]
                elif arr.ndim == 3:
                    arr = arr[:, 0, 0]
                arr = arr.astype(np.float32, copy=False)
                arr = np.where(np.isfinite(arr), arr, np.nan)
                return arr.tolist()

            temp, psal, pres = take("TEMP"), take("PSAL"), take("PRES")

            float_id = None
            for key in ["PLATFORM_NUMBER", "platform_number"]:
                if key in ds:
                    try:
                        val = ds[key].values
                        if isinstance(val, np.ndarray):
                            s = "".join(
                                [c.decode() if isinstance(c, (bytes, np.bytes_)) else str(c) for c in val.flatten()]
                            )
                            float_id = re.sub(r"\D", "", s)
                        else:
                            float_id = str(val)
                    except Exception:
                        pass
                    break

            ds.close()

            prof = {
                "float_id": float_id or extract_ids_from_filename(path)[0] or "unknown",
                "cycle_number": extract_ids_from_filename(path)[1],
                "date": date_iso,
                "latitude": lat,
                "longitude": lon,
                "temperature": temp,
                "salinity": psal,
                "pressure": pres,
            }
            if temp:
                prof["temp_mean"] = float(np.nanmean(temp))
                prof["temp_min"] = float(np.nanmin(temp))
                prof["temp_max"] = float(np.nanmax(temp))
            if psal:
                prof["psal_mean"] = float(np.nanmean(psal))
            if pres:
                prof["max_pressure"] = float(np.nanmax(pres))
            return prof
        except Exception as e:
            log.warning(f"Parse failed for {path}: {e}")
            return None

# -----------------------------
# FAISS Vector Builder
# -----------------------------
class ArgoFaissBuilder:
    def __init__(
        self,
        jsonl_path: str = JSONL_PATH,
        index_path: str = FAISS_INDEX_PATH,
        meta_path: str = FAISS_META_PATH,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        batch_size: int = 256,
        device: Optional[str] = None,
    ):
        self.jsonl_path = jsonl_path
        self.index_path = index_path
        self.meta_path = meta_path
        self.model_name = model_name
        self.batch_size = batch_size
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = SentenceTransformer(self.model_name, device=self.device)

    def build(self):
        docs: List[Dict[str, Any]] = []
        with open(self.jsonl_path, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    docs.append(json.loads(line))
                except Exception:
                    continue

        if not docs:
            log.error("No profiles found in JSONL—did ingestion run?")
            return

        log.info(f"Embedding {len(docs)} profiles with {self.model_name} on {self.device}…")

        texts = [summarize_profile_text(d) for d in docs]
        embs = self.model.encode(texts, batch_size=self.batch_size, convert_to_numpy=True, show_progress_bar=True)

        d = embs.shape[1]
        index = faiss.IndexFlatIP(d)
        faiss.normalize_L2(embs)
        index.add(embs)

        faiss.write_index(index, self.index_path)
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "id_to_meta": [
                        {
                            "float_id": d.get("float_id"),
                            "cycle_number": d.get("cycle_number"),
                            "date": d.get("date"),
                            "latitude": d.get("latitude"),
                            "longitude": d.get("longitude"),
                            "temp_mean": d.get("temp_mean"),
                            "psal_mean": d.get("psal_mean"),
                            "max_pressure": d.get("max_pressure"),
                            "content": texts[i],
                        }
                        for i, d in enumerate(docs)
                    ],
                    "model": self.model_name,
                    "built_at": dt.datetime.utcnow().isoformat() + "Z",
                },
                f,
                ensure_ascii=False,
                indent=2,
            )
        log.info(f"💾 Saved FAISS index -> {self.index_path}")
        log.info(f"💾 Saved metadata   -> {self.meta_path}")

# -----------------------------
# CLI
# -----------------------------
def main():
    parser = argparse.ArgumentParser(description="ARGO Hackathon Ingest -> JSONL -> FAISS")
    parser.add_argument("--ftp-host", default=FTP_HOST)
    parser.add_argument("--root-dac", default=ROOT_DAC)
    parser.add_argument("--files-per-float", type=int, default=5)
    parser.add_argument("--max-floats", type=int, default=100)
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--no-only-latest", action="store_true")
    parser.add_argument("--skip-download", action="store_true")
    parser.add_argument("--build-faiss", action="store_true")
    parser.add_argument("--model", default="sentence-transformers/all-MiniLM-L6-v2")
    args = parser.parse_args()

    if not args.skip_download:
        crawler = ArgoHackathonCrawler(
            ftp_host=args.ftp_host,
            root_dir=args.root_dac,
            files_per_float=args.files_per_float,
            max_floats=args.max_floats,
            concurrency=args.concurrency,
            only_latest=(not args.no_only_latest),
        )
        asyncio.run(crawler.run())
    else:
        log.info("Skipping download as requested.")

    if args.build_faiss:
        builder = ArgoFaissBuilder(model_name=args.model)
        builder.build()
    else:
        log.info("FAISS build skipped (use --build-faiss to enable).")

if __name__ == "__main__":
    main()

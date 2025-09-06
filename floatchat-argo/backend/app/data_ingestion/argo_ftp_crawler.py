# argo_crawler.py

import os
import ftplib
import logging
import json
import asyncio
from pathlib import Path
from datetime import datetime
from netCDF4 import Dataset, num2date

# ==============================================================================
# CONFIG
# ==============================================================================
FTP_SERVER = "ftp.ifremer.fr"
ARGO_PATH = "/ifremer/argo/dac"   # Root for ARGO profiles
LOCAL_DATA_DIR = Path("data/argo_profiles")
LOCAL_DATA_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ArgoCrawler")

# ==============================================================================
# ARGO CRAWLER
# ==============================================================================
class ArgoFTPCrawler:
    def __init__(self):
        self.ftp = ftplib.FTP(FTP_SERVER)
        self.ftp.login()  # anonymous login

    def list_floats(self, dac="coriolis", limit=1):
        """List float directories under a DAC center"""
        path = f"{ARGO_PATH}/{dac}"
        self.ftp.cwd(path)
        floats = self.ftp.nlst()
        return floats[:limit]

    def list_profiles(self, dac, float_id, limit=5):
        """List profile files under a float directory"""
        path = f"{ARGO_PATH}/{dac}/{float_id}/profiles"
        self.ftp.cwd(path)
        files = [f for f in self.ftp.nlst() if f.endswith(".nc")]
        return files[:limit]

    def download_profile(self, dac, float_id, filename):
        """Download a NetCDF profile file"""
        path = f"{ARGO_PATH}/{dac}/{float_id}/profiles/{filename}"
        local_path = LOCAL_DATA_DIR / filename
        with open(local_path, "wb") as f:
            self.ftp.retrbinary(f"RETR {path}", f.write)
        return local_path

    def parse_profile(self, filepath):
        """Extract oceanographic variables from a NetCDF file"""
        data = {}
        with Dataset(filepath, "r") as nc:
            try:
                # Coordinates
                data["latitude"] = float(nc.variables["LATITUDE"][:].data[0])
                data["longitude"] = float(nc.variables["LONGITUDE"][:].data[0])

                # Time conversion
                juld = nc.variables["JULD"][:]
                juld_units = nc.variables["JULD"].units
                times = num2date(juld, juld_units)
                data["time"] = [t.isoformat() for t in times]

                # Profile data
                data["temperature"] = nc.variables["TEMP"][:].filled().tolist()
                data["salinity"] = nc.variables["PSAL"][:].filled().tolist()
                data["pressure"] = nc.variables["PRES"][:].filled().tolist()
            except Exception as e:
                logger.error(f"Error parsing {filepath}: {e}")
        return data

    async def crawl_indian_ocean_data(self, max_profiles=5):
        """Fetch real profiles from Indian Ocean floats"""
        results = []

        # Example DAC: coriolis (can be aoml, csio, jma, etc.)
        dac = "coriolis"
        floats = self.list_floats(dac=dac, limit=1)

        for float_id in floats:
            logger.info(f"🌊 Crawling float: {float_id}")
            profiles = self.list_profiles(dac, float_id, limit=max_profiles)

            for prof in profiles:
                logger.info(f"⬇️ Downloading {prof}")
                filepath = self.download_profile(dac, float_id, prof)

                parsed = self.parse_profile(filepath)
                parsed["float_id"] = float_id
                parsed["filename"] = prof
                results.append(parsed)

        return results


# ==============================================================================
# Manual Runner
# ==============================================================================
if __name__ == "__main__":
    import asyncio

    async def main():
        crawler = ArgoFTPCrawler()
        print("🚀 Starting ARGO FTP crawl...")

        profiles = await crawler.crawl_indian_ocean_data(max_profiles=3)

        print("\n✅ Extracted Profiles (Sample):")
        for i, p in enumerate(profiles[:2]):
            print(f"\n--- Profile {i+1} ---")
            print(json.dumps(p, indent=2)[:1000])  # truncate long arrays

        print(f"\n📊 Total Profiles Extracted: {len(profiles)}")

    asyncio.run(main())

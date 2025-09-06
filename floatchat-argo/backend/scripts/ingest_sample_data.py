"""
Quick ingestion script that uses IngestPipeline to ingest sample files listed in config.

Run: python -m backend.scripts.ingest_sample_data
"""
import asyncio
import logging
from app.ingest.pipeline import IngestPipeline
from app.database.mongodb import MongoDBClient
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    mongo = MongoDBClient()
    pipeline = IngestPipeline(mongo_client=mongo)

    sample_ftp = getattr(settings, "SAMPLE_ARGO_REMOTE_PATHS", [])
    incois_pages = getattr(settings, "INCOIS_SAMPLE_PAGES", [
        "https://incois.gov.in/portal/reports/deployment_reports.php"
    ])

    try:
        if sample_ftp:
            await pipeline.run_ftp_file_ingest(sample_ftp)
        await pipeline.run_incois_ingest(incois_pages)
    finally:
        await pipeline.close()

if __name__ == "__main__":
    asyncio.run(main())

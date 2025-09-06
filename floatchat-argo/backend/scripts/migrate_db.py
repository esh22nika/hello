"""
Simple DB migration runner (placeholder).

- You can extend this to apply migration scripts placed under backend/migrations/
- Current script demonstrates adding new fields or backfilling data.
"""
import asyncio
import logging
from app.database.mongodb import MongoDBClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def main():
    mongo = MongoDBClient()
    # Example: ensure all profiles have 'processed_at' field
    profiles_coll = getattr(mongo, "profiles_collection_name", "argo_profiles")
    try:
        res = await mongo.db[profiles_coll].update_many(
            {"processed_at": {"$exists": False}},
            {"$set": {"processed_at": None}}
        )
        logger.info(f"Backfilled processed_at on {res.modified_count} documents")
    finally:
        await mongo.close()

if __name__ == "__main__":
    asyncio.run(main())

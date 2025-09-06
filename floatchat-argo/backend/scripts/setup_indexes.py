"""
Script to create indexes for MongoDB collections used by the pipeline.

- Profiles collection: index on profile_id (unique), spatial index on coordinates, date index
- Docs collection: index on content_hash (unique)
- Vector collection: index on _id (maybe vector index should be created via Atlas UI)
"""
import asyncio
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

MONGO_URI = getattr(settings, "MONGO_URI", "mongodb://localhost:27017")
DB = getattr(settings, "MONGO_DB", "argo_db")

async def main():
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB]
    profiles = db[getattr(settings, "MONGO_PROFILES_COLL", "argo_profiles")]
    docs = db[getattr(settings, "MONGO_DOCS_COLL", "ingest_docs")]
    vectors = db[getattr(settings, "MONGO_VECTOR_COLL", "vector_store")]

    # Profiles
    await profiles.create_index("profile_id", unique=True, name="idx_profile_id")
    await profiles.create_index([("coordinates", "2dsphere")], name="idx_coordinates")
    await profiles.create_index("date", name="idx_date")

    # Docs
    await docs.create_index("content_hash", unique=True, name="idx_content_hash")

    # Vectors (basic)
    await vectors.create_index("_id", unique=True, name="idx_vector_id")

    logger.info("Indexes created.")
    client.close()

if __name__ == "__main__":
    asyncio.run(main())

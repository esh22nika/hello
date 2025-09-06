
# =====================================================================================
# FILE: backend/scripts/setup_database.py
# PURPOSE: Initialize database collections and indexes
# =====================================================================================

import asyncio
import logging
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database.mongodb_client import MongoDBClient
from app.database.vector_store import FaissVectorStore
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def setup_databases():
    """Initialize all databases and collections."""
    
    logger.info("Setting up FloatChat ARGO databases...")
    
    try:
        # Initialize MongoDB
        logger.info("Setting up MongoDB collections...")
        mongodb_client = MongoDBClient(settings.MONGODB_URL or "mongodb://localhost:27017/floatchat")
        await mongodb_client.connect()
        
        # Create collections
        db = mongodb_client.db
        
        # ARGO profiles collection
        await db.create_collection("argo_profiles")
        logger.info("Created argo_profiles collection")
        
        # Conversation history collection
        await db.create_collection("conversation_history")
        logger.info("Created conversation_history collection")
        
        # System metadata collection
        await db.create_collection("system_metadata")
        logger.info("Created system_metadata collection")
        
        # Insert initial metadata
        await db.system_metadata.insert_one({
            "system_version": "1.0.0",
            "created_at": "2024-01-01",
            "sih_problem_id": "25040",
            "organization": "Ministry of Earth Sciences (MoES) - INCOIS"
        })
        
        # Initialize FAISS vector store
        logger.info("Setting up FAISS vector store...")
        vector_store = FaissVectorStore(
            dimension=384,
            index_path=settings.FAISS_INDEX_PATH or "data/indexes/faiss_index"
        )
        await vector_store.load()
        await vector_store.save()
        logger.info("FAISS vector store initialized")
        
        # Create data directories
        data_dirs = [
            "data/raw/argo_ftp/profiles",
            "data/raw/argo_ftp/metadata", 
            "data/raw/incois_web/pdfs",
            "data/raw/incois_web/tables",
            "data/processed/profiles",
            "data/processed/chunks",
            "data/indexes/faiss_index",
            "data/exports"
        ]
        
        for dir_path in data_dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Created directory: {dir_path}")
        
        logger.info("Database setup completed successfully!")
        
        # Cleanup
        await mongodb_client.disconnect()
        
    except Exception as e:
        logger.error(f"Database setup failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(setup_databases())

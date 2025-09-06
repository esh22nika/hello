# FILE: backend/scripts/test_system.py
# PURPOSE: Test the complete system with sample queries
# =====================================================================================

import asyncio
import logging
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.rag_pipeline import RAGPipeline
from app.services.llm_service import LLMService
from app.services.history_service import HistoryService
from app.database.vector_store import FaissVectorStore
from app.database.mongodb_client import MongoDBClient
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# SIH 2025 Demo Queries
DEMO_QUERIES = [
    "Show me temperature profiles near Mumbai in Arabian Sea",
    "Compare salinity in Arabian Sea vs Bay of Bengal",
    "What BGC parameters are available for Indian Ocean floats?",
    "Find temperature data during monsoon season",
    "What's the current status of INCOIS floats?",
    "Show oxygen minimum zones in Arabian Sea",
    "Display float locations on a map",
    "Compare deep water temperatures",
    "Show seasonal temperature variations",
    "What quality control procedures are used?"
]

async def test_complete_system():
    """Test the complete FloatChat system."""
    
    logger.info("Testing FloatChat ARGO system...")
    
    try:
        # Initialize services
        mongodb_client = MongoDBClient(settings.MONGODB_URL)
        await mongodb_client.connect()
        
        vector_store = FaissVectorStore(
            dimension=settings.EMBEDDING_DIMENSION,
            index_path=settings.FAISS_INDEX_PATH
        )
        await vector_store.load()
        
        llm_service = LLMService(
            mistral_api_key=settings.MISTRAL_API_KEY or "test-key",
            groq_api_key=settings.GROQ_API_KEY or "test-key"
        )
        
        history_service = HistoryService(mongodb_client)
        
        rag_pipeline = RAGPipeline(
            vector_store=vector_store,
            mongodb_client=mongodb_client,
            llm_service=llm_service,
            history_service=history_service
        )
        
        # Test each demo query
        for i, query in enumerate(DEMO_QUERIES[:5], 1):  # Test first 5 queries
            logger.info(f"\nTesting Query {i}: {query}")
            
            try:
                result = await rag_pipeline.process_query(
                    query=query,
                    user_id="demo_user",
                    mode="combined"
                )
                
                logger.info(f"Response: {result.get('response', 'No response')[:200]}...")
                logger.info(f"Sources: {len(result.get('context_sources', []))}")
                logger.info(f"Visualizations: {result.get('visualization_suggestions', [])}")
                logger.info("✅ Query processed successfully")
                
            except Exception as e:
                logger.error(f"❌ Query failed: {e}")
        
        logger.info("\nSystem test completed!")
        
    except Exception as e:
        logger.error(f"System test failed: {e}")
        raise
    finally:
        if 'mongodb_client' in locals():
            await mongodb_client.disconnect()

if __name__ == "__main__":
    asyncio.run(test_complete_system())
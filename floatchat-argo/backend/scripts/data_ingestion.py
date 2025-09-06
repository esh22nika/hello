# =====================================================================================
# FILE: backend/scripts/data_ingestion.py
# PURPOSE: Complete data ingestion script for both datasets
# =====================================================================================

import asyncio
import logging
import sys
import os
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from app.config import settings
from app.services.rag_pipeline import RAGPipeline
from app.services.llm_service import LLMService
from app.services.history_service import HistoryService
from app.database.vector_store import FaissVectorStore
from app.database.mongodb_client import MongoDBClient
from app.data_ingestion.argo_ftp_crawler import ArgoFTPCrawler
from app.data_ingestion.incois_scraper import INCOISScraper

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def run_complete_ingestion():
    """Run complete data ingestion pipeline for SIH 2025 demo."""
    
    logger.info("Starting FloatChat ARGO data ingestion for SIH 2025...")
    
    try:
        # Initialize services
        logger.info("Initializing services...")
        
        mongodb_client = MongoDBClient(settings.MONGODB_URL)
        await mongodb_client.connect()
        
        vector_store = FaissVectorStore(
            dimension=settings.EMBEDDING_DIMENSION,
            index_path=settings.FAISS_INDEX_PATH
        )
        await vector_store.load()
        
        llm_service = LLMService(
            mistral_api_key=settings.MISTRAL_API_KEY,
            groq_api_key=settings.GROQ_API_KEY
        )
        
        history_service = HistoryService(mongodb_client)
        
        rag_pipeline = RAGPipeline(
            vector_store=vector_store,
            mongodb_client=mongodb_client,
            llm_service=llm_service,
            history_service=history_service
        )
        
        # Phase 1: ARGO FTP Data Ingestion
        logger.info("Phase 1: ARGO FTP data ingestion...")
        
        argo_crawler = ArgoFTPCrawler()
        # Note: For hackathon demo, we'll use sample data
        # In production, this would connect to actual FTP
        
        sample_argo_profiles = [
            {
                'float_id': '2903334',
                'cycle_number': 1,
                'region': 'Arabian Sea',
                'date': '2023-06-15',
                'coordinates': {'type': 'Point', 'coordinates': [68.5, 18.2]},
                'measurements': [
                    {'depth': 5, 'temperature': 28.5, 'salinity': 35.8},
                    {'depth': 50, 'temperature': 26.2, 'salinity': 35.9},
                    {'depth': 100, 'temperature': 22.1, 'salinity': 35.7},
                    {'depth': 200, 'temperature': 18.5, 'salinity': 35.5},
                ],
                'derived_stats': {
                    'max_depth': 200,
                    'temperature_mean': 23.8,
                    'salinity_mean': 35.7,
                    'thermocline_depth': 75
                },
                'data_quality': {'profile_qc': 'A', 'good': 4, 'suspect': 0}
            },
            # Add more sample profiles for demo
        ]
        
        for profile in sample_argo_profiles:
            await rag_pipeline.ingest_argo_profile(profile)
        
        # Phase 2: INCOIS Data Ingestion
        logger.info("Phase 2: INCOIS web data ingestion...")
        
        incois_scraper = INCOISScraper()
        # For demo, add sample INCOIS data
        
        sample_incois_data = [
            {
                'title': 'INCOIS ARGO Float Status Report 2023',
                'content': 'Current status of Indian Ocean ARGO floats deployed by INCOIS. Total active floats: 45. Arabian Sea coverage: 28 floats. Bay of Bengal coverage: 17 floats. All floats are operational with good data transmission rates.',
                'source_type': 'incois_report',
                'region': 'Indian Ocean'
            }
        ]
        
        # Process INCOIS content through RAG pipeline
        from app.embeddings.chunker import chunk_text
        from app.embeddings.encoder import embed_texts
        
        for doc in sample_incois_data:
            chunks = chunk_text(doc['content'])
            embeddings = await embed_texts(chunks)
            
            metadata_list = []
            for i, chunk in enumerate(chunks):
                metadata = {
                    'source_type': doc['source_type'],
                    'title': doc['title'],
                    'region': doc.get('region'),
                    'chunk_index': i,
                    'text': chunk
                }
                metadata_list.append(metadata)
            
            await vector_store.add_vectors(embeddings, metadata_list)
        
        # Save vector store
        await vector_store.save()
        
        logger.info("Data ingestion completed successfully!")
        logger.info(f"Total vectors in store: {await vector_store.get_count()}")
        logger.info(f"Total profiles in database: {await mongodb_client.count_profiles()}")
        
    except Exception as e:
        logger.error(f"Data ingestion failed: {e}")
        raise
    finally:
        if 'mongodb_client' in locals():
            await mongodb_client.disconnect()

if __name__ == "__main__":
    asyncio.run(run_complete_ingestion())

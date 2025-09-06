
# =====================================================================================
# FILE: backend/app/services/rag_pipeline.py  
# PURPOSE: Main RAG orchestration with oceanographic specialization
# =====================================================================================

import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
import json
from datetime import datetime

from app.embeddings.chunker import chunk_text, profile_to_text, create_oceanographic_chunks
# from app.embeddings.encoder import embed_texts
from app.embeddings.encoder import embed_texts_async as embed_texts

from app.database.vector_store import FaissVectorStore
from app.database.mongodb_client import MongoDBClient
from app.services.llm_service import LLMService
from app.services.history_service import HistoryService
# from app.utils.oceanographic import classify_region, extract_coordinates



logger = logging.getLogger(__name__)

class RAGPipeline:
    """
    Complete RAG pipeline for oceanographic data queries.
    Handles ingestion, retrieval, and response generation.
    """
    
    def __init__(self, 
                 vector_store: FaissVectorStore,
                 mongodb_client: MongoDBClient,
                 llm_service: LLMService,
                 history_service: HistoryService):
        self.vector_store = vector_store
        self.mongodb_client = mongodb_client
        self.llm_service = llm_service
        self.history_service = history_service
        
        # Oceanographic domain knowledge
        self.region_info = {
            "Arabian Sea": {
                "characteristics": "Higher salinity (35-36 PSU), pronounced oxygen minimum zones",
                "location": "Northwestern Indian Ocean, 10°N-30°N, 50°E-75°E"
            },
            "Bay of Bengal": {
                "characteristics": "Lower salinity (32-34 PSU) due to river discharge",
                "location": "Northeastern Indian Ocean, 5°N-25°N, 80°E-100°E"
            },
            "Indian Ocean": {
                "characteristics": "Tropical oceanic conditions with monsoon influence",
                "location": "Between Africa, Asia, and Australia"
            }
        }
        
    async def ingest_argo_profile(self, profile_data: Dict[str, Any]) -> bool:
        """
        Ingest a single ARGO profile into the system.
        
        Args:
            profile_data: Structured ARGO profile data
            
        Returns:
            Success status
        """
        try:
            # Store in MongoDB
            await self.mongodb_client.store_profile(profile_data)
            
            # Create text chunks for vector storage
            chunks = create_oceanographic_chunks(profile_data)
            
            if chunks:
                # Generate embeddings
                embeddings = await embed_texts(chunks)
                
                # Prepare metadata for each chunk
                metadata_list = []
                for i, chunk in enumerate(chunks):
                    metadata = {
                        'float_id': profile_data.get('float_id'),
                        'region': profile_data.get('region'),
                        'date': profile_data.get('date'),
                        'chunk_index': i,
                        'source_type': 'argo_profile',
                        'text': chunk
                    }
                    metadata_list.append(metadata)
                
                # Store in vector database
                await self.vector_store.add_vectors(embeddings, metadata_list)
                
                logger.info(f"Successfully ingested profile: {profile_data.get('float_id')}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to ingest profile: {e}")
            return False
            
        return False
    
    async def process_query(self, 
                          query: str, 
                          user_id: str,
                          mode: str = "combined") -> Dict[str, Any]:
        """
        Process a natural language query about oceanographic data.
        
        Args:
            query: User's natural language question
            user_id: User identifier for history tracking
            mode: Response mode (student, engineer, researcher, combined)
            
        Returns:
            Complete response with text, context, and visualizations
        """
        try:
            # Extract query parameters
            query_params = self._extract_query_parameters(query)
            
            # Get conversation history for context
            history = await self.history_service.get_history(user_id)
            
            # Retrieve relevant context using vector search
            query_embedding = await embed_texts([query])
            
            # Build search filters based on query parameters
            filters = {}
            if 'region' in query_params:
                filters['region'] = query_params['region']
            if 'date_range' in query_params:
                filters['date_range'] = query_params['date_range']
            
            # Vector search for relevant chunks
            vector_results = await self.vector_store.search(
                query_embedding[0], 
                top_k=8, 
                filters=filters
            )
            
            # MongoDB search for structured data
            mongodb_results = await self.mongodb_client.search_profiles(query_params)
            
            # Build context for LLM
            context = self._build_context(vector_results, mongodb_results, history)
            
            # Generate response with mode-specific prompting
            response_text = await self.llm_service.generate_response(
                query, context, mode, history
            )
            
            # Determine visualization requirements
            viz_suggestions = self._suggest_visualizations(query_params, mongodb_results)
            
            # Store interaction in history
            await self.history_service.add_interaction(user_id, query, response_text)
            
            return {
                'response': response_text,
                'context_sources': [r['metadata'] for r in vector_results],
                'structured_data_count': len(mongodb_results),
                'visualization_suggestions': viz_suggestions,
                'query_parameters': query_params,
                'mode': mode
            }
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            return {
                'response': "I apologize, but I encountered an error processing your query. Please try rephrasing your question.",
                'error': str(e)
            }
    
    def _extract_query_parameters(self, query: str) -> Dict[str, Any]:
        """Extract oceanographic parameters from natural language query."""
        import re
        
        params = {}
        query_lower = query.lower()
        
        # Extract regions
        regions = ['arabian sea', 'bay of bengal', 'indian ocean']
        for region in regions:
            if region in query_lower:
                params['region'] = region.title()
                break
        
        # Extract parameters
        param_keywords = {
            'temperature': ['temperature', 'temp', 'thermal'],
            'salinity': ['salinity', 'salt', 'psu'],
            'oxygen': ['oxygen', 'o2', 'dissolved oxygen'],
            'depth': ['depth', 'pressure', 'deep', 'shallow']
        }
        
        detected_params = []
        for param, keywords in param_keywords.items():
            if any(keyword in query_lower for keyword in keywords):
                detected_params.append(param)
        
        if detected_params:
            params['parameters'] = detected_params
        
        # Extract coordinates if present
        coord_pattern = r'(\d+\.?\d*)°?\s*([NS])\s*,?\s*(\d+\.?\d*)°?\s*([EW])'
        coord_match = re.search(coord_pattern, query)
        if coord_match:
            lat = float(coord_match.group(1))
            if coord_match.group(2).upper() == 'S':
                lat = -lat
            lon = float(coord_match.group(3))
            if coord_match.group(4).upper() == 'W':
                lon = -lon
            params['coordinates'] = {'lat': lat, 'lon': lon}
        
        # Extract date/time references
        date_patterns = [
            r'(20\d{2})',  # Year
            r'(january|february|march|april|may|june|july|august|september|october|november|december)',  # Month
            r'(monsoon|winter|summer|spring)'  # Season
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, query_lower)
            if match:
                params['time_reference'] = match.group(1)
                break
        
        return params
    
    def _build_context(self, vector_results: List[Dict], mongodb_results: List[Dict], history: List[Dict]) -> str:
        """Build context string for LLM from search results and history."""
        context_parts = []
        
        # Add relevant chunks from vector search
        if vector_results:
            context_parts.append("RELEVANT OCEANOGRAPHIC DATA:")
            for i, result in enumerate(vector_results[:5], 1):
                metadata = result.get('metadata', {})
                text = result.get('text', '')
                float_id = metadata.get('float_id', 'Unknown')
                region = metadata.get('region', 'Unknown')
                
                context_parts.append(f"{i}. Float {float_id} ({region}): {text}")
        
        # Add structured data summary
        if mongodb_results:
            context_parts.append(f"\nSTRUCTURED DATA: Found {len(mongodb_results)} matching profiles")
            
            # Summarize key statistics
            regions = list(set(p.get('region') for p in mongodb_results if p.get('region')))
            float_ids = list(set(p.get('float_id') for p in mongodb_results if p.get('float_id')))
            
            if regions:
                context_parts.append(f"Regions: {', '.join(regions)}")
            if float_ids:
                context_parts.append(f"Float IDs: {', '.join(float_ids[:5])}")
        
        # Add relevant conversation history
        if history:
            recent_history = history[-3:]  # Last 3 interactions
            context_parts.append("\nRECENT CONVERSATION:")
            for interaction in recent_history:
                context_parts.append(f"Previous Q: {interaction.get('query', '')}")
                context_parts.append(f"Previous A: {interaction.get('response', '')[:200]}...")
        
        return "\n".join(context_parts)
    
    def _suggest_visualizations(self, query_params: Dict, data: List[Dict]) -> List[str]:
        """Suggest appropriate visualizations based on query and data."""
        suggestions = []
        
        # Parameter-based suggestions
        params = query_params.get('parameters', [])
        
        if 'temperature' in params:
            suggestions.extend(['temperature_depth_profile', 'temperature_map'])
        if 'salinity' in params:
            suggestions.extend(['salinity_depth_profile', 'ts_diagram'])
        if 'oxygen' in params:
            suggestions.extend(['oxygen_profile', 'oxygen_minimum_zone'])
        
        # Geographic suggestions
        if 'coordinates' in query_params or 'region' in query_params:
            suggestions.append('geographic_map')
        
        # Time series suggestions
        if 'time_reference' in query_params and len(data) > 1:
            suggestions.append('time_series')
        
        # Multi-profile comparisons
        if len(data) > 5:
            suggestions.extend(['profile_comparison', 'statistical_summary'])
        
        return list(set(suggestions))  # Remove duplicates

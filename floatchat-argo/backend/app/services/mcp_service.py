# =====================================================================================
# FILE: backend/app/services/mcp_service.py
# PURPOSE: Model Context Protocol for LLM-database interaction (SIH 2025 requirement)
# =====================================================================================

import logging
import asyncio
from typing import Dict, Any, List, Optional
import json
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class MCPService:
    """Model Context Protocol service for oceanographic data queries."""
    
    def __init__(self, mongodb_client, vector_store):
        self.mongodb_client = mongodb_client
        self.vector_store = vector_store
        
        # Query intent patterns
        self.intent_patterns = {
            'show': ['show', 'display', 'visualize', 'plot', 'graph'],
            'compare': ['compare', 'versus', 'vs', 'difference', 'contrast'],
            'find': ['find', 'search', 'locate', 'get', 'fetch'],
            'analyze': ['analyze', 'examine', 'study', 'investigate'],
            'export': ['export', 'download', 'save', 'output']
        }
        
        # Parameter extraction patterns
        self.param_patterns = {
            'float_id': r'float\s+(\d+)',
            'coordinates': r'(\d+\.?\d*)[°\s]*([NS])[,\s]*(\d+\.?\d*)[°\s]*([EW])',
            'depth_range': r'(\d+)-(\d+)m',
            'year': r'(20\d{2})',
            'temperature': r'temperature|temp|thermal',
            'salinity': r'salinity|salt|psu',
            'oxygen': r'oxygen|o2|dissolved',
            'region': r'(arabian sea|bay of bengal|indian ocean|maldives|equator)'
        }
    
    async def process_query(self, query: str, mode: str = "combined") -> Dict[str, Any]:
        """Process natural language query using MCP protocol."""
        try:
            # Step 1: Intent Classification
            intent = self._classify_intent(query)
            
            # Step 2: Parameter Extraction
            parameters = self._extract_parameters(query)
            
            # Step 3: Database Query Generation
            db_query = self._generate_database_query(intent, parameters)
            
            # Step 4: Execute Query
            results = await self._execute_query(db_query)
            
            # Step 5: Format Response
            response_data = self._format_response(results, intent, parameters, mode)
            
            return {
                'intent': intent,
                'parameters': parameters,
                'database_query': db_query,
                'results': results,
                'response_data': response_data,
                'visualization_hints': self._get_visualization_hints(intent, parameters),
                'export_options': self._get_export_options(intent, parameters)
            }
            
        except Exception as e:
            logger.error(f"MCP query processing failed: {e}")
            return {
                'error': str(e),
                'intent': 'unknown',
                'parameters': {},
                'results': [],
                'response_data': "I encountered an error processing your query. Please try rephrasing."
            }
    
    def _classify_intent(self, query: str) -> str:
        """Classify the intent of the user query."""
        query_lower = query.lower()
        
        for intent, patterns in self.intent_patterns.items():
            if any(pattern in query_lower for pattern in patterns):
                return intent
        
        return 'find'  # default intent
    
    def _extract_parameters(self, query: str) -> Dict[str, Any]:
        """Extract oceanographic parameters from query."""
        parameters = {}
        query_lower = query.lower()
        
        # Extract float ID
        float_match = re.search(self.param_patterns['float_id'], query_lower)
        if float_match:
            parameters['float_id'] = float_match.group(1)
        
        # Extract coordinates
        coord_match = re.search(self.param_patterns['coordinates'], query)
        if coord_match:
            lat = float(coord_match.group(1))
            if coord_match.group(2).upper() == 'S':
                lat = -lat
            lon = float(coord_match.group(3))
            if coord_match.group(4).upper() == 'W':
                lon = -lon
            parameters['coordinates'] = {'lat': lat, 'lon': lon}
        
        # Extract depth range
        depth_match = re.search(self.param_patterns['depth_range'], query_lower)
        if depth_match:
            parameters['depth_range'] = {
                'min': int(depth_match.group(1)),
                'max': int(depth_match.group(2))
            }
        
        # Extract year
        year_match = re.search(self.param_patterns['year'], query)
        if year_match:
            parameters['year'] = int(year_match.group(1))
        
        # Extract measured parameters
        measured_params = []
        for param, pattern in {
            'temperature': self.param_patterns['temperature'],
            'salinity': self.param_patterns['salinity'],
            'oxygen': self.param_patterns['oxygen']
        }.items():
            if re.search(pattern, query_lower):
                measured_params.append(param)
        
        if measured_params:
            parameters['measured_parameters'] = measured_params
        
        # Extract region
        region_match = re.search(self.param_patterns['region'], query_lower)
        if region_match:
            parameters['region'] = region_match.group(1).title()
        
        return parameters
    
    def _generate_database_query(self, intent: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Generate MongoDB query from intent and parameters."""
        query = {}
        
        # Add parameter filters
        if 'float_id' in parameters:
            query['float_id'] = parameters['float_id']
        
        if 'region' in parameters:
            query['region'] = {'$regex': parameters['region'], '$options': 'i'}
        
        if 'coordinates' in parameters:
            coords = parameters['coordinates']
            query['coordinates'] = {
                '$near': {
                    '$geometry': {'type': 'Point', 'coordinates': [coords['lon'], coords['lat']]},
                    '$maxDistance': 100000  # 100km radius
                }
            }
        
        if 'year' in parameters:
            year = parameters['year']
            query['date'] = {
                '$gte': datetime(year, 1, 1),
                '$lt': datetime(year + 1, 1, 1)
            }
        
        if 'depth_range' in parameters:
            depth_range = parameters['depth_range']
            query['measurements.depth'] = {
                '$gte': depth_range['min'],
                '$lte': depth_range['max']
            }
        
        if 'measured_parameters' in parameters:
            for param in parameters['measured_parameters']:
                query[f'measurements.{param}'] = {'$exists': True, '$ne': None}
        
        return {
            'collection': 'argo_profiles',
            'query': query,
            'limit': 50,
            'sort': [('date', -1)]
        }
    
    async def _execute_query(self, db_query: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Execute the generated database query."""
        try:
            cursor = self.mongodb_client.db[db_query['collection']].find(
                db_query['query'],
                {'_id': 0}  # Exclude MongoDB ObjectId
            ).sort(db_query.get('sort', [])).limit(db_query.get('limit', 50))
            
            results = await cursor.to_list(length=db_query.get('limit', 50))
            return results
            
        except Exception as e:
            logger.error(f"Database query execution failed: {e}")
            return []
    
    def _format_response(self, results: List[Dict[str, Any]], intent: str, parameters: Dict[str, Any], mode: str) -> str:
        """Format response based on user mode and intent."""
        if not results:
            return "No data found matching your query criteria."
        
        response_parts = []
        
        # Mode-specific formatting
        if mode == "student":
            response_parts.append(f"I found {len(results)} ARGO float profiles for you!")
        elif mode == "engineer":
            response_parts.append(f"Query returned {len(results)} profiles with the following specifications:")
        elif mode == "researcher":
            response_parts.append(f"Analysis of {len(results)} ARGO profiles reveals:")
        else:  # combined
            response_parts.append(f"Found {len(results)} ARGO profiles matching your criteria:")
        
        # Add summary statistics
        if results:
            regions = list(set(r.get('region', 'Unknown') for r in results))
            float_ids = list(set(r.get('float_id', 'Unknown') for r in results))
            
            response_parts.append(f"Regions covered: {', '.join(regions[:5])}")
            response_parts.append(f"Float IDs: {', '.join(float_ids[:5])}")
            
            if len(float_ids) > 5:
                response_parts.append(f"...and {len(float_ids) - 5} more floats")
        
        # Intent-specific information
        if intent == "compare":
            response_parts.append("Comparison analysis available in visualizations.")
        elif intent == "show":
            response_parts.append("Visual representations have been generated.")
        
        return " ".join(response_parts)
    
    def _get_visualization_hints(self, intent: str, parameters: Dict[str, Any]) -> List[str]:
        """Get visualization suggestions based on query."""
        hints = []
        
        if 'measured_parameters' in parameters:
            params = parameters['measured_parameters']
            if 'temperature' in params:
                hints.extend(['temperature_depth_profile', 'temperature_map'])
            if 'salinity' in params:
                hints.extend(['salinity_depth_profile', 'ts_diagram'])
            if 'oxygen' in params:
                hints.extend(['oxygen_profile'])
        
        if 'coordinates' in parameters or 'region' in parameters:
            hints.append('geographic_map')
        
        if intent == "compare":
            hints.append('comparison_chart')
        
        return hints
    
    def _get_export_options(self, intent: str, parameters: Dict[str, Any]) -> List[str]:
        """Get export format suggestions."""
        if intent == "export":
            return ['netcdf', 'ascii', 'json', 'csv']
        return ['json', 'csv']
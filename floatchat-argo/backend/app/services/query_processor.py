# 3. ENHANCED query_processor.py - Specialized Processing
# ======================================================

class OceanographicQueryProcessor:
    """
    Specialized query processor for oceanographic data with domain knowledge
    """
    
    def __init__(self, embedding_service, vector_store):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        
        # Oceanographic domain knowledge
        self.location_mapping = {
            # Major Indian cities with coordinates
            'mumbai': {'lat': 19.0760, 'lon': 72.8777, 'region': 'Arabian Sea'},
            'chennai': {'lat': 13.0827, 'lon': 80.2707, 'region': 'Bay of Bengal'},
            'kochi': {'lat': 9.9312, 'lon': 76.2673, 'region': 'Arabian Sea'},
            'kolkata': {'lat': 22.5726, 'lon': 88.3639, 'region': 'Bay of Bengal'},
            'goa': {'lat': 15.2993, 'lon': 74.1240, 'region': 'Arabian Sea'},
            'visakhapatnam': {'lat': 17.6868, 'lon': 83.2185, 'region': 'Bay of Bengal'},
            
            # Regional names
            'arabian sea': {'lat': 18.0, 'lon': 68.0, 'region': 'Arabian Sea'},
            'bay of bengal': {'lat': 15.0, 'lon': 88.0, 'region': 'Bay of Bengal'},
            'indian ocean': {'lat': 10.0, 'lon': 75.0, 'region': 'Indian Ocean'},
            
            # Specific coordinates patterns
            'equator': {'lat': 0.0, 'lon': 75.0, 'region': 'Equatorial Indian Ocean'},
            'western indian ocean': {'lat': -10.0, 'lon': 60.0, 'region': 'Arabian Sea'},
            'eastern indian ocean': {'lat': -10.0, 'lon': 90.0, 'region': 'Bay of Bengal'},
        }
        
        self.parameter_synonyms = {
            'temperature': ['temp', 'thermal', 'heat', 'warming', 'cooling'],
            'salinity': ['salt', 'saltiness', 'psu', 'salinity'],
            'oxygen': ['o2', 'dissolved oxygen', 'doxy', 'hypoxia', 'anoxia'],
            'ph': ['acidity', 'alkalinity', 'hydrogen ion'],
            'nitrate': ['no3', 'nitrogen', 'nutrients'],
            'chlorophyll': ['chl', 'chla', 'phytoplankton', 'algae']
        }
        
        self.seasonal_mapping = {
            'monsoon': [6, 7, 8, 9],  # June-September
            'pre-monsoon': [3, 4, 5],  # March-May
            'post-monsoon': [10, 11, 12],  # October-December
            'winter': [12, 1, 2],
            'summer': [3, 4, 5, 6],
            'southwest monsoon': [6, 7, 8, 9],
            'northeast monsoon': [10, 11, 12]
        }
    
    def extract_enhanced_parameters(self, query: str) -> Dict[str, Any]:
        """
        Enhanced parameter extraction with oceanographic domain knowledge
        """
        params = {}
        query_lower = query.lower()
        
        # Location extraction with fuzzy matching
        for location, coords in self.location_mapping.items():
            if location in query_lower:
                params['location'] = coords
                break
        
        # Handle "near X" patterns
        near_match = re.search(r'near\s+(\w+)', query_lower)
        if near_match and 'location' not in params:
            location = near_match.group(1)
            if location in self.location_mapping:
                params['location'] = self.location_mapping[location]
        
        # Parameter extraction with synonyms
        detected_params = []
        for param, synonyms in self.parameter_synonyms.items():
            if param in query_lower or any(syn in query_lower for syn in synonyms):
                detected_params.append(param)
        
        if detected_params:
            params['parameters'] = detected_params
        
        # Enhanced temporal extraction
        # Year extraction
        year_match = re.search(r'\b(19|20)\d{2}\b', query)
        if year_match:
            params['year'] = int(year_match.group())
        
        # Month extraction
        months = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12,
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4,
            'may': 5, 'jun': 6, 'jul': 7, 'aug': 8,
            'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12
        }
        
        for month_name, month_num in months.items():
            if month_name in query_lower:
                params['month'] = month_num
                break
        
        # Seasonal extraction
        for season, season_months in self.seasonal_mapping.items():
            if season in query_lower:
                params['season'] = season
                params['season_months'] = season_months
                break
        
        # Float type detection
        if 'bgc' in query_lower or 'biogeochemical' in query_lower:
            params['float_type'] = 'bgc'
        elif 'deep' in query_lower:
            params['float_type'] = 'deep'
        elif 'core' in query_lower:
            params['float_type'] = 'core'
        
        # Depth range extraction
        depth_match = re.search(r'(\d+)[-\s]*(?:to|-)?\s*(\d+)?\s*(?:m|meter|metre)', query_lower)
        if depth_match:
            min_depth = int(depth_match.group(1))
            max_depth = int(depth_match.group(2)) if depth_match.group(2) else min_depth + 100
            params['depth_range'] = [min_depth, max_depth]
        
        # Quality requirements
        if 'good quality' in query_lower or 'qc passed' in query_lower:
            params['min_quality'] = 0.8
        elif 'high quality' in query_lower:
            params['min_quality'] = 0.9
        
        return params
    
    def generate_enhanced_mongo_query(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate enhanced MongoDB query with oceanographic constraints
        """
        query = {}
        
        # Geospatial query
        if 'location' in params:
            location = params['location']
            # Default radius: 100km, but adjust based on region
            radius = 100000  # 100km default
            
            if location['region'] == 'Arabian Sea':
                radius = 150000  # Larger radius for Arabian Sea
            elif location['region'] == 'Bay of Bengal':
                radius = 120000  # Medium radius for Bay of Bengal
            
            query['coordinates'] = {
                "$near": {
                    "$geometry": {
                        "type": "Point",
                        "coordinates": [location['lon'], location['lat']]
                    },
                    "$maxDistance": radius
                }
            }
        
        # Regional filtering
        if 'location' in params and 'region' in params['location']:
            query['region'] = params['location']['region']
        
        # Temporal constraints
        if 'year' in params:
            year = params['year']
            from datetime import datetime
            start_date = datetime(year, 1, 1)
            end_date = datetime(year, 12, 31, 23, 59, 59)
            query['date'] = {"$gte": start_date, "$lte": end_date}
        
        if 'month' in params:
            month = params['month']
            # If year not specified, look at recent years
            years = [params['year']] if 'year' in params else [2023, 2022, 2021]
            date_conditions = []
            
            for year in years:
                start_date = datetime(year, month, 1)
                # Handle month end properly
                if month == 12:
                    end_date = datetime(year + 1, 1, 1)
                else:
                    end_date = datetime(year, month + 1, 1)
                
                date_conditions.append({
                    "date": {"$gte": start_date, "$lt": end_date}
                })
            
            if len(date_conditions) == 1:
                query.update(date_conditions[0])
            else:
                query["$or"] = date_conditions
        
        # Parameter availability
        if 'parameters' in params:
            param_conditions = []
            for param in params['parameters']:
                param_conditions.append({
                    f"measurements.{param}": {"$exists": True, "$ne": None}
                })
            
            if len(param_conditions) == 1:
                query.update(param_conditions[0])
            else:
                query["$and"] = param_conditions
        
        # Depth constraints
        if 'depth_range' in params:
            min_depth, max_depth = params['depth_range']
            query['derived_stats.max_depth'] = {"$gte": min_depth, "$lte": max_depth}
        
        # Float type filtering
        if 'float_type' in params:
            query['metadata.float_type'] = params['float_type']
        
        # Quality constraints
        if 'min_quality' in params:
            query['data_quality.profile_qc'] = {"$in": ["A", "B"]}  # Good quality flags
        
        return query

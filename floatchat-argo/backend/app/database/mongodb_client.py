# FILE: backend/app/database/mongodb_client.py
# PURPOSE: MongoDB client with ARGO profile operations
# =====================================================================================

import logging
from motor.motor_asyncio import AsyncIOMotorClient
from typing import List, Dict, Any, Optional
from datetime import datetime
import pymongo

logger = logging.getLogger(__name__)

class MongoDBClient:
    """MongoDB client for ARGO profile data management."""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.client: Optional[AsyncIOMotorClient] = None
        self.db = None
        
    async def connect(self):
        """Establish MongoDB connection."""
        try:
            self.client = AsyncIOMotorClient(self.connection_string)
            
            # Test connection
            await self.client.admin.command('ping')
            
            # Get database
            db_name = self.connection_string.split('/')[-1].split('?')[0]
            self.db = self.client[db_name]
            
            # Create indexes
            await self._create_indexes()
            
            logger.info(f"Connected to MongoDB: {db_name}")
            
        except Exception as e:
            logger.error(f"MongoDB connection failed: {e}")
            raise
    
    async def _create_indexes(self):
        """Create necessary database indexes."""
        try:
            # Geospatial index for coordinates
            await self.db.argo_profiles.create_index([("coordinates", pymongo.GEOSPHERE)])
            
            # Compound indexes for common queries
            await self.db.argo_profiles.create_index([("region", 1), ("date", -1)])
            await self.db.argo_profiles.create_index([("float_id", 1), ("cycle_number", 1)])
            
            # Text search index
            await self.db.argo_profiles.create_index([("$**", "text")])
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.warning(f"Index creation failed: {e}")
    
    async def store_profile(self, profile_data: Dict[str, Any]) -> bool:
        """Store ARGO profile in database."""
        try:
            # Check if profile already exists
            existing = await self.db.argo_profiles.find_one({
                "float_id": profile_data.get("float_id"),
                "cycle_number": profile_data.get("cycle_number")
            })
            
            if existing:
                # Update existing profile
                await self.db.argo_profiles.replace_one(
                    {"_id": existing["_id"]},
                    profile_data
                )
                logger.debug(f"Updated profile: {profile_data.get('float_id')}")
            else:
                # Insert new profile
                await self.db.argo_profiles.insert_one(profile_data)
                logger.debug(f"Inserted new profile: {profile_data.get('float_id')}")
            
            return True
            
        except Exception as e:
            logger.error(f"Profile storage failed: {e}")
            return False
    
    async def get_profile(self, float_id: str, cycle_number: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Retrieve specific ARGO profile."""
        try:
            query = {"float_id": float_id}
            if cycle_number is not None:
                query["cycle_number"] = cycle_number
            
            profile = await self.db.argo_profiles.find_one(query, {"_id": 0})
            return profile
            
        except Exception as e:
            logger.error(f"Profile retrieval failed: {e}")
            return None
    
    async def search_profiles(self, query_params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Search profiles based on query parameters."""
        try:
            mongo_query = self._build_mongo_query(query_params)
            
            cursor = self.db.argo_profiles.find(mongo_query, {"_id": 0}).limit(50)
            profiles = await cursor.to_list(length=50)
            
            return profiles
            
        except Exception as e:
            logger.error(f"Profile search failed: {e}")
            return []
    
    def _build_mongo_query(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Build MongoDB query from parameters."""
        mongo_query = {}
        
        # Region filter
        if "region" in query_params:
            mongo_query["region"] = {"$regex": query_params["region"], "$options": "i"}
        
        # Coordinate-based search
        if "coordinates" in query_params:
            coords = query_params["coordinates"]
            mongo_query["coordinates"] = {
                "$near": {
                    "$geometry": {"type": "Point", "coordinates": [coords["lon"], coords["lat"]]},
                    "$maxDistance": 100000  # 100km radius
                }
            }
        
        # Parameter availability
        if "parameters" in query_params:
            for param in query_params["parameters"]:
                mongo_query[f"measurements.{param}"] = {"$exists": True, "$ne": None}
        
        # Date range
        if "time_reference" in query_params:
            time_ref = query_params["time_reference"]
            if time_ref.isdigit():  # Year
                year = int(time_ref)
                mongo_query["date"] = {
                    "$gte": datetime(year, 1, 1),
                    "$lt": datetime(year + 1, 1, 1)
                }
        
        return mongo_query
    
    async def count_profiles(self) -> int:
        """Get total number of profiles in database."""
        try:
            count = await self.db.argo_profiles.count_documents({})
            return count
        except Exception as e:
            logger.error(f"Profile counting failed: {e}")
            return 0
    
    async def disconnect(self):
        """Close MongoDB connection."""
        if self.client:
            self.client.close()

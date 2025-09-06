# =====================================================================================
# FILE: backend/app/services/history_service.py
# PURPOSE: User conversation history management
# =====================================================================================

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient

logger = logging.getLogger(__name__)

class HistoryService:
    """Manage user conversation history for context-aware responses."""
    
    def __init__(self, mongodb_client):
        self.mongodb_client = mongodb_client
        self.collection_name = "user_history"
        
    async def add_interaction(self, user_id: str, query: str, response: str, 
                            metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Add a new interaction to user history."""
        try:
            print(f"[History Service] Storing interaction for user: {user_id}")
            print(f"[History Service] Query: {query[:50]}...")
            print(f"[History Service] Response length: {len(response)} characters")
            
            interaction = {
                "user_id": user_id,
                "query": query,
                "response": response,
                "timestamp": datetime.utcnow(),
                "metadata": metadata or {}
            }
            
            if self.mongodb_client and hasattr(self.mongodb_client, 'db'):
                await self.mongodb_client.db[self.collection_name].insert_one(interaction)
                print("[History Service] Interaction stored successfully")
            else:
                print("[History Service] MongoDB not available, skipping storage")
                
            # Clean old history (keep last 100 interactions per user)
            await self._cleanup_old_history(user_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to add interaction: {e}")
            print(f"[History Service] ERROR: Failed to store interaction: {e}")
            return False
    
    async def get_history(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get user's conversation history."""
        try:
            print(f"[History Service] Retrieving history for user: {user_id}")
            print(f"[History Service] Limit: {limit}")
            
            if not self.mongodb_client or not hasattr(self.mongodb_client, 'db'):
                print("[History Service] MongoDB not available, returning empty history")
                return []
            
            cursor = self.mongodb_client.db[self.collection_name].find(
                {"user_id": user_id},
                {"_id": 0}  # Exclude MongoDB ObjectId
            ).sort("timestamp", -1).limit(limit)
            
            history = await cursor.to_list(length=limit)
            
            # Reverse to get chronological order
            history.reverse()
            
            print(f"[History Service] Retrieved {len(history)} history items")
            return history
            
        except Exception as e:
            logger.error(f"Failed to get history: {e}")
            print(f"[History Service] ERROR: Failed to retrieve history: {e}")
            return []
    
    async def clear_history(self, user_id: str) -> bool:
        """Clear all history for a user."""
        try:
            print(f"[History Service] Clearing history for user: {user_id}")
            
            if not self.mongodb_client or not hasattr(self.mongodb_client, 'db'):
                print("[History Service] MongoDB not available, cannot clear history")
                return False
            
            result = await self.mongodb_client.db[self.collection_name].delete_many(
                {"user_id": user_id}
            )
            
            print(f"[History Service] Cleared {result.deleted_count} history items")
            return True
            
        except Exception as e:
            logger.error(f"Failed to clear history: {e}")
            print(f"[History Service] ERROR: Failed to clear history: {e}")
            return False
    
    async def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get statistics for a user's interactions."""
        try:
            print(f"[History Service] Getting stats for user: {user_id}")
            
            if not self.mongodb_client or not hasattr(self.mongodb_client, 'db'):
                return {"total_queries": 0, "first_interaction": None, "last_interaction": None}
            
            pipeline = [
                {"$match": {"user_id": user_id}},
                {"$group": {
                    "_id": None,
                    "total_queries": {"$sum": 1},
                    "first_interaction": {"$min": "$timestamp"},
                    "last_interaction": {"$max": "$timestamp"}
                }}
            ]
            
            cursor = self.mongodb_client.db[self.collection_name].aggregate(pipeline)
            result = await cursor.to_list(length=1)
            
            if result:
                stats = result[0]
                del stats["_id"]
                print(f"[History Service] User stats: {stats['total_queries']} queries")
                return stats
            else:
                return {"total_queries": 0, "first_interaction": None, "last_interaction": None}
                
        except Exception as e:
            logger.error(f"Failed to get user stats: {e}")
            print(f"[History Service] ERROR: Failed to get stats: {e}")
            return {"total_queries": 0, "first_interaction": None, "last_interaction": None}
    
    async def _cleanup_old_history(self, user_id: str, max_interactions: int = 100):
        """Remove old interactions to prevent unlimited growth."""
        try:
            if not self.mongodb_client or not hasattr(self.mongodb_client, 'db'):
                return
            
            # Count current interactions
            count = await self.mongodb_client.db[self.collection_name].count_documents(
                {"user_id": user_id}
            )
            
            if count > max_interactions:
                # Get timestamp of the Nth most recent interaction
                cursor = self.mongodb_client.db[self.collection_name].find(
                    {"user_id": user_id}
                ).sort("timestamp", -1).skip(max_interactions).limit(1)
                
                oldest_to_keep = await cursor.to_list(length=1)
                
                if oldest_to_keep:
                    cutoff_timestamp = oldest_to_keep[0]["timestamp"]
                    
                    # Delete interactions older than cutoff
                    result = await self.mongodb_client.db[self.collection_name].delete_many({
                        "user_id": user_id,
                        "timestamp": {"$lt": cutoff_timestamp}
                    })
                    
                    print(f"[History Service] Cleaned up {result.deleted_count} old interactions")
                    
        except Exception as e:
            logger.warning(f"History cleanup failed: {e}")
    
    async def search_history(self, user_id: str, search_term: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search user's history for specific terms."""
        try:
            print(f"[History Service] Searching history for: {search_term}")
            
            if not self.mongodb_client or not hasattr(self.mongodb_client, 'db'):
                return []
            
            # Text search in queries and responses
            cursor = self.mongodb_client.db[self.collection_name].find({
                "user_id": user_id,
                "$or": [
                    {"query": {"$regex": search_term, "$options": "i"}},
                    {"response": {"$regex": search_term, "$options": "i"}}
                ]
            }, {"_id": 0}).sort("timestamp", -1).limit(limit)
            
            results = await cursor.to_list(length=limit)
            
            print(f"[History Service] Found {len(results)} matching interactions")
            return results
            
        except Exception as e:
            logger.error(f"History search failed: {e}")
            print(f"[History Service] ERROR: Search failed: {e}")
            return []
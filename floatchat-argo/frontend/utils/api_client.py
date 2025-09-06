# # frontend/utils/api_client.py
# """
# API client for communicating with FloatChat ARGO backend.
# Handles HTTP requests, error handling, and response parsing.
# """

# import requests
# import streamlit as st
# from typing import Dict, Any, Optional, List
# import logging

# logger = logging.getLogger(__name__)

# class APIClient:
#     """Client for FloatChat ARGO backend API"""
    
#     def __init__(self, base_url: str = None):
#         self.base_url = base_url or st.secrets.get("backend_url", "http://localhost:8000")
#         self.session = requests.Session()
#         self.session.headers.update({
#             "Content-Type": "application/json",
#             "User-Agent": "FloatChat-Frontend/1.0"
#         })
    
#     def _make_request(self, method: str, endpoint: str, **kwargs) -> Optional[Dict[str, Any]]:
#         """Make HTTP request with error handling"""
#         url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
#         try:
#             response = self.session.request(method, url, timeout=30, **kwargs)
#             response.raise_for_status()
#             return response.json()
        
#         except requests.exceptions.ConnectionError:
#             st.error("Cannot connect to backend service. Please check if the server is running.")
#             logger.error(f"Connection error to {url}")
#             return None
        
#         except requests.exceptions.Timeout:
#             st.error("Request timed out. The backend service may be overloaded.")
#             logger.error(f"Timeout error for {url}")
#             return None
        
#         except requests.exceptions.HTTPError as e:
#             if response.status_code == 422:
#                 st.error("Invalid request format. Please check your input.")
#             elif response.status_code == 500:
#                 st.error("Backend service error. Please try again later.")
#             else:
#                 st.error(f"HTTP error: {response.status_code}")
            
#             logger.error(f"HTTP error {response.status_code} for {url}: {e}")
#             return None
        
#         except requests.exceptions.RequestException as e:
#             st.error(f"Request failed: {str(e)}")
#             logger.error(f"Request error for {url}: {e}")
#             return None
    
#     def query_argo_data(self, query: str, session_id: str = None, 
#                        filters: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
#         """Send query to ARGO RAG system"""
#         payload = {
#             "query": query,
#             "session_id": session_id or "default",
#             "filters": filters or {}
#         }
        
#         return self._make_request("POST", "/api/v1/query", json=payload)
    
#     def get_profile_data(self, profile_id: str) -> Optional[Dict[str, Any]]:
#         """Get specific profile data"""
#         return self._make_request("GET", f"/api/v1/profile/{profile_id}")
    
#     def get_visualization_data(self, viz_type: str, **params) -> Optional[Dict[str, Any]]:
#         """Get data for visualizations"""
#         query_params = "&".join([f"{k}={v}" for k, v in params.items()])
#         endpoint = f"/api/v1/visualize/{viz_type}?{query_params}"
#         return self._make_request("GET", endpoint)
    
#     def health_check(self) -> bool:
#         """Check if backend service is healthy"""
#         try:
#             result = self._make_request("GET", "/health")
#             return result is not None and result.get("status") == "healthy"
#         except:
#             return False
    
#     def get_system_stats(self) -> Optional[Dict[str, Any]]:
#         """Get system statistics"""
#         return self._make_request("GET", "/api/v1/stats")

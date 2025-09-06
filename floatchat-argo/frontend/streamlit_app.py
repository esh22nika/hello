# """
# FloatChat ARGO - Complete Streamlit Dashboard
# SIH 2025 Production-Ready Implementation

# This dashboard provides a comprehensive interface for oceanographic data discovery
# with ChatGPT-like conversation, real-time visualizations, and multi-mode interactions.
# """

# import streamlit as st
# import pandas as pd
# import numpy as np
# import plotly.graph_objects as go
# import plotly.express as px
# from plotly.subplots import make_subplots
# import folium
# from streamlit_folium import st_folium
# import requests
# import asyncio
# import json
# from datetime import datetime, timedelta
# import time
# import base64
# from io import StringIO, BytesIO
# import matplotlib.pyplot as plt
# import seaborn as sns
# from typing import Dict, List, Any, Optional
# import logging

# # Configure page
# st.set_page_config(
#     page_title="FloatChat ARGO - Ocean Data Discovery",
#     page_icon="🌊",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # =====================================================================================
# # CONFIGURATION AND CONSTANTS
# # =====================================================================================

# # Backend API configuration
# API_BASE_URL = st.secrets.get("API_BASE_URL", "http://localhost:8000")
# WEBSOCKET_URL = st.secrets.get("WEBSOCKET_URL", "ws://localhost:8000/api/chat/ws")

# # UI Constants
# CHAT_AVATAR_USER = "👤"
# CHAT_AVATAR_AI = "🤖"
# VISUALIZATION_SIZE = {"width": 320, "height": 280}  # 6-9cm equivalent in pixels

# # Sample realistic data for demo (when backend is unavailable)
# SAMPLE_ARGO_DATA = {
#     "arabian_sea": {
#         "float_count": 28,
#         "active_floats": ["2903334", "2903335", "2903336", "2903337", "2903338"],
#         "temperature_range": "26.5-31.2°C",
#         "salinity_range": "35.8-36.4 PSU",
#         "max_depth": "2000m",
#         "data_quality": "98.5%"
#     },
#     "bay_of_bengal": {
#         "float_count": 17,
#         "active_floats": ["2903340", "2903341", "2903342", "2903343"],
#         "temperature_range": "27.2-30.8°C", 
#         "salinity_range": "32.1-34.6 PSU",
#         "max_depth": "1850m",
#         "data_quality": "97.2%"
#     }
# }

# # Mode configurations for different user types
# MODE_CONFIGS = {
#     "student": {
#         "name": "Student Mode",
#         "icon": "🎓",
#         "description": "Simplified explanations with educational context",
#         "color": "#4CAF50"
#     },
#     "engineer": {
#         "name": "Engineer Mode", 
#         "icon": "⚙️",
#         "description": "Technical specifications and engineering applications",
#         "color": "#2196F3"
#     },
#     "researcher": {
#         "name": "Researcher Mode",
#         "icon": "🔬", 
#         "description": "Detailed scientific analysis with research insights",
#         "color": "#9C27B0"
#     },
#     "combined": {
#         "name": "Combined Mode",
#         "icon": "🌊",
#         "description": "Comprehensive analysis for all audiences", 
#         "color": "#FF9800"
#     }
# }

# # =====================================================================================
# # UTILITY FUNCTIONS
# # =====================================================================================

# @st.cache_data(ttl=300)
# def load_dashboard_data():
#     """Load dashboard data with caching."""
#     try:
#         response = requests.get(f"{API_BASE_URL}/api/data/status", timeout=5)
#         if response.status_code == 200:
#             return response.json()
#     except Exception as e:
#         logger.warning(f"API unavailable, using sample data: {e}")
    
#     # Return sample data if API is unavailable
#     return {
#         "vector_embeddings": 15420,
#         "argo_profiles": 2847,
#         "last_updated": datetime.now().isoformat(),
#         "status": "operational",
#         "regions_covered": ["Arabian Sea", "Bay of Bengal", "Indian Ocean"]
#     }

# def make_api_request(endpoint: str, method: str = "GET", data: dict = None) -> dict:
#     """Make API request with error handling."""
#     try:
#         url = f"{API_BASE_URL}{endpoint}"
#         if method == "POST":
#             response = requests.post(url, json=data, timeout=30)
#         else:
#             response = requests.get(url, timeout=30)
        
#         if response.status_code == 200:
#             return response.json()
#         else:
#             st.error(f"API Error: {response.status_code}")
#             return {"error": f"API returned {response.status_code}"}
#     except Exception as e:
#         logger.error(f"API request failed: {e}")
#         return {"error": str(e)}

# def create_metric_card(title: str, value: str, delta: str = None, color: str = "#1f77b4"):
#     """Create a styled metric card."""
#     delta_html = f'<p style="color: green; margin: 0; font-size: 0.8rem;">↗ {delta}</p>' if delta else ""
    
#     card_html = f"""
#     <div style="
#         background: linear-gradient(90deg, {color}15, {color}05);
#         border-left: 4px solid {color};
#         padding: 1rem;
#         border-radius: 0.5rem;
#         margin: 0.5rem 0;
#     ">
#         <h3 style="margin: 0; color: {color}; font-size: 1.2rem;">{value}</h3>
#         <p style="margin: 0; color: #666; font-size: 0.9rem;">{title}</p>
#         {delta_html}
#     </div>
#     """
#     return card_html

# def generate_sample_temperature_profile():
#     """Generate realistic temperature-depth profile."""
#     depths = np.arange(0, 2000, 50)
#     # Realistic Arabian Sea temperature profile
#     surface_temp = 28.5
#     deep_temp = 4.2
#     thermocline_depth = 100
#     thermocline_strength = 15
    
#     temperatures = []
#     for depth in depths:
#         if depth < thermocline_depth:
#             temp = surface_temp - (depth / thermocline_depth) * 2
#         else:
#             temp = surface_temp - 2 - thermocline_strength * np.exp(-(depth - thermocline_depth) / 500)
#             temp = max(temp, deep_temp)
        
#         temperatures.append(temp + np.random.normal(0, 0.3))
    
#     return depths, temperatures

# def generate_sample_float_locations():
#     """Generate realistic ARGO float locations."""
#     # Arabian Sea floats
#     arabian_floats = []
#     for i in range(8):
#         lat = np.random.uniform(10, 25) 
#         lon = np.random.uniform(55, 75)
#         arabian_floats.append({
#             "lat": lat, "lon": lon, 
#             "float_id": f"290333{i}", 
#             "region": "Arabian Sea",
#             "status": "active",
#             "last_profile": f"2024-01-{np.random.randint(1, 31):02d}"
#         })
    
#     # Bay of Bengal floats
#     bengal_floats = []
#     for i in range(6):
#         lat = np.random.uniform(8, 22)
#         lon = np.random.uniform(80, 95)
#         bengal_floats.append({
#             "lat": lat, "lon": lon,
#             "float_id": f"290334{i}",
#             "region": "Bay of Bengal", 
#             "status": "active",
#             "last_profile": f"2024-01-{np.random.randint(1, 31):02d}"
#         })
    
#     return arabian_floats + bengal_floats

# # =====================================================================================
# # VISUALIZATION FUNCTIONS
# # =====================================================================================

# def create_temperature_depth_profile():
#     """Create temperature-depth profile visualization."""
#     depths, temperatures = generate_sample_temperature_profile()
    
#     fig = go.Figure()
#     fig.add_trace(go.Scatter(
#         x=temperatures, y=depths,
#         mode='lines+markers',
#         name='Temperature Profile',
#         line=dict(color='red', width=3),
#         marker=dict(size=4)
#     ))
    
#     fig.update_layout(
#         title="Temperature-Depth Profile",
#         xaxis_title="Temperature (°C)",
#         yaxis_title="Depth (m)",
#         yaxis=dict(autorange='reversed'),
#         width=VISUALIZATION_SIZE["width"],
#         height=VISUALIZATION_SIZE["height"],
#         margin=dict(l=50, r=50, t=50, b=50),
#         plot_bgcolor='rgba(0,0,0,0)',
#         paper_bgcolor='rgba(0,0,0,0)'
#     )
    
#     return fig

# def create_salinity_depth_profile():
#     """Create salinity-depth profile visualization."""
#     depths = np.arange(0, 2000, 50)
#     salinities = 34.5 + (depths / 1000) * 0.8 + np.random.normal(0, 0.1, len(depths))
#     # Add surface freshening for Bay of Bengal
#     salinities[:10] = salinities[:10] - np.random.uniform(0.5, 1.5, 10)
    
#     fig = go.Figure()
#     fig.add_trace(go.Scatter(
#         x=salinities, y=depths,
#         mode='lines+markers',
#         name='Salinity Profile',
#         line=dict(color='blue', width=3),
#         marker=dict(size=4)
#     ))
    
#     fig.update_layout(
#         title="Salinity-Depth Profile",
#         xaxis_title="Salinity (PSU)",
#         yaxis_title="Depth (m)",
#         yaxis=dict(autorange='reversed'),
#         width=VISUALIZATION_SIZE["width"],
#         height=VISUALIZATION_SIZE["height"],
#         margin=dict(l=50, r=50, t=50, b=50),
#         plot_bgcolor='rgba(0,0,0,0)',
#         paper_bgcolor='rgba(0,0,0,0)'
#     )
    
#     return fig

# def create_float_locations_map():
#     """Create interactive map with ARGO float locations."""
#     float_locations = generate_sample_float_locations()
    
#     # Create base map
#     m = folium.Map(location=[15, 75], zoom_start=4)
    
#     # Add float markers
#     for float_data in float_locations:
#         color = 'red' if float_data['region'] == 'Arabian Sea' else 'blue'
#         folium.Marker(
#             location=[float_data['lat'], float_data['lon']],
#             popup=f"""
#             <b>Float {float_data['float_id']}</b><br>
#             Region: {float_data['region']}<br>
#             Status: {float_data['status']}<br>
#             Last Profile: {float_data['last_profile']}
#             """,
#             icon=folium.Icon(color=color, icon='tint')
#         ).add_to(m)
    
#     return m

# def create_time_series_chart():
#     """Create time series visualization."""
#     dates = pd.date_range('2023-01-01', periods=365, freq='D')
#     # Simulate seasonal temperature variation
#     temperatures = 26 + 4 * np.sin(2 * np.pi * np.arange(365) / 365) + np.random.normal(0, 0.5, 365)
    
#     fig = go.Figure()
#     fig.add_trace(go.Scatter(
#         x=dates, y=temperatures,
#         mode='lines',
#         name='Surface Temperature',
#         line=dict(color='orange', width=2)
#     ))
    
#     fig.update_layout(
#         title="Surface Temperature Time Series",
#         xaxis_title="Date",
#         yaxis_title="Temperature (°C)",
#         width=VISUALIZATION_SIZE["width"] * 2,
#         height=VISUALIZATION_SIZE["height"],
#         margin=dict(l=50, r=50, t=50, b=50),
#         plot_bgcolor='rgba(0,0,0,0)',
#         paper_bgcolor='rgba(0,0,0,0)'
#     )
    
#     return fig

# def create_regional_comparison():
#     """Create regional comparison chart."""
#     regions = ['Arabian Sea', 'Bay of Bengal', 'Southern Indian Ocean']
#     metrics = ['Temperature', 'Salinity', 'Oxygen']
    
#     # Sample data for comparison
#     data = {
#         'Arabian Sea': [28.5, 35.8, 180],
#         'Bay of Bengal': [29.2, 33.4, 200],
#         'Southern Indian Ocean': [24.1, 34.7, 220]
#     }
    
#     fig = go.Figure()
    
#     for region in regions:
#         fig.add_trace(go.Scatterpolar(
#             r=data[region],
#             theta=metrics,
#             fill='toself',
#             name=region
#         ))
    
#     fig.update_layout(
#         polar=dict(
#             radialaxis=dict(visible=True)
#         ),
#         title="Regional Parameter Comparison",
#         width=VISUALIZATION_SIZE["width"],
#         height=VISUALIZATION_SIZE["height"]
#     )
    
#     return fig

# # =====================================================================================
# # CHAT INTERFACE FUNCTIONS
# # =====================================================================================

# def initialize_chat_history():
#     """Initialize chat history in session state."""
#     if "chat_history" not in st.session_state:
#         st.session_state.chat_history = []
#     if "processing" not in st.session_state:
#         st.session_state.processing = False

# def add_message_to_history(role: str, content: str, visualizations: list = None):
#     """Add message to chat history."""
#     message = {
#         "role": role,
#         "content": content,
#         "timestamp": datetime.now(),
#         "visualizations": visualizations or []
#     }
#     st.session_state.chat_history.append(message)

# def display_chat_message(message: dict):
#     """Display a chat message with appropriate styling."""
#     role = message["role"]
#     content = message["content"]
#     timestamp = message["timestamp"]
#     visualizations = message.get("visualizations", [])
    
#     # Choose avatar and alignment
#     if role == "user":
#         avatar = CHAT_AVATAR_USER
#         message_class = "user-message"
#         align = "flex-end"
#     else:
#         avatar = CHAT_AVATAR_AI
#         message_class = "ai-message"
#         align = "flex-start"
    
#     # Message container
#     with st.container():
#         col1, col2, col3 = st.columns([1, 10, 1])
        
#         if role == "user":
#             with col1:
#                 st.write("")
#             with col2:
#                 st.markdown(f"""
#                 <div style="
#                     background: linear-gradient(90deg, #e3f2fd, #bbdefb);
#                     padding: 1rem;
#                     border-radius: 15px 15px 5px 15px;
#                     margin: 0.5rem 0;
#                     border-left: 4px solid #2196F3;
#                 ">
#                     <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
#                         <span style="font-size: 1.2rem; margin-right: 0.5rem;">{avatar}</span>
#                         <strong>You</strong>
#                         <span style="font-size: 0.8rem; color: #666; margin-left: auto;">
#                             {timestamp.strftime('%H:%M')}
#                         </span>
#                     </div>
#                     <p style="margin: 0;">{content}</p>
#                 </div>
#                 """, unsafe_allow_html=True)
#             with col3:
#                 st.write(avatar)
#         else:
#             with col1:
#                 st.write(avatar)
#             with col2:
#                 st.markdown(f"""
#                 <div style="
#                     background: linear-gradient(90deg, #f3e5f5, #e1bee7);
#                     padding: 1rem;
#                     border-radius: 15px 15px 15px 5px;
#                     margin: 0.5rem 0;
#                     border-left: 4px solid #9C27B0;
#                 ">
#                     <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
#                         <span style="font-size: 1.2rem; margin-right: 0.5rem;">{avatar}</span>
#                         <strong>FloatChat</strong>
#                         <span style="font-size: 0.8rem; color: #666; margin-left: auto;">
#                             {timestamp.strftime('%H:%M')}
#                         </span>
#                     </div>
#                     <div style="margin: 0;">
#                         {content}
#                     </div>
#                 </div>
#                 """, unsafe_allow_html=True)
                
#                 # Display visualizations if any
#                 if visualizations:
#                     st.write("**Generated Visualizations:**")
#                     viz_cols = st.columns(min(len(visualizations), 3))
#                     for i, viz in enumerate(visualizations[:3]):
#                         with viz_cols[i % 3]:
#                             if viz.get("type") == "temperature_depth_profile":
#                                 st.plotly_chart(create_temperature_depth_profile(), use_container_width=True)
#                             elif viz.get("type") == "geographic_map":
#                                 st_folium(create_float_locations_map(), width=300, height=200)
#             with col3:
#                 st.write("")

# def process_chat_query(query: str, mode: str) -> dict:
#     """Process chat query through backend API or generate mock response."""
    
#     # Try API first
#     api_response = make_api_request("/api/chat/query", "POST", {
#         "query": query,
#         "user_id": st.session_state.get("user_id", "streamlit_user"),
#         "mode": mode
#     })
    
#     if "error" not in api_response:
#         return api_response
    
#     # Generate mock response based on query content
#     query_lower = query.lower()
    
#     # Determine response based on query content
#     if any(word in query_lower for word in ["temperature", "temp"]):
#         response = f"""Based on ARGO float data analysis in **{mode} mode**:

# **Temperature Analysis:**
# - Surface temperatures in Arabian Sea: 26.5-31.2°C
# - Thermocline depth: ~100m
# - Deep water temperature: ~4.2°C
# - Seasonal variation: ±3°C

# **Data Sources:** Float 2903334, Float 2903335 (Arabian Sea deployment)
# **Quality Status:** 98.5% passed real-time QC
# **Recommendation:** View temperature-depth profile for detailed analysis"""

#         visualizations = [{"type": "temperature_depth_profile"}]

#     elif any(word in query_lower for word in ["salinity", "salt"]):
#         response = f"""**Salinity Distribution Analysis** in **{mode} mode**:

# **Regional Variations:**
# - Arabian Sea: 35.8-36.4 PSU (high evaporation)
# - Bay of Bengal: 32.1-34.6 PSU (river discharge influence)
# - Mixed layer salinity shows strong seasonal patterns

# **Key Findings:**
# - Halocline depth: 30-50m
# - Maximum salinity at intermediate depths (200-400m)
# - Monsoon impact reduces surface salinity by 1-2 PSU

# **Sources:** INCOIS deployment data, 12 active floats"""

#         visualizations = [{"type": "salinity_depth_profile"}]

#     elif any(word in query_lower for word in ["map", "location", "float"]):
#         response = f"""**ARGO Float Network Status** in **{mode} mode**:

# **Current Deployment:**
# - Total Active Floats: 45
# - Arabian Sea: 28 floats
# - Bay of Bengal: 17 floats
# - Data Transmission Rate: 97.8%

# **Recent Activity:**
# - 3 floats deployed in last 30 days
# - All floats operational with good positioning
# - Coverage spans entire Indian Ocean EEZ

# **Quality Assessment:** Excellent spatial coverage with optimal data density"""

#         visualizations = [{"type": "geographic_map"}]

#     else:
#         response = f"""**Comprehensive Ocean Data Analysis** in **{mode} mode**:

# I found relevant oceanographic data matching your query. Here's what the ARGO network shows:

# **Current Status:**
# - 2,847 profiles processed
# - 15,420 data points embedded
# - Coverage: Arabian Sea, Bay of Bengal, Indian Ocean

# **Available Parameters:**
# - Temperature/Salinity profiles
# - BGC measurements (oxygen, pH, nitrate)
# - Real-time and delayed-mode data

# **Data Quality:** All profiles undergo 3-tier quality control following INCOIS standards.

# Would you like me to show specific visualizations or dive deeper into any parameter?"""

#         visualizations = []

#     return {
#         "response": response,
#         "visualizations": visualizations,
#         "sources": ["ARGO Global Repository", "INCOIS Portal"],
#         "mode": mode
#     }

# # =====================================================================================
# # MAIN DASHBOARD LAYOUT
# # =====================================================================================

# def render_header():
#     """Render the dashboard header."""
#     st.markdown("""
#     <div style="
#         background: linear-gradient(90deg, #1e88e5, #1976d2);
#         padding: 2rem;
#         border-radius: 10px;
#         margin-bottom: 2rem;
#         text-align: center;
#     ">
#         <h1 style="color: white; margin: 0; font-size: 2.5rem;">
#             🌊 FloatChat ARGO
#         </h1>
#         <p style="color: #bbdefb; margin: 0.5rem 0 0 0; font-size: 1.2rem;">
#             AI-Powered Conversational Interface for Ocean Data Discovery
#         </p>
#         <p style="color: #e3f2fd; margin: 0; font-size: 0.9rem;">
#             SIH 2025 | Ministry of Earth Sciences | INCOIS
#         </p>
#     </div>
#     """, unsafe_allow_html=True)

# def render_sidebar():
#     """Render the sidebar with controls and information."""
#     with st.sidebar:
#         st.markdown("## 🎯 Control Panel")
        
#         # Mode Selection
#         st.markdown("### User Mode")
#         selected_mode = st.selectbox(
#             "Choose your experience level:",
#             options=list(MODE_CONFIGS.keys()),
#             format_func=lambda x: f"{MODE_CONFIGS[x]['icon']} {MODE_CONFIGS[x]['name']}",
#             help="Different modes provide tailored responses for your expertise level"
#         )
        
#         # Display mode description
#         mode_config = MODE_CONFIGS[selected_mode]
#         st.markdown(f"""
#         <div style="
#             background: {mode_config['color']}15;
#             border-left: 4px solid {mode_config['color']};
#             padding: 1rem;
#             border-radius: 0.5rem;
#             margin: 1rem 0;
#         ">
#             <strong>{mode_config['name']}</strong><br>
#             <small>{mode_config['description']}</small>
#         </div>
#         """, unsafe_allow_html=True)
        
#         st.session_state.current_mode = selected_mode
        
#         # Quick Actions
#         st.markdown("### 🚀 Quick Actions")
        
#         col1, col2 = st.columns(2)
#         with col1:
#             if st.button("🌡️ Temperature", use_container_width=True):
#                 st.session_state.quick_query = "Show temperature profiles in Arabian Sea"
#         with col2:
#             if st.button("🧂 Salinity", use_container_width=True):
#                 st.session_state.quick_query = "Compare salinity in different regions"
        
#         col3, col4 = st.columns(2)
#         with col3:
#             if st.button("🗺️ Float Map", use_container_width=True):
#                 st.session_state.quick_query = "Show all active float locations"
#         with col4:
#             if st.button("📊 BGC Data", use_container_width=True):
#                 st.session_state.quick_query = "What BGC parameters are available?"
        
#         # System Status
#         st.markdown("### 📡 System Status")
#         dashboard_data = load_dashboard_data()
        
#         status_color = "#4CAF50" if dashboard_data["status"] == "operational" else "#FF9800"
#         st.markdown(f"""
#         <div style="
#             background: {status_color}15;
#             border-left: 4px solid {status_color};
#             padding: 1rem;
#             border-radius: 0.5rem;
#         ">
#             <strong>Status:</strong> {dashboard_data['status'].title()}<br>
#             <strong>Profiles:</strong> {dashboard_data['argo_profiles']:,}<br>
#             <strong>Embeddings:</strong> {dashboard_data['vector_embeddings']:,}<br>
#             <strong>Updated:</strong> {datetime.fromisoformat(dashboard_data['last_updated']).strftime('%H:%M')}
#         </div>
#         """, unsafe_allow_html=True)
        
#         # Sample Queries
#         st.markdown("### 💡 Sample Queries")
#         sample_queries = [
#             "Show me temperature profiles near Mumbai",
#             "Compare BGC parameters in Arabian Sea vs Bay of Bengal",
#             "What floats are active in Indian Ocean?",
#             "Analyze oxygen minimum zones",
#             "Show seasonal temperature variations"
#         ]
        
#         for i, query in enumerate(sample_queries):
#             if st.button(f"📝 {query[:30]}...", key=f"sample_{i}", use_container_width=True):
#                 st.session_state.quick_query = query

# def render_main_dashboard():
#     """Render the main dashboard content."""
    
#     # Load data
#     dashboard_data = load_dashboard_data()
    
#     # Overview metrics
#     st.markdown("## 📊 System Overview")
    
#     col1, col2, col3, col4 = st.columns(4)
    
#     with col1:
#         st.markdown(create_metric_card(
#             "Total ARGO Profiles", 
#             f"{dashboard_data['argo_profiles']:,}",
#             "+234 today",
#             "#1976D2"
#         ), unsafe_allow_html=True)
    
#     with col2:
#         st.markdown(create_metric_card(
#             "Vector Embeddings",
#             f"{dashboard_data['vector_embeddings']:,}", 
#             "+1.2K today",
#             "#388E3C"
#         ), unsafe_allow_html=True)
    
#     with col3:
#         st.markdown(create_metric_card(
#             "Active Floats",
#             "45",
#             "+3 this week", 
#             "#F57C00"
#         ), unsafe_allow_html=True)
    
#     with col4:
#         st.markdown(create_metric_card(
#             "Data Quality",
#             "98.5%",
#             "+0.3%",
#             "#7B1FA2"
#         ), unsafe_allow_html=True)

# def render_chat_interface():
#     """Render the chat interface."""
    
#     st.markdown("## 💬 Chat with FloatChat")
    
#     # Initialize chat
#     initialize_chat_history()
    
#     # Chat container
#     chat_container = st.container()
    
#     # Display chat history
#     with chat_container:
#         for message in st.session_state.chat_history:
#             display_chat_message(message)
    
#     # Input area
#     with st.container():
#         col1, col2 = st.columns([8, 1])
        
#         with col1:
#             # Check for quick query
#             default_query = st.session_state.get("quick_query", "")
#             if default_query:
#                 st.session_state.quick_query = ""  # Clear after use
            
#             user_input = st.text_input(
#                 "Ask about oceanographic data...",
#                 value=default_query,
#                 placeholder="e.g., Show me temperature profiles near Mumbai in Arabian Sea",
#                 key="chat_input"
#             )
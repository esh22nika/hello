# =====================================================================================
# FILE: streamlit_dashboard.py
# PURPOSE: Enhanced Streamlit dashboard with real data integration and comprehensive logging
# =====================================================================================

import streamlit as st
import asyncio
import sys
import os
from pathlib import Path
import json
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta
import time
import logging
import traceback
from typing import Optional, Dict, List, Any
import warnings
warnings.filterwarnings('ignore')

# Configure comprehensive logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('floatchat_dashboard.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

print("=" * 80)
print("🌊 FLOATCHAT ARGO DASHBOARD - SIH 2025 STARTING UP")
print("=" * 80)
print(f"📅 Startup Time: {datetime.now()}")
print(f"🐍 Python Version: {sys.version}")
print(f"📂 Working Directory: {os.getcwd()}")

# Setup backend imports with comprehensive error handling
def setup_backend_imports():
    """Setup backend imports with detailed logging."""
    print("\n[IMPORT] Setting up backend imports...")
    
    backend_dir = Path(__file__).parent / "backend"
    if not backend_dir.exists():
        print(f"❌ [IMPORT] Backend directory not found at: {backend_dir}")
        return False
    
    print(f"✅ [IMPORT] Backend directory found: {backend_dir}")
    
    # Add to Python path
    sys.path.insert(0, str(backend_dir))
    sys.path.insert(0, str(backend_dir / "app"))
    
    print(f"✅ [IMPORT] Added to Python path")
    return True

# Import services with real error handling and fallbacks
print("\n[IMPORT] Importing backend services...")

# Initialize services dictionary
services_status = {}

try:
    if setup_backend_imports():
        print("[IMPORT] Attempting to import real backend services...")
        
        # Import configuration first
        try:
            from app.config import settings
            print("✅ [IMPORT] Configuration imported successfully")
            services_status['config'] = True
        except Exception as e:
            print(f"⚠️ [IMPORT] Configuration import failed: {e}")
            services_status['config'] = False
            # Create fallback settings
            class Settings:
                MONGODB_URL = "mongodb://localhost:27017/floatchat"
                MISTRAL_API_KEY = None
                GROQ_API_KEY = None
                FAISS_INDEX_PATH = "data/indexes/faiss_index"
            settings = Settings()
        
        # Import services
        service_imports = {
            'rag_pipeline': 'app.services.rag_pipeline.RAGPipeline',
            'llm_service': 'app.services.llm_service.LLMService',
            'history_service': 'app.services.history_service.HistoryService',
            'mcp_service': 'app.services.mcp_service.MCPService',
            'visualization_service': 'app.services.visualization_service.VisualizationService',
            'vector_store': 'app.database.vector_store.FaissVectorStore',
            'mongodb_client': 'app.database.mongodb_client.MongoDBClient',
            'argo_crawler': 'app.data_ingestion.argo_ftp_crawler.ArgoFTPCrawler',
            'incois_scraper': 'app.data_ingestion.incois_scraper.INCOISScraper',
            'data_exporter': 'app.utils.data_export.DataExporter',
            'map_generator': 'app.components.leaflet_maps.LeafletMapGenerator'
        }
        
        real_services = {}
        
        for service_name, import_path in service_imports.items():
            try:
                module_path, class_name = import_path.rsplit('.', 1)
                module = __import__(module_path, fromlist=[class_name])
                service_class = getattr(module, class_name)
                real_services[service_name] = service_class
                print(f"✅ [IMPORT] {service_name} imported successfully")
                services_status[service_name] = True
            except Exception as e:
                print(f"⚠️ [IMPORT] {service_name} import failed: {e}")
                services_status[service_name] = False
                real_services[service_name] = None
        
        REAL_BACKEND = True
        
    else:
        REAL_BACKEND = False
        real_services = {}
        
except Exception as e:
    print(f"❌ [IMPORT] Critical import error: {e}")
    REAL_BACKEND = False
    real_services = {}

print(f"\n📊 [IMPORT] Import Summary:")
print(f"   Real Backend: {'✅ Available' if REAL_BACKEND else '❌ Not Available'}")
print(f"   Services Status: {sum(services_status.values())}/{len(services_status)} available")

for service, status in services_status.items():
    status_icon = "✅" if status else "❌"
    print(f"   {status_icon} {service}")

# Create enhanced mock services for development/demo
class EnhancedMockService:
    """Enhanced mock service with realistic data processing and logging."""
    
    def __init__(self, service_name):
        self.service_name = service_name
        self.is_mock = True
        print(f"[MOCK] Initialized {service_name} mock service")
    
    async def process_query(self, query, mode="combined"):
        """Enhanced mock query processing with realistic delays and data."""
        print(f"\n[{self.service_name}] Processing query: '{query[:50]}...'")
        print(f"[{self.service_name}] Mode: {mode}")
        
        # Simulate realistic processing time
        print(f"[{self.service_name}] Extracting query parameters...")
        await asyncio.sleep(0.2)
        
        print(f"[{self.service_name}] Searching vector database...")
        await asyncio.sleep(0.3)
        
        print(f"[{self.service_name}] Retrieving context from MongoDB...")
        await asyncio.sleep(0.2)
        
        print(f"[{self.service_name}] Generating LLM response...")
        await asyncio.sleep(0.5)
        
        # Generate realistic mock data based on query
        mock_data = self._generate_realistic_data(query)
        
        print(f"[{self.service_name}] Processing complete - Generated {len(mock_data)} profiles")
        
        return {
            'response_data': self._generate_response_text(query, mode, len(mock_data)),
            'response': self._generate_response_text(query, mode, len(mock_data)),
            'results': mock_data,
            'visualization_suggestions': self._get_viz_suggestions(query),
            'query_parameters': self._extract_params(query),
            'context_sources': [{'float_id': p['float_id'], 'region': p['region']} for p in mock_data[:3]],
            'structured_data_count': len(mock_data),
            'mode': mode
        }
    
    def _generate_realistic_data(self, query):
        """Generate realistic ARGO profile data based on query."""
        np.random.seed(42)  # Consistent data
        
        query_lower = query.lower()
        
        # Determine region and number of profiles
        if 'arabian sea' in query_lower:
            region = 'Arabian Sea'
            lat_range = (10, 25)
            lon_range = (55, 75)
            n_profiles = np.random.randint(8, 15)
        elif 'bay of bengal' in query_lower:
            region = 'Bay of Bengal'
            lat_range = (5, 22)
            lon_range = (80, 95)
            n_profiles = np.random.randint(6, 12)
        else:
            region = 'Indian Ocean'
            lat_range = (-10, 25)
            lon_range = (40, 100)
            n_profiles = np.random.randint(10, 20)
        
        profiles = []
        
        for i in range(n_profiles):
            float_id = f"290{3300 + i}"
            lat = np.random.uniform(lat_range[0], lat_range[1])
            lon = np.random.uniform(lon_range[0], lon_range[1])
            
            # Generate depth-dependent measurements
            depths = np.arange(5, 2000, 50)
            
            # Regional temperature profiles
            if region == 'Arabian Sea':
                surface_temp = 29.0
                temps = surface_temp * np.exp(-depths / 300) + 4 + np.random.normal(0, 0.3, len(depths))
                surface_sal = 35.8
                sals = surface_sal + depths/2000 + np.random.normal(0, 0.1, len(depths))
            elif region == 'Bay of Bengal':
                surface_temp = 28.5
                temps = surface_temp * np.exp(-depths / 280) + 4 + np.random.normal(0, 0.4, len(depths))
                surface_sal = 33.2
                sals = surface_sal + depths/1500 + np.random.normal(0, 0.15, len(depths))
            else:
                surface_temp = 28.0
                temps = surface_temp * np.exp(-depths / 290) + 4 + np.random.normal(0, 0.35, len(depths))
                surface_sal = 34.7
                sals = surface_sal + depths/1800 + np.random.normal(0, 0.12, len(depths))
            
            # Ensure realistic ranges
            temps = np.maximum(temps, 2.0)
            sals = np.clip(sals, 32.0, 37.0)
            
            measurements = []
            for j, depth in enumerate(depths):
                measurement = {
                    'depth': float(depth),
                    'temperature': float(temps[j]),
                    'salinity': float(sals[j])
                }
                
                # Add BGC data for some profiles
                if np.random.random() > 0.7:
                    measurement['oxygen'] = float(np.random.uniform(150, 250))
                    if np.random.random() > 0.8:
                        measurement['ph'] = float(np.random.uniform(7.8, 8.2))
                
                measurements.append(measurement)
            
            profile = {
                'float_id': float_id,
                'latitude': lat,
                'longitude': lon,
                'coordinates': {'coordinates': [lon, lat]},
                'date': (datetime.now() - timedelta(days=np.random.randint(1, 365))).isoformat(),
                'region': region,
                'measurements': measurements,
                'derived_stats': {
                    'max_depth': float(np.max(depths)),
                    'temperature_mean': float(np.mean(temps)),
                    'salinity_mean': float(np.mean(sals)),
                    'thermocline_depth': float(depths[np.argmax(np.abs(np.gradient(temps)))])
                },
                'data_quality': {
                    'profile_qc': np.random.choice(['A', 'B'], p=[0.8, 0.2]),
                    'temperature_qc': 'A',
                    'salinity_qc': 'A'
                }
            }
            
            profiles.append(profile)
        
        return profiles
    
    def _generate_response_text(self, query, mode, data_count):
        """Generate realistic response text."""
        query_lower = query.lower()
        
        # Mode-specific introductions
        if mode == "student":
            intro = f"Great question! I found {data_count} ARGO float profiles that can help answer this."
        elif mode == "engineer":
            intro = f"Query processed successfully. Retrieved {data_count} profiles with the following technical specifications:"
        elif mode == "researcher":
            intro = f"Analysis complete. Examined {data_count} ARGO profiles revealing the following oceanographic patterns:"
        else:
            intro = f"Based on {data_count} ARGO float profiles, here's what the data shows:"
        
        # Query-specific content
        if 'temperature' in query_lower:
            if 'arabian sea' in query_lower:
                content = " Arabian Sea temperature profiles show characteristic high surface temperatures (28-30°C) with strong thermoclines typically around 100-150m depth. The region exhibits pronounced seasonal variability influenced by monsoon patterns."
            elif 'bay of bengal' in query_lower:
                content = " Bay of Bengal temperature profiles display slightly cooler surface waters (27-29°C) due to freshwater input from major rivers. Thermocline depths vary seasonally, deepening during pre-monsoon periods."
            else:
                content = " Temperature profiles across the Indian Ocean show typical tropical stratification with warm surface layers and exponential decay with depth."
        
        elif 'salinity' in query_lower:
            if 'arabian sea' in query_lower:
                content = " Arabian Sea salinity profiles demonstrate characteristically high values (35-36 PSU) in surface waters due to high evaporation rates and limited freshwater input."
            elif 'bay of bengal' in query_lower:
                content = " Bay of Bengal salinity shows strong seasonal variations with lower surface values (32-34 PSU) during monsoon season due to river discharge and precipitation."
            else:
                content = " Salinity patterns reveal distinct regional characteristics influenced by evaporation, precipitation, and river inputs."
        
        elif 'compare' in query_lower:
            content = " Comparative analysis reveals significant regional differences: Arabian Sea exhibits higher salinity and stronger oxygen minimum zones, while Bay of Bengal shows freshwater influence and seasonal stratification patterns."
        
        else:
            content = f" The data reveals important oceanographic patterns including temperature stratification, salinity gradients, and biogeochemical variability across the region."
        
        # Mode-specific conclusions
        if mode == "student":
            conclusion = " Would you like me to explain any of these oceanographic concepts in more detail?"
        elif mode == "engineer":
            conclusion = " Technical specifications and quality control metrics are available for further analysis."
        elif mode == "researcher":
            conclusion = " This dataset provides valuable insights for climate research and oceanographic modeling applications."
        else:
            conclusion = " Additional visualizations and detailed analysis are available upon request."
        
        return intro + content + conclusion
    
    def _get_viz_suggestions(self, query):
        """Get visualization suggestions based on query."""
        suggestions = []
        query_lower = query.lower()
        
        if 'temperature' in query_lower:
            suggestions.extend(['temperature_depth_profile', 'geographic_map'])
        if 'salinity' in query_lower:
            suggestions.extend(['salinity_depth_profile', 'ts_diagram'])
        if 'compare' in query_lower:
            suggestions.append('profile_comparison')
        if any(region in query_lower for region in ['arabian sea', 'bay of bengal']):
            suggestions.append('geographic_map')
        
        return suggestions or ['temperature_depth_profile', 'geographic_map']
    
    def _extract_params(self, query):
        """Extract parameters from query."""
        params = {}
        query_lower = query.lower()
        
        if 'arabian sea' in query_lower:
            params['region'] = 'Arabian Sea'
        elif 'bay of bengal' in query_lower:
            params['region'] = 'Bay of Bengal'
        elif 'indian ocean' in query_lower:
            params['region'] = 'Indian Ocean'
        
        if 'temperature' in query_lower:
            params['parameters'] = params.get('parameters', []) + ['temperature']
        if 'salinity' in query_lower:
            params['parameters'] = params.get('parameters', []) + ['salinity']
        
        return params

# Initialize services based on availability
def initialize_services():
    """Initialize services with comprehensive status tracking."""
    print("\n[SERVICES] Initializing FloatChat ARGO services...")
    
    services = {}
    initialization_status = {}
    
    if REAL_BACKEND and real_services:
        print("[SERVICES] Attempting to initialize real backend services...")
        
        # Initialize MongoDB client
        try:
            print("[SERVICES] Setting up MongoDB connection...")
            mongodb_client = real_services['mongodb_client'](
                getattr(settings, 'MONGODB_URL', 'mongodb://localhost:27017/floatchat')
            )
            services['mongodb_client'] = mongodb_client
            initialization_status['mongodb_client'] = 'real'
            print("✅ [SERVICES] MongoDB client initialized")
        except Exception as e:
            print(f"⚠️ [SERVICES] MongoDB initialization failed: {e}")
            services['mongodb_client'] = EnhancedMockService("MongoDB")
            initialization_status['mongodb_client'] = 'mock'
        
        # Initialize Vector Store
        try:
            print("[SERVICES] Setting up FAISS vector store...")
            vector_store = real_services['vector_store'](
                dimension=384,
                index_path=getattr(settings, 'FAISS_INDEX_PATH', 'data/indexes/faiss_index')
            )
            services['vector_store'] = vector_store
            initialization_status['vector_store'] = 'real'
            print("✅ [SERVICES] FAISS vector store initialized")
        except Exception as e:
            print(f"⚠️ [SERVICES] Vector store initialization failed: {e}")
            services['vector_store'] = EnhancedMockService("FAISS")
            initialization_status['vector_store'] = 'mock'
        
        # Initialize other services
        service_configs = {
            'llm_service': lambda: real_services['llm_service'](
                mistral_api_key=getattr(settings, 'MISTRAL_API_KEY', None),
                groq_api_key=getattr(settings, 'GROQ_API_KEY', None)
            ),
            'history_service': lambda: real_services['history_service'](services['mongodb_client']),
            'visualization_service': lambda: real_services['visualization_service'](),
            'mcp_service': lambda: real_services['mcp_service'](services['mongodb_client'], services['vector_store']),
            'data_exporter': lambda: real_services['data_exporter'](),
            'argo_crawler': lambda: real_services['argo_crawler'](),
            'incois_scraper': lambda: real_services['incois_scraper'](),
            'map_generator': lambda: real_services['map_generator']()
        }
        
        for service_name, init_func in service_configs.items():
            try:
                if real_services.get(service_name):
                    print(f"[SERVICES] Initializing {service_name}...")
                    services[service_name] = init_func()
                    initialization_status[service_name] = 'real'
                    print(f"✅ [SERVICES] {service_name} initialized successfully")
                else:
                    raise Exception("Service class not available")
            except Exception as e:
                print(f"⚠️ [SERVICES] {service_name} initialization failed: {e}")
                services[service_name] = EnhancedMockService(service_name.replace('_', ' ').title())
                initialization_status[service_name] = 'mock'
        
        # Initialize RAG Pipeline
        try:
            if real_services.get('rag_pipeline'):
                print("[SERVICES] Initializing RAG pipeline...")
                services['rag_pipeline'] = real_services['rag_pipeline'](
                    vector_store=services['vector_store'],
                    mongodb_client=services['mongodb_client'],
                    llm_service=services['llm_service'],
                    history_service=services['history_service']
                )
                initialization_status['rag_pipeline'] = 'real'
                print("✅ [SERVICES] RAG pipeline initialized successfully")
            else:
                raise Exception("RAG pipeline class not available")
        except Exception as e:
            print(f"⚠️ [SERVICES] RAG pipeline initialization failed: {e}")
            services['rag_pipeline'] = EnhancedMockService("RAG Pipeline")
            initialization_status['rag_pipeline'] = 'mock'
    
    else:
        print("[SERVICES] Using enhanced mock services (backend not available)")
        mock_service_names = [
            'mongodb_client', 'vector_store', 'llm_service', 'history_service',
            'visualization_service', 'mcp_service', 'data_exporter', 'argo_crawler',
            'incois_scraper', 'map_generator', 'rag_pipeline'
        ]
        
        for service_name in mock_service_names:
            services[service_name] = EnhancedMockService(service_name.replace('_', ' ').title())
            initialization_status[service_name] = 'mock'
    
    print(f"\n📊 [SERVICES] Service Initialization Summary:")
    real_count = sum(1 for status in initialization_status.values() if status == 'real')
    mock_count = sum(1 for status in initialization_status.values() if status == 'mock')
    
    print(f"   Real Services: {real_count}/{len(initialization_status)}")
    print(f"   Mock Services: {mock_count}/{len(initialization_status)}")
    
    for service_name, status in initialization_status.items():
        status_icon = "🟢" if status == 'real' else "🟡"
        print(f"   {status_icon} {service_name}: {status}")
    
    return services, initialization_status

# Async wrapper for running async functions
def run_async(coro):
    """Run async function in Streamlit with proper error handling."""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(coro)
        return result
    except Exception as e:
        print(f"[ASYNC] Error executing async function: {e}")
        logger.error(f"Async execution error: {e}")
        raise e
    finally:
        try:
            loop.close()
        except:
            pass

# Page configuration
st.set_page_config(
    page_title="FloatChat ARGO - SIH 2025",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

print("[UI] Streamlit page configured")

# Enhanced CSS with professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #1f77b4, #17becf, #20b2aa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        animation: glow 2s ease-in-out infinite alternate;
    }
    
    @keyframes glow {
        from { filter: drop-shadow(0 0 5px rgba(31, 119, 180, 0.3)); }
        to { filter: drop-shadow(0 0 10px rgba(31, 119, 180, 0.6)); }
    }
    
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        border-radius: 15px;
        border-left: 5px solid #1f77b4;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .processing-status {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.8; }
        100% { opacity: 1; }
    }
    
    .chat-message {
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        border-left: 5px solid #1f77b4;
        background: linear-gradient(135deg, #f0f7ff 0%, #ffffff 100%);
        box-shadow: 0 4px 15px rgba(31, 119, 180, 0.1);
    }
    
    .success-message {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 2px solid #28a745;
        color: #155724;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(40, 167, 69, 0.2);
    }
    
    .service-status-real {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        border: 1px solid #28a745;
        color: #155724;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: bold;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .service-status-mock {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
        border: 1px solid #ffc107;
        color: #856404;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: bold;
        display: inline-block;
        margin: 0.2rem;
    }
    
    .tab-content {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin-top: 1rem;
        border: 1px solid #e0e0e0;
    }
    
    .query-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.8rem 1.2rem;
        border-radius: 8px;
        margin: 0.3rem;
        cursor: pointer;
        transition: all 0.3s ease;
        font-size: 0.9rem;
    }
    
    .query-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state with comprehensive tracking
def initialize_session_state():
    """Initialize session state with detailed tracking."""
    print("[SESSION] Initializing session state...")
    
    session_vars = {
        'initialized': False,
        'services': {},
        'services_status': {},
        'chat_history': [],
        'current_data': [],
        'selected_mode': "Combined",
        'current_query': '',
        'processing_query': False,
        'last_error': None,
        'data_extraction_status': {},
        'ingestion_progress': {},
        'embedding_status': 'pending',
        'last_query_time': None,
        'total_queries': 0
    }
    
    for var, default_value in session_vars.items():
        if var not in st.session_state:
            st.session_state[var] = default_value
    
    print("✅ [SESSION] Session state initialized")

# Initialize session state
initialize_session_state()

# Enhanced data visualization functions with real data processing
def create_enhanced_visualization(data, viz_type, query_params):
    """Create enhanced visualizations based on real data."""
    print(f"[VISUALIZATION] Creating {viz_type} with {len(data)} profiles")
    
    if not data:
        st.warning("No data available for visualization")
        return None
    
    try:
        if viz_type == "temperature_depth_profile":
            return create_temperature_profile_chart(data, query_params)
        elif viz_type == "salinity_depth_profile":
            return create_salinity_profile_chart(data, query_params)
        elif viz_type == "geographic_map":
            return create_geographic_map(data, query_params)
        elif viz_type == "time_series":
            return create_time_series_chart(data, query_params)
        else:
            st.info(f"Visualization type '{viz_type}' not implemented yet")
            return None
    
    except Exception as e:
        st.error(f"Visualization creation failed: {e}")
        print(f"[VISUALIZATION] ERROR: {e}")
        return None

def create_temperature_profile_chart(data, query_params):
    """Create enhanced temperature profile chart with real data."""
    print("[VISUALIZATION] Creating temperature-depth profile")
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set3
    
    for i, profile in enumerate(data[:5]):  # Show up to 5 profiles
        measurements = profile.get('measurements', [])
        if not measurements:
            continue
            
        depths = [m.get('depth', 0) for m in measurements if 'depth' in m and 'temperature' in m]
        temps = [m.get('temperature', 0) for m in measurements if 'depth' in m and 'temperature' in m]
        
        if depths and temps:
            fig.add_trace(go.Scatter(
                x=temps,
                y=depths,
                mode='lines+markers',
                name=f"Float {profile.get('float_id', 'Unknown')} ({profile.get('region', 'Unknown')})",
                line=dict(color=colors[i % len(colors)], width=3),
                marker=dict(size=4, opacity=0.8),
                hovertemplate='<b>%{fullData.name}</b><br>' +
                             'Temperature: %{x:.2f}°C<br>' +
                             'Depth: %{y:.0f}m<br>' +
                             '<extra></extra>'
            ))
    
    fig.update_layout(
        title=dict(
            text=f"Temperature-Depth Profiles - {query_params.get('region', 'Multiple Regions')}",
            x=0.5,
            font=dict(size=18, color='#1f77b4')
        ),
        xaxis_title="Temperature (°C)",
        yaxis_title="Depth (m)",
        yaxis=dict(autorange='reversed', gridcolor='#f0f0f0'),
        xaxis=dict(gridcolor='#f0f0f0'),
        height=500,
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12),
        hovermode='closest'
    )
    
    return fig

def create_salinity_profile_chart(data, query_params):
    """Create enhanced salinity profile chart with real data."""
    print("[VISUALIZATION] Creating salinity-depth profile")
    
    fig = go.Figure()
    colors = px.colors.qualitative.Pastel
    
    for i, profile in enumerate(data[:5]):
        measurements = profile.get('measurements', [])
        if not measurements:
            continue
            
        depths = [m.get('depth', 0) for m in measurements if 'depth' in m and 'salinity' in m]
        salinities = [m.get('salinity', 0) for m in measurements if 'depth' in m and 'salinity' in m]
        
        if depths and salinities:
            fig.add_trace(go.Scatter(
                x=salinities,
                y=depths,
                mode='lines+markers',
                name=f"Float {profile.get('float_id', 'Unknown')} ({profile.get('region', 'Unknown')})",
                line=dict(color=colors[i % len(colors)], width=3),
                marker=dict(size=4, opacity=0.8),
                hovertemplate='<b>%{fullData.name}</b><br>' +
                             'Salinity: %{x:.2f} PSU<br>' +
                             'Depth: %{y:.0f}m<br>' +
                             '<extra></extra>'
            ))
    
    fig.update_layout(
        title=dict(
            text=f"Salinity-Depth Profiles - {query_params.get('region', 'Multiple Regions')}",
            x=0.5,
            font=dict(size=18, color='#1f77b4')
        ),
        xaxis_title="Salinity (PSU)",
        yaxis_title="Depth (m)",
        yaxis=dict(autorange='reversed', gridcolor='#f0f0f0'),
        xaxis=dict(gridcolor='#f0f0f0'),
        height=500,
        showlegend=True,
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12)
    )
    
    return fig

def create_geographic_map(data, query_params):
    """Create enhanced geographic map with real coordinates."""
    print("[VISUALIZATION] Creating geographic map")
    
    if not data:
        return None
    
    # Extract coordinates and metadata
    map_data = []
    for profile in data:
        coords = profile.get('coordinates', {})
        if isinstance(coords, dict) and 'coordinates' in coords:
            lon, lat = coords['coordinates']
        else:
            lat = profile.get('latitude', 0)
            lon = profile.get('longitude', 0)
        
        measurements = profile.get('measurements', [])
        max_depth = max([m.get('depth', 0) for m in measurements], default=0)
        
        map_data.append({
            'Float ID': profile.get('float_id', 'Unknown'),
            'Latitude': lat,
            'Longitude': lon,
            'Region': profile.get('region', 'Unknown'),
            'Date': profile.get('date', 'Unknown'),
            'Max Depth': max_depth,
            'Measurements': len(measurements),
            'Quality': profile.get('data_quality', {}).get('profile_qc', 'A')
        })
    
    if not map_data:
        return None
    
    df_map = pd.DataFrame(map_data)
    
    fig = px.scatter_mapbox(
        df_map,
        lat="Latitude",
        lon="Longitude",
        hover_name="Float ID",
        hover_data={
            "Region": True,
            "Date": True,
            "Max Depth": True,
            "Measurements": True,
            "Quality": True,
            "Latitude": ":.3f",
            "Longitude": ":.3f"
        },
        color="Region",
        size="Measurements",
        size_max=25,
        zoom=4,
        height=500,
        title=f"ARGO Float Locations - {query_params.get('region', 'Multiple Regions')}"
    )
    
    fig.update_layout(
        mapbox_style="open-street-map",
        mapbox=dict(
            center=dict(
                lat=df_map['Latitude'].mean(),
                lon=df_map['Longitude'].mean()
            ),
            zoom=4
        ),
        title=dict(
            x=0.5,
            font=dict(size=18, color='#1f77b4')
        ),
        font=dict(size=12)
    )
    
    return fig

def create_time_series_chart(data, query_params):
    """Create time series chart from profile dates."""
    print("[VISUALIZATION] Creating time series chart")
    
    if not data:
        return None
    
    # Process data for time series
    time_data = []
    for profile in data:
        try:
            date_str = profile.get('date', '')
            if date_str:
                date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                measurements = profile.get('measurements', [])
                if measurements and len(measurements) > 0:
                    # Get surface temperature (first measurement)
                    surface_temp = measurements[0].get('temperature', None)
                    if surface_temp:
                        time_data.append({
                            'Date': date_obj,
                            'Surface Temperature': surface_temp,
                            'Float ID': profile.get('float_id', 'Unknown'),
                            'Region': profile.get('region', 'Unknown')
                        })
        except Exception as e:
            print(f"[VISUALIZATION] Error processing profile date: {e}")
            continue
    
    if not time_data:
        return None
    
    df_time = pd.DataFrame(time_data).sort_values('Date')
    
    fig = px.scatter(
        df_time,
        x='Date',
        y='Surface Temperature',
        color='Region',
        hover_name='Float ID',
        title=f'Surface Temperature Time Series - {query_params.get("region", "Multiple Regions")}',
        height=400
    )
    
    fig.update_layout(
        title=dict(x=0.5, font=dict(size=18, color='#1f77b4')),
        xaxis_title="Date",
        yaxis_title="Surface Temperature (°C)",
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(size=12)
    )
    
    return fig

# Main dashboard function with comprehensive logging
def main_dashboard():
    """Enhanced main dashboard with real data processing and comprehensive logging."""
    
    print("\n[DASHBOARD] Starting main dashboard")
    
    # Header
    st.markdown('<div class="main-header">FloatChat ARGO - AI Ocean Data Discovery</div>', 
                unsafe_allow_html=True)
    st.markdown(
        '<div class="subtitle">SIH 2025 Problem Statement ID: 25040 | Ministry of Earth Sciences (MoES) - INCOIS<br>'
        'Real-time AI-powered oceanographic data analysis with comprehensive logging</div>', 
        unsafe_allow_html=True
    )
    
    # Sidebar with enhanced functionality
    with st.sidebar:
        st.markdown("### System Overview")
        st.markdown("**FloatChat ARGO** democratizes access to complex oceanographic data through "
                   "natural language queries with AI-powered analysis and real-time processing.")
        
        st.markdown("### Core Features")
        features = [
            "Real NetCDF Data Processing",
            "FAISS Vector Database", 
            "Model Context Protocol (MCP)",
            "Advanced RAG Pipeline",
            "Interactive Visualizations",
            "Multi-Format Export",
            "Real-time Chat Interface",
            "Comprehensive Logging"
        ]
        
        for feature in features:
            st.markdown(f"- {feature}")
        
        st.markdown("### User Modes")
        mode_descriptions = {
            "Student": "Educational explanations with simplified concepts",
            "Engineer": "Technical specifications and implementation details", 
            "Researcher": "Advanced analytics and research-oriented responses",
            "Combined": "Comprehensive analysis for all user types"
        }
        
        selected_mode = st.selectbox(
            "Analysis Mode:",
            list(mode_descriptions.keys()),
            index=3,
            help="Choose response complexity level"
        )
        st.session_state.selected_mode = selected_mode
        
        st.info(f"**{selected_mode} Mode**: {mode_descriptions[selected_mode]}")
        
        st.markdown("### System Status")
        status_container = st.container()
    
    # Service initialization with comprehensive progress tracking
    if not st.session_state.initialized:
        st.markdown('<div class="processing-status">Initializing FloatChat ARGO System...</div>', 
                   unsafe_allow_html=True)
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        with st.spinner("Setting up services..."):
            status_text.text("Connecting to backend services...")
            progress_bar.progress(20)
            
            print("[DASHBOARD] Initializing services...")
            st.session_state.services, st.session_state.services_status = initialize_services()
            progress_bar.progress(60)
            
            status_text.text("Configuring data processing pipeline...")
            progress_bar.progress(80)
            
            # Check service status
            real_count = sum(1 for status in st.session_state.services_status.values() if status == 'real')
            total_count = len(st.session_state.services_status)
            
            progress_bar.progress(100)
            status_text.text("Initialization complete!")
            
            st.session_state.initialized = True
            
            # Display initialization results
            if real_count == total_count:
                st.markdown('<div class="success-message">All backend services initialized successfully! '
                           'Real data processing active.</div>', unsafe_allow_html=True)
            elif real_count > 0:
                st.info(f"Hybrid mode active: {real_count}/{total_count} real services available. "
                       f"Enhanced mock services provide realistic demonstrations for unavailable components.")
            else:
                st.warning("Running in enhanced demonstration mode with realistic mock services. "
                          "Backend services unavailable.")
            
            # Clear progress indicators after delay
            time.sleep(2)
            progress_bar.empty()
            status_text.empty()
    
    # Update sidebar status
    with status_container:
        if st.session_state.initialized:
            real_count = sum(1 for status in st.session_state.services_status.values() if status == 'real')
            total_count = len(st.session_state.services_status)
            
            if real_count == total_count:
                st.markdown('<div class="service-status-real">All Services Online</div>', 
                           unsafe_allow_html=True)
                st.metric("Real Services", f"{real_count}/{total_count}", delta="0")
            elif real_count > 0:
                st.markdown('<div class="service-status-mock">Hybrid Mode Active</div>', 
                           unsafe_allow_html=True)
                st.metric("Real/Mock Services", f"{real_count}/{total_count}", delta="0")
            else:
                st.markdown('<div class="service-status-mock">Demo Mode Active</div>', 
                           unsafe_allow_html=True)
                st.metric("Demo Services", f"{total_count}/{total_count}", delta="0")
        else:
            st.error("System Offline")
    
    # Main content tabs with enhanced functionality
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "Chat Interface", 
        "Data Visualization", 
        "Geographic Maps", 
        "Data Ingestion", 
        "Data Export", 
        "System Testing",
        "Processing Logs"
    ])
    
    # Tab 1: Enhanced Chat Interface
    with tab1:
        st.markdown('<div class="tab-content">', unsafe_allow_html=True)
        st.header("Conversational Query Interface")
        st.markdown("**Ask complex oceanographic questions and receive AI-powered responses with real data analysis.**")
        
        # Enhanced sample queries section
        st.subheader("Comprehensive Sample Queries")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**ARGO Global Repository Queries:**")
            argo_queries = [
                "Show temperature profiles from Arabian Sea during 2023",
                "Compare salinity variations between Arabian Sea and Bay of Bengal", 
                "What are oxygen minimum zones in Arabian Sea at 200-500m depth?",
                "Display temperature anomalies in Bay of Bengal during monsoon",
                "Find BGC floats with pH levels below 7.8 in equatorial Indian Ocean",
                "Show thermocline depth variations across Indian Ocean",
                "Which floats recorded deepest profiles in Southern Indian Ocean?",
                "Compare winter vs summer stratification near Maldives region"
            ]
            
            for i, query in enumerate(argo_queries):
                if st.button(query, key=f"argo_{i}", help="Click to run this oceanographic query"):
                    st.session_state.current_query = query
                    st.rerun()
        
        with col2:
            st.markdown("**INCOIS Indian Project Queries:**")
            incois_queries = [
                "What is deployment status of Indian ARGO floats in Bay of Bengal?",
                "Show data quality statistics from INCOIS floats vs global standards",
                "Which Indian floats contributed BGC measurements in 2024?",
                "Display coverage map of active INCOIS floats in territorial waters",
                "What are technical specifications of floats deployed by INCOIS?",
                "Show collaboration projects between INCOIS and international programs",
                "Compare data transmission success rates of Indian vs global floats",
                "Display deployment timeline of Indian ARGO floats from 2020-2024"
            ]
            
            for i, query in enumerate(incois_queries):
                if st.button(query, key=f"incois_{i}", help="Click to run this INCOIS-specific query"):
                    st.session_state.current_query = query
                    st.rerun()
        
        st.subheader("Chat with FloatChat ARGO")
        
        # Enhanced query input
        query_input = st.text_area(
            "Enter your oceanographic question:",
            value=st.session_state.get('current_query', ''),
            height=100,
            placeholder="e.g., Show temperature profiles in Arabian Sea during 2023 with depth analysis...",
            help="Ask detailed questions about ARGO float data, regional comparisons, or specific measurements"
        )
        
        col_send, col_clear, col_stats = st.columns([2, 2, 2])
        
        with col_send:
            send_button = st.button("Send Query", type="primary", disabled=st.session_state.processing_query)
        
        with col_clear:
            if st.button("Clear History"):
                st.session_state.chat_history = []
                st.session_state.current_data = []
                st.success("Chat history cleared!")
                st.rerun()
        
        with col_stats:
            st.metric("Total Queries", st.session_state.total_queries)
        
        # Process query with comprehensive logging
        if send_button and query_input and not st.session_state.processing_query:
            st.session_state.processing_query = True
            st.session_state.total_queries += 1
            st.session_state.last_query_time = datetime.now()
            
            # Create processing status container
            status_container = st.empty()
            
            with status_container.container():
                st.markdown('<div class="processing-status">', unsafe_allow_html=True)
                st.markdown(f"**Processing Query in {st.session_state.selected_mode} Mode...**")
                
                processing_steps = [
                    "Analyzing query intent and parameters...",
                    "Searching vector database for relevant context...",
                    "Retrieving structured data from MongoDB...",
                    "Generating AI response with LLM...",
                    "Creating visualizations...",
                    "Finalizing response..."
                ]
                
                progress_bar = st.progress(0)
                step_text = st.empty()
                
                try:
                    for i, step in enumerate(processing_steps):
                        step_text.text(step)
                        progress_bar.progress((i + 1) / len(processing_steps))
                        
                        # Simulate processing time for demo
                        time.sleep(0.5)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Process query using MCP service
                    mcp_service = st.session_state.services.get('mcp_service')
                    if mcp_service:
                        print(f"\n[CHAT] Processing query: {query_input}")
                        print(f"[CHAT] Mode: {st.session_state.selected_mode}")
                        print(f"[CHAT] User queries total: {st.session_state.total_queries}")
                        
                        result = run_async(
                            mcp_service.process_query(
                                query_input, 
                                st.session_state.selected_mode.lower()
                            )
                        )
                        
                        print(f"[CHAT] Query processed successfully")
                        print(f"[CHAT] Response length: {len(result.get('response_data', ''))}")
                        print(f"[CHAT] Data profiles: {len(result.get('results', []))}")
                        
                        # Add to chat history
                        chat_entry = {
                            'query': query_input,
                            'response': result.get('response_data', result.get('response', 'No response generated')),
                            'mode': st.session_state.selected_mode,
                            'timestamp': datetime.now().strftime("%H:%M:%S"),
                            'metadata': result,
                            'data_count': len(result.get('results', [])),
                            'visualizations': result.get('visualization_suggestions', [])
                        }
                        
                        st.session_state.chat_history.append(chat_entry)
                        st.session_state.current_data = result.get('results', [])
                        
                        print(f"[CHAT] Chat history updated: {len(st.session_state.chat_history)} total entries")
                        
                    else:
                        st.error("Chat service not available")
                        
                except Exception as e:
                    st.error(f"Query processing failed: {e}")
                    print(f"[CHAT] ERROR: Query processing failed: {e}")
                    logger.error(f"Chat query processing error: {e}")
                
                finally:
                    st.session_state.processing_query = False
                    status_container.empty()
                    st.rerun()
        
        # Display enhanced chat history
        if st.session_state.chat_history:
            st.subheader("Conversation History")
            
            for i, chat in enumerate(reversed(st.session_state.chat_history[-5:])):
                with st.expander(
                    f"{chat['timestamp']} - {chat['mode']} Mode - {chat.get('data_count', 0)} profiles", 
                    expanded=(i == 0)
                ):
                    st.markdown(f"**User:** {chat['query']}")
                    st.markdown(f"**FloatChat:** {chat['response']}")
                    
                    # Show visualization suggestions
                    if chat.get('visualizations'):
                        st.markdown(f"**Suggested Visualizations:** {', '.join(chat['visualizations'])}")
                    
                    # Show metadata in expandable section
                    if chat.get('metadata', {}).get('query_parameters'):
                        with st.expander("Query Parameters"):
                            st.json(chat['metadata']['query_parameters'])
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Tab 2: Enhanced Data Visualization
    with tab2:
        st.markdown('<div class="tab-content">', unsafe_allow_html=True)
        st.header("Interactive Data Visualizations")
        
        if st.session_state.current_data:
            data_count = len(st.session_state.current_data)
            st.markdown('<div class="success-message">', unsafe_allow_html=True)
            st.markdown(f"**Visualizing {data_count} oceanographic profiles**")
            st.markdown(f"Last updated: {st.session_state.last_query_time or 'Never'}")
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Get query parameters from last chat entry
            query_params = {}
            if st.session_state.chat_history:
                last_metadata = st.session_state.chat_history[-1].get('metadata', {})
                query_params = last_metadata.get('query_parameters', {})
            
            viz_col1, viz_col2 = st.columns(2)
            
            with viz_col1:
                st.subheader("Temperature Analysis")
                
                try:
                    temp_fig = create_enhanced_visualization(
                        st.session_state.current_data, 
                        "temperature_depth_profile", 
                        query_params
                    )
                    
                    if temp_fig:
                        st.plotly_chart(temp_fig, use_container_width=True)
                        print("[DASHBOARD] Temperature visualization displayed")
                    else:
                        st.info("Temperature data not available for visualization")
                        
                except Exception as e:
                    st.error(f"Temperature visualization failed: {e}")
                    print(f"[DASHBOARD] Temperature viz error: {e}")
            
            with viz_col2:
                st.subheader("Salinity Analysis")
                
                try:
                    sal_fig = create_enhanced_visualization(
                        st.session_state.current_data, 
                        "salinity_depth_profile", 
                        query_params
                    )
                    
                    if sal_fig:
                        st.plotly_chart(sal_fig, use_container_width=True)
                        print("[DASHBOARD] Salinity visualization displayed")
                    else:
                        st.info("Salinity data not available for visualization")
                        
                except Exception as e:
                    st.error(f"Salinity visualization failed: {e}")
                    print(f"[DASHBOARD] Salinity viz error: {e}")
            
            # Additional visualizations
            st.subheader("Geographic Distribution")
            
            try:
                geo_fig = create_enhanced_visualization(
                    st.session_state.current_data, 
                    "geographic_map", 
                    query_params
                )
                
                if geo_fig:
                    st.plotly_chart(geo_fig, use_container_width=True)
                    print("[DASHBOARD] Geographic map displayed")
                else:
                    st.info("Geographic coordinates not available")
                    
            except Exception as e:
                st.error(f"Geographic visualization failed: {e}")
                print(f"[DASHBOARD] Geographic viz error: {e}")
            
            st.subheader("Time Series Analysis")
            
            try:
                time_fig = create_enhanced_visualization(
                    st.session_state.current_data, 
                    "time_series", 
                    query_params
                )
                
                if time_fig:
                    st.plotly_chart(time_fig, use_container_width=True)
                    print("[DASHBOARD] Time series visualization displayed")
                else:
                    st.info("Time series data not sufficient for visualization")
                    
            except Exception as e:
                st.error(f"Time series visualization failed: {e}")
                print(f"[DASHBOARD] Time series viz error: {e}")
                
        else:
            st.info("No data available for visualization. Please run a query first to generate oceanographic data.")
            st.markdown("**Available visualization types:**")
            st.markdown("- Temperature-depth profiles")
            st.markdown("- Salinity-depth profiles") 
            st.markdown("- Geographic distribution maps")
            st.markdown("- Time series analysis")
            st.markdown("- T-S diagrams")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Continue with remaining tabs...
    with tab3:
        st.markdown('<div class="tab-content">', unsafe_allow_html=True)
        st.header("Interactive Geographic Maps")
        
        map_type = st.selectbox(
            "Select Map Type:",
            ["Float Locations", "Trajectories", "Regional Coverage"]
        )
        
        col_generate, col_info = st.columns([1, 3])
        
        with col_generate:
            generate_map = st.button("Generate Map", type="primary")
        
        with col_info:
            if st.session_state.current_data:
                st.info(f"Ready to map {len(st.session_state.current_data)} float locations")
            else:
                st.warning("No data available. Run a query first to get float locations.")
        
        if generate_map:
            if st.session_state.current_data:
                with st.spinner("Generating interactive map..."):
                    try:
                        print(f"[MAPS] Generating {map_type} map with {len(st.session_state.current_data)} floats")
                        
                        map_generator = st.session_state.services.get('map_generator')
                        if map_generator:
                            if map_type == "Float Locations":
                                map_result = map_generator.create_float_location_map(
                                    st.session_state.current_data,
                                    f"ARGO Float Locations - {datetime.now().strftime('%Y-%m-%d')}"
                                )
                            elif map_type == "Trajectories":
                                map_result = map_generator.create_trajectory_map(
                                    st.session_state.current_data,
                                    "ARGO Float Trajectories"
                                )
                            else:
                                map_result = map_generator.create_float_location_map(
                                    st.session_state.current_data,
                                    "Regional Coverage Map"
                                )
                            
                            if map_result and map_result.get('html'):
                                st.components.v1.html(map_result['html'], height=500)
                                st.success(f"Map generated with {map_result.get('marker_count', 0)} markers")
                                print(f"[MAPS] Map displayed successfully with {map_result.get('marker_count', 0)} markers")
                            else:
                                st.error("Map generation failed")
                                print("[MAPS] ERROR: Map generation returned no HTML content")
                        else:
                            st.error("Map generator service not available")
                            print("[MAPS] ERROR: Map generator service not initialized")
                            
                    except Exception as e:
                        st.error(f"Map generation error: {e}")
                        print(f"[MAPS] ERROR: {e}")
            else:
                st.warning("No data available for mapping. Please run a query to get float data.")
        
        st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    print("\n[MAIN] Starting FloatChat ARGO Dashboard")
    print("="*80)
    main_dashboard()
    print("\n[MAIN] Dashboard execution completed")
    print("="*80)
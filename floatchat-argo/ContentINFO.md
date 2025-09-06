Root Directory Files
README.md - Project documentation with setup instructions, architecture overview, and usage examples
docker-compose.yml - Multi-container Docker configuration for MongoDB, Redis, MinIO, backend, and frontend services
.env.example - Template for environment variables (API keys, database URLs, configuration)
.gitignore - Git ignore patterns for Python cache, data files, logs, and sensitive files
requirements.txt - Top-level Python dependencies for development setup
Backend Directory Structure
/backend/app/ - Main Application Package
main.py - FastAPI application entry point with middleware, routes, lifespan management
config.py - Pydantic-based configuration management with environment variable validation
init.py - Package initialization
/backend/app/models/ - Pydantic Data Models
query.py - Request/response models for chat queries (QueryRequest, QueryResponse)
profile.py - Data models for ARGO profile data, measurements, and visualization responses
/backend/app/services/ - Business Logic Layer
query_processor.py - Natural language query processing, parameter extraction, intent classification
rag_chain.py - RAG pipeline implementation with LLM integration (Mistral/Groq)
visualization.py - Chart generation service for temperature profiles, maps, time series
/backend/app/database/ - Database Connection Layer
mongodb.py - MongoDB connection, CRUD operations, aggregation queries for ARGO data
redis_client.py - Redis client for caching, rate limiting, session management
/backend/app/ingest/ - Data Ingestion Pipeline
crawlers.py - FTP crawler for Global ARGO data, HTTP scraper for INCOIS portal
parsers.py - NetCDF file parser, PDF text extraction, HTML table parsing
pipeline.py - Orchestration of data ingestion workflow from raw files to processed data
/backend/app/embeddings/ - Text Processing & Embeddings
encoder.py - SentenceTransformer wrapper for all-MiniLM-L6-v2 embeddings
chunker.py - Text chunking with overlap, profile summary generation for RAG
/backend/app/vector_store/ - Vector Database Layer
faiss_service.py - FAISS vector store implementation for local development
mongo_vector.py - MongoDB Atlas Vector Search integration for production
/backend/app/utils/ - Utility Functions
validation.py - Input sanitization, query validation, security checks
helpers.py - Logging setup, error response formatting, common utilities
/backend/scripts/ - Deployment & Setup Scripts
setup_indexes.py - Database index creation, vector search index setup
ingest_sample_data.py - Sample data ingestion for testing and development
migrate_db.py - Database migration scripts for schema updates
Frontend Directory Structure
/frontend/ - Streamlit Web Application
streamlit_app.py - Main Streamlit application with chat interface and visualizations
requirements.txt - Frontend-specific dependencies (Streamlit, Plotly, Folium)
/frontend/components/ - Reusable UI Components
chat.py - Chat interface component with message history and input handling
visualizations.py - Chart components for temperature profiles, geographic maps
sidebar.py - Navigation sidebar with query templates and filters
/frontend/utils/ - Frontend Utilities
api_client.py - HTTP client for backend API communication
plotting.py - Plotly chart configuration and Folium map helpers
/frontend/assets/ - Static Assets
style.css - Custom CSS for chat interface styling and responsive design
logo.png - Application logo and branding assets
Data Directory Structure
/data/raw/ - Raw Data Storage
argo_ftp/ - Downloaded NetCDF files from Global ARGO FTP server
incois/ - Scraped data from INCOIS portal (PDFs, CSV, HTML)
/data/processed/ - Processed Data
profiles/ - Parsed and structured ARGO profile data in JSON format
metadata/ - Extracted metadata, float information, deployment records
/data/embeddings/ - Vector Storage
faiss_index/ - FAISS vector index files for local vector search
metadata.sqlite - SQLite database mapping vector IDs to metadata
/data/sample/ - Testing Data
sample_profiles.nc - Sample NetCDF files for development and testing
test_index.txt - Sample index file for parser testing
Testing Directory
/tests/ - Test Suite
test_parsers.py - Unit tests for NetCDF parsing, text extraction
test_embeddings.py - Tests for text chunking and embedding generation
test_rag.py - RAG pipeline testing with mock data
test_api.py - FastAPI endpoint testing with pytest
Development & Documentation
/notebooks/ - Jupyter Notebooks
data_exploration.ipynb - ARGO data analysis, visualization examples
rag_testing.ipynb - RAG pipeline experimentation and optimization
visualization_examples.ipynb - Chart generation and map plotting examples
/docs/ - Documentation
api_reference.md - API endpoint documentation and examples
data_sources.md - ARGO data format specifications and access methods
deployment_guide.md - Production deployment instructions
architecture.md - System architecture and design decisions
/scripts/ - Utility Scripts
download_sample_data.py - Script to fetch sample ARGO data for development
setup_environment.py - Environment setup automation for new developers
deploy_to_render.py - Deployment automation for cloud platforms
Tech Stack Summary by Directory
Backend Core: FastAPI, Pydantic, Uvicorn, Motor (async MongoDB), Redis
AI/ML: SentenceTransformers, FAISS, OpenAI/Mistral/Groq APIs, NumPy, Pandas
Data Processing: netCDF4, xarray, BeautifulSoup, pdfminer.six
Frontend: Streamlit, Plotly, Folium, Requests
Database: MongoDB Atlas, Redis, SQLite (FAISS metadata)
DevOps: Docker, Docker Compose, pytest, Jupyter
This structure follows modern Python application patterns with clear separation of concerns, dependency injection, async/await patterns, and comprehensive testing coverage. Each component is designed to be modular and replaceable, supporting both local development and production deployment.





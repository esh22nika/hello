## 📁 Complete Folder Structure (Updated for SIH 2025)

```
floatchat-argo/
├── README.md                          # This implementation guide
├── requirements.txt                   # All dependencies with versions
├── .env.example                       # Environment variables template
├── docker-compose.yml                 # Full stack deployment
├── setup.py                          # Package installation
│
├── backend/                           # FastAPI Backend System
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI entry point with all endpoints
│   │   ├── config.py                  # Configuration management
│   │   │
│   │   ├── models/                    # Pydantic Data Models
│   │   │   ├── __init__.py
│   │   │   ├── query_models.py        # Chat request/response schemas
│   │   │   ├── argo_models.py         # ARGO profile data structures
│   │   │   ├── mcp_models.py          # Model Context Protocol schemas
│   │   │   └── export_models.py       # Data export format schemas
│   │   │
│   │   ├── services/                  # Core Business Logic
│   │   │   ├── __init__.py
│   │   │   ├── mcp_service.py         # ⭐ NEW: Model Context Protocol handler
│   │   │   ├── rag_pipeline.py        # Main RAG orchestration service
│   │   │   ├── llm_service.py         # Mistral/Groq LLM integration
│   │   │   ├── embedding_service.py   # HuggingFace embedding generation
│   │   │   ├── visualization_service.py # Chart/map generation (6-9cm fixed)
│   │   │   ├── history_service.py     # Conversation context management
│   │   │   └── export_service.py      # ⭐ NEW: ASCII/NetCDF export handler
│   │   │
│   │   ├── data_ingestion/            # Data Processing Pipeline
│   │   │   ├── __init__.py
│   │   │   ├── argo_ftp_crawler.py    # ⭐ NEW: ARGO FTP server crawler
│   │   │   ├── incois_scraper.py      # ⭐ NEW: INCOIS web portal scraper
│   │   │   ├── netcdf_processor.py    # NetCDF parsing and validation
│   │   │   ├── data_cleaner.py        # Quality control and formatting
│   │   │   └── batch_processor.py     # Large-scale data processing
│   │   │
│   │   ├── embeddings/                # Vector Processing System
│   │   │   ├── __init__.py
│   │   │   ├── chunker.py             # Oceanographic context-aware chunking
│   │   │   ├── encoder.py             # HuggingFace vector generation
│   │   │   ├── faiss_manager.py       # FAISS index operations
│   │   │   └── retrieval_engine.py    # Advanced similarity search
│   │   │
│   │   ├── database/                  # Data Persistence Layer
│   │   │   ├── __init__.py
│   │   │   ├── mongodb_client.py      # MongoDB Atlas connection
│   │   │   ├── vector_store.py        # FAISS vector database operations
│   │   │   ├── cache_manager.py       # Redis caching for performance
│   │   │   └── backup_manager.py      # Data backup and recovery
│   │   │
│   │   ├── components/                # UI Component Services
│   │   │   ├── __init__.py
│   │   │   ├── leaflet_maps.py        # ⭐ NEW: Interactive geospatial maps
│   │   │   ├── plotly_charts.py       # Scientific visualization charts
│   │   │   └── data_tables.py         # Structured data display
│   │   │
│   │   └── utils/                     # Helper Utilities
│   │       ├── __init__.py
│   │       ├── oceanographic.py       # Domain-specific calculations
│   │       ├── validators.py          # Input/output validation
│   │       ├── formatters.py          # Response formatting
│   │       ├── data_export.py         # ⭐ NEW: Multiple format exporters
│   │       └── performance.py         # Async optimization utilities
│   │
│   ├── data/                          # Data Storage Structure
│   │   ├── raw/                       # Downloaded source data
│   │   │   ├── argo_ftp/              # ARGO Global Repository files
│   │   │   │   ├── profiles/          # Individual float profiles
│   │   │   │   ├── metadata/          # Float deployment information
│   │   │   │   └── bgc_data/          # Bio-Geo-Chemical measurements
│   │   │   └── incois_web/            # INCOIS portal data
│   │   │       ├── pdfs/              # Documentation and reports
│   │   │       ├── tables/            # Status and deployment tables
│   │   │       └── images/            # Maps and diagrams
│   │   │
│   │   ├── processed/                 # Cleaned and structured data
│   │   │   ├── profiles/              # Standardized ARGO profiles
│   │   │   ├── metadata/              # Enhanced metadata with geolocation
│   │   │   ├── chunks/                # RAG-ready text chunks
│   │   │   └── exports/               # User-requested data exports
│   │   │
│   │   └── indexes/                   # Vector database storage
│   │       ├── faiss_index/           # FAISS vector indexes
│   │       ├── metadata_db/           # Index metadata
│   │       └── backup/                # Index backups
│   │
│   └── scripts/                       # Management Scripts
│       ├── setup_database.py          # Initial database configuration
│       ├── crawl_argo_data.py         # Run ARGO FTP data collection
│       ├── scrape_incois.py           # Run INCOIS web data extraction
│       ├── build_vectors.py           # Create/update vector indexes
│       ├── test_pipeline.py           # End-to-end system testing
│       └── export_data.py             # Batch data export utility
│

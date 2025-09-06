# FloatChat ARGO - Detailed Project Wireframes & System Design

## 1. System Architecture Wireframe

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE LAYER                           │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │   Chat Interface│  │  Visualization  │  │   Data Export   │              │
│  │  - Query Input  │  │  - Charts       │  │  - CSV/NetCDF   │              │
│  │  - History      │  │  - Maps         │  │  - Reports      │              │
│  │  - Suggestions  │  │  - Time Series  │  │  - API Links    │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     │ HTTP/WebSocket
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API GATEWAY LAYER                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │   FastAPI       │  │   Middleware    │  │   Rate Limiting │              │
│  │  - Routes       │  │  - CORS         │  │  - Redis Cache  │              │
│  │  - Validation   │  │  - Auth         │  │  - Monitoring   │              │
│  │  - Error Handle │  │  - Logging      │  │  - Health Check │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     │ Internal Services
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            AI PROCESSING LAYER                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │ Query Processor │  │   RAG Pipeline  │  │ Vector Search   │              │
│  │ - Intent Class  │  │ - LLM (Mistral) │  │ - FAISS/MongoDB │              │
│  │ - Parameter Ext │  │ - Context Merge │  │ - Similarity    │              │
│  │ - Query Validate│  │ - Response Gen  │  │ - Metadata Filt │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
│                                │                                             │
│  ┌─────────────────┐           │           ┌─────────────────┐              │
│  │   Embeddings    │           │           │   Knowledge     │              │
│  │ - all-MiniLM-v6 │───────────┴───────────│   Base (RAG)    │              │
│  │ - Text Chunking │                       │ - Ocean Context │              │
│  │ - Normalization │                       │ - QC Procedures │              │
│  └─────────────────┘                       └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     │
                                     │ Data Access
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DATA STORAGE LAYER                                │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐              │
│  │   MongoDB Atlas │  │   MinIO S3      │  │   Redis Cache   │              │
│  │ - Profile Data  │  │ - NetCDF Files  │  │ - Sessions      │              │
│  │ - Metadata      │  │ - Raw Data      │  │ - Rate Limits   │              │
│  │ - Vector Search │  │ - PDFs/Reports  │  │ - Query Cache   │              │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────────┘
                                     ▲
                                     │ Data Ingestion
                                     │
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DATA INGESTION LAYER                               │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐                           ┌─────────────────┐          │
│  │  ARGO FTP       │                           │  INCOIS Portal  │          │
│  │  ftp.ifremer.fr │                           │  incois.gov.in  │          │
│  │                 │                           │                 │          │
│  │ ┌─────────────┐ │                           │ ┌─────────────┐ │          │
│  │ │FTP Crawler  │ │                           │ │Web Scraper  │ │          │
│  │ │- NetCDF     │ │                           │ │- HTML Tables│ │          │
│  │ │- Metadata   │ │                           │ │- PDF Reports│ │          │
│  │ │- Index Files│ │                           │ │- Status Data│ │          │
│  │ └─────────────┘ │                           │ └─────────────┘ │          │
│  └─────────────────┘                           └─────────────────┘          │
│                                │
│  ┌─────────────────────────────┼─────────────────────────────┐              │
│  │              DATA PROCESSING PIPELINE                     │              │
│  │                             │                             │              │
│  │  ┌─────────────┐           │           ┌─────────────┐    │              │
│  │  │   Parsers   │           │           │   Chunkers  │    │              │
│  │  │- NetCDF4    │───────────┼───────────│- Text Split │    │              │
│  │  │- PDF Extract│           │           │- Overlap    │    │              │
│  │  │- HTML Parse │           │           │- Metadata   │    │              │
│  │  └─────────────┘           │           └─────────────┘    │              │
│  └─────────────────────────────┼─────────────────────────────┘              │
└─────────────────────────────────┼─────────────────────────────────────────────┘
                                 │
                  ┌──────────────┴──────────────┐
                  │      EMBEDDING PROCESS       │
                  │  - SentenceTransformers     │
                  │  - Vector Generation        │
                  │  - Batch Processing         │
                  └─────────────────────────────┘
```

## 2. Detailed Frontend Wireframes

### 2.1 Main Chat Interface Layout

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│ FloatChat ARGO 🌊                                    [Settings] [Help] [Export] │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│ ┌─────────────────────────────┐              ┌─────────────────────────────────┐ │
│ │     💬 CHAT INTERFACE       │              │    📊 VISUALIZATIONS            │ │
│ │                             │              │                                 │ │
│ │ ┌─────────────────────────┐ │              │ ┌─────────────────────────────┐ │ │
│ │ │ 👤 User: Show temperature│ │              │ │  Temperature-Depth Profile  │ │ │
│ │ │ profiles near Mumbai in │ │              │ │                             │ │ │
│ │ │ Arabian Sea during 2023  │ │              │ │     30°C ┌─────────────────  │ │ │
│ │ │                         │ │              │ │          │                   │ │ │
│ │ │ 🤖 AI: I found 15       │ │              │ │     25°C │   ████████████    │ │ │
│ │ │ temperature profiles... │ │              │ │          │   ████████████    │ │ │
│ │ │ Surface temps: 26-30°C  │ │              │ │     20°C │   ██████          │ │ │
│ │ │ Clear thermocline at    │ │              │ │          │   ███             │ │ │
│ │ │ 50-100m depth.         │ │              │ │     15°C │   ██              │ │ │
│ │ │                         │ │              │ │          └─────────────────  │ │ │
│ │ │ Sources: Float 5906073, │ │              │ │            0m   500m  1000m  │ │ │
│ │ │ Float 5906074          │ │              │ │                Depth           │ │ │
│ │ │                         │ │              │ └─────────────────────────────┘ │ │
│ │ │ [📊 View Charts]        │ │              │                                 │ │
│ │ │ [📥 Download Data]      │ │              │ ┌─────────────────────────────┐ │ │
│ │ │ [🗺️ Show Map]           │ │              │ │      Geographic Map          │ │ │
│ │ └─────────────────────────┘ │              │ │                             │ │ │
│ │                             │              │ │     🔵 Float Locations      │ │ │
│ │ ┌─────────────────────────┐ │              │ │                             │ │ │
│ │ │ 💬 Type your question.. │ │              │ │    Arabian Sea              │ │ │
│ │ │ [Send] [Voice] [Upload] │ │              │ │         🔵  🔵              │ │ │
│ │ └─────────────────────────┘ │              │ │    🔵      🔵  🔵           │ │ │
│ └─────────────────────────────┘              │ │                  🔵         │ │ │
│                                              │ │         Mumbai ⭐            │ │ │
│ ┌─────────────────────────────┐              │ │                             │ │ │
│ │   📋 RECENT QUERIES         │              │ └─────────────────────────────┘ │ │
│ │                             │              └─────────────────────────────────┘ │
│ │ • Temperature trends        │                                                  │
│ │   Arabian Sea               │                                                  │
│ │ • Salinity profiles         │                                                  │
│ │   Bay of Bengal             │                                                  │
│ │ • Float locations           │                                                  │
│ │   Indian Ocean              │                                                  │
│ │ • BGC parameters            │                                                  │
│ │   oxygen minimum zones      │                                                  │
│ └─────────────────────────────┘                                                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Advanced Analytics Dashboard

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│ 📊 FloatChat ARGO - Advanced Analytics Dashboard                                │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│ ┌─────────────────────────────────────────────────────────────────────────────┐ │
│ │                        🎛️ QUERY CONTROLS                                    │ │
│ │                                                                             │ │
│ │ Region: [Arabian Sea ▼] | Time: [2023 ▼] | Parameters: [All ▼]           │ │
│ │                                                                             │ │
│ │ Variables: ☑️Temp ☑️Salinity ☑️Oxygen ☐pH ☐Nitrate ☐Chlorophyll         │ │
│ │                                                                             │ │
│ │ Depth Range: [0m] ────────●────── [2000m]  | Quality: [Good ▼]           │ │
│ └─────────────────────────────────────────────────────────────────────────────┘ │
│                                                                                 │
│ ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐       │
│ │   📈 METRICS        │ │   📊 STATISTICS     │ │   🌊 COVERAGE       │       │
│ │                     │ │                     │ │                     │       │
│ │ Active Floats: 156  │ │ Total Profiles: 12.5K│ │ Arabian Sea: 68%   │       │
│ │ Last Update: 2h ago │ │ Avg Depth: 850m     │ │ Bay of Bengal: 45%  │       │
│ │ Data Quality: 98.5% │ │ Temp Range: 2-30°C  │ │ Deep Ocean: 23%     │       │
│ │ Processing: Normal  │ │ Salinity: 32-36 PSU │ │ Coastal: 89%        │       │
│ └─────────────────────┘ └─────────────────────┘ └─────────────────────┘       │
│                                                                                 │
│ ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐       │
│ │   TEMPERATURE       │ │      SALINITY       │ │    OXYGEN (BGC)     │       │
│ │   Depth Profile     │ │   Contour Plot      │ │   Minimum Zones     │       │
│ │                     │ │                     │ │                     │       │
│ │     30°C            │ │ 36 ┌─────────────   │ │ 300 ┌─────────────   │       │
│ │      ██             │ │    │ ████████████   │ │     │ ██████████     │       │
│ │   25°C██            │ │ 35 │ ████████████   │ │ 200 │ ████████████   │       │
│ │      ████           │ │    │ ████████       │ │     │ ████████████   │       │
│ │   20°C████          │ │ 34 │ ████           │ │ 100 │ ████████       │       │
│ │      ██████         │ │    │ ██             │ │     │ ████           │       │
│ │   15°C██████        │ │ 33 │                │ │  50 │ ██             │       │
│ │      ████████       │ │    └─────────────   │ │     └─────────────   │       │
│ │   10°C████████      │ │    Jan Apr Jul Oct  │ │     0m  500m 1000m   │       │
│ │      ██████████     │ │                     │ │                     │       │
│ │    5°C██████████    │ │ [Interactive Plot] │ │ [OMZ Detection]     │       │
│ │      └─────────     │ │                     │ │                     │       │
│ │      0m    2000m    │ │                     │ │                     │       │
│ └─────────────────────┘ └─────────────────────┘ └─────────────────────┘       │
│                                                                                 │
│ ┌─────────────────────┐ ┌─────────────────────┐ ┌─────────────────────┐       │
│ │  Float Trajectories │ │   Seasonal Trends   │ │   Quality Control   │       │
│ │     Map View        │ │    Time Series      │ │    Status Panel     │       │
│ │                     │ │                     │ │                     │       │
│ │ ╔═══════════════════╗│ │ 30┌─────────────   │ │ ✅ Real-time QC     │       │
│ │ ║    Indian Ocean   ║│ │   │    ╱╲ ╱╲      │ │ ✅ Delayed-mode QC  │       │
│ │ ║                   ║│ │25 │   ╱  ╲╱  ╲     │ │ ⚠️  3 Suspect pts   │       │
│ │ ║  ●→●→● Float Path ║│ │   │  ╱        ╲    │ │ ❌ 1 Bad profile    │       │
│ │ ║                   ║│ │20 │ ╱          ╲   │ │                     │       │
│ │ ║     ●→●→●         ║│ │   │╱            ╲  │ │ Last Check: 1h ago  │       │
│ │ ║                   ║│ │15 └─────────────   │ │ Next Check: 2h      │       │
│ │ ║ Mumbai ⭐         ║│ │   Jan Apr Jul Oct   │ │                     │       │
│ │ ╚═══════════════════╝│ │                     │ │ [View QC Report]    │       │
│ │                     │ │ [Monsoon Analysis]  │ │                     │       │
│ └─────────────────────┘ └─────────────────────┘ └─────────────────────┘       │
│                                                                                 │
│ ┌─────────────────────────────────────────────────────────────────────────────┐ │
│ │ 💾 DATA EXPORT & SHARING                                                    │ │
│ │                                                                             │ │
│ │ [📄 Export CSV] [🔗 Generate Report] [📤 Share Dashboard] [🔄 Sync Status] │ │
│ │                                                                             │ │
│ │ Last Export: 2023-12-15 14:30 UTC | Report ID: RPT-20231215-001            │ │
│ └─────────────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 3. Data Flow Wireframes

### 3.1 RAG Pipeline Data Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           RAG PIPELINE DETAILED FLOW                            │
└─────────────────────────────────────────────────────────────────────────────────┘

User Query: "Show me salinity profiles near Mumbai in 2023"
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 1: QUERY ANALYSIS & PREPROCESSING                                        │
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐             │
│  │ Input Validation│    │ Intent Detection │    │Parameter Extract│             │
│  │ - Sanitization  │    │ - Data Query    │    │ - Location: Mumbai           │
│  │ - Length Check  │    │ - Visualization │    │ - Parameter: Salinity        │
│  │ - Safety Filter │    │ - Analysis      │    │ - Time: 2023                 │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘             │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 2: VECTOR SIMILARITY SEARCH                                              │
│                                                                                 │
│  Query Embedding                 Vector Database              Retrieved Chunks  │
│  ┌─────────────────┐            ┌─────────────────┐          ┌─────────────────┐ │
│  │ "Show salinity  │   Encode   │ Float 5906073:  │  Top-K   │ Chunk 1: Float  │ │
│  │ profiles near   │     ───→   │ Arabian Sea sal  │   ───→   │ 5906073 salinity│ │
│  │ Mumbai in 2023" │            │ 35.2 PSU mean..│          │ 35.2 PSU mean   │ │
│  │                 │            │                 │          │                 │ │
│  │ [0.1, 0.3, ..] │            │ Vector: [0.1..] │          │ Chunk 2: Mumbai │ │
│  └─────────────────┘            │                 │          │ region salinity │ │
│                                 │ Chunk: "Float.."│          │ patterns...     │ │
│                                 └─────────────────┘          └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 3: STRUCTURED DATABASE QUERY                                             │
│                                                                                 │
│  Generated MongoDB Query:                                                      │
│  {                                                                             │
│    "coordinates": {                                                            │
│      "$near": {                                                               │
│        "$geometry": {"type": "Point", "coordinates": [72.8777, 19.0760]},     │
│        "$maxDistance": 100000                                                  │
│      }                                                                         │
│    },                                                                          │
│    "date": {"$gte": "2023-01-01", "$lte": "2023-12-31"},                     │
│    "measurements.salinity": {"$exists": true, "$ne": null}                    │
│  }                                                                             │
│                                                                                │
│  Result: 15 profiles found                                                     │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 4: CONTEXT ASSEMBLY & LLM GENERATION                                     │
│                                                                                 │
│  Context Assembly:                                                             │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ System: You are FloatChat, expert in oceanographic data...                │
│  │                                                                            │
│  │ Retrieved Context:                                                         │
│  │ 1. Float 5906073 recorded salinity 35.2 PSU mean in Arabian Sea...        │
│  │ 2. Mumbai region shows salinity range 34.8-35.6 PSU during 2023...        │
│  │ 3. Monsoon influence reduces surface salinity June-September...            │
│  │                                                                            │
│  │ Structured Data: 15 profiles, average salinity 35.1 PSU                   │
│  │                                                                            │
│  │ User Query: Show me salinity profiles near Mumbai in 2023                 │
│  └────────────────────────────────────────────────────────────────────────────│
│                                    │                                          │
│                               LLM Processing                                  │
│                                    │                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ Generated Response:                                                        │
│  │                                                                            │
│  │ I found 15 salinity profiles near Mumbai in the Arabian Sea during 2023.  │
│  │ The data shows mean salinity values of 35.1 PSU with seasonal variation:  │
│  │                                                                            │
│  │ • Pre-monsoon (Mar-May): 35.4-35.6 PSU (higher due to evaporation)       │
│  │ • Monsoon (Jun-Sep): 34.8-35.2 PSU (reduced by freshwater input)         │
│  │ • Post-monsoon (Oct-Feb): 35.2-35.4 PSU (recovery period)                │
│  │                                                                            │
│  │ Notable features:                                                          │
│  │ - Clear halocline at 30-50m depth                                         │
│  │ - Maximum salinity at 100-150m depth                                      │
│  │                                                                            │
│  │ Sources: Float 5906073, Float 5906074, Float 5906075                      │
│  └────────────────────────────────────────────────────────────────────────────│
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 5: VISUALIZATION GENERATION                                              │
│                                                                                 │
│  Suggested Visualizations:                                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │ Salinity-Depth  │  │ Geographic Map  │  │ Seasonal Trends │               │
│  │ Profile Chart   │  │ Float Locations │  │ Time Series     │               │
│  │                 │  │                 │  │                 │               │
│  │ 36 PSU ┌─────── │  │ Mumbai ⭐       │  │ 36 ┌────╱╲───  │               │
│  │        │ ████   │  │   ● ● ●         │  │    │   ╱  ╲    │               │
│  │ 35 PSU │ ██████ │  │     ● ●         │  │ 35 │  ╱    ╲   │               │
│  │        │ ██████ │  │   ● ● ●         │  │    │ ╱      ╲  │               │
│  │ 34 PSU │ ████   │  │                 │  │ 34 └──────────  │               │
│  │        └─────── │  │ Arabian Sea     │  │    J M A S O N  │               │
│  │     0m    200m  │  │                 │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Data Ingestion Wireframe

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        DATA INGESTION PIPELINE FLOW                            │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐                              ┌─────────────────┐
│  ARGO GLOBAL    │                              │  INCOIS PORTAL  │
│  FTP SERVER     │                              │  WEB INTERFACE  │
│                 │                              │                 │
│ ┌─────────────┐ │                              │ ┌─────────────┐ │
│ │ar_index_    │ │                              │ │HTML Reports │ │
│ │global_prof  │ │                              │ │PDF Docs     │ │
│ │.txt         │ │                              │ │CSV Tables   │ │
│ └─────────────┘ │                              │ └─────────────┘ │
│                 │                              │                 │
│ ┌─────────────┐ │                              │ ┌─────────────┐ │
│ │NetCDF Files │ │                              │ │Status Pages │ │
│ │R*.nc, D*.nc │ │                              │ │Deployment   │ │
│ │             │ │                              │ │Info         │ │
│ └─────────────┘ │                              │ └─────────────┘ │
└─────────────────┘                              └─────────────────┘
        │                                                │
        │ FTP Download                                   │ HTTP Scraping
        ▼                                                ▼
┌─────────────────┐                              ┌─────────────────┐
│   FTP CRAWLER   │                              │  WEB SCRAPER    │
│                 │                              │                 │
│ • ftplib client │                              │ • requests      │
│ • File scanning │                              │ • BeautifulSoup │
│ • Batch download│                              │ • PDF parsing   │
│ • Progress track│                              │ • Table extract │
└─────────────────┘                              └─────────────────┘
        │                                                │
        │ Raw Files                                      │ Raw Content
        ▼                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           FILE CLASSIFICATION                                   │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │    .nc Files    │  │   .txt/.csv     │  │   .pdf/.html    │               │
│  │  NetCDF Data    │  │  Index Files    │  │  Documentation  │               │
│  │                 │  │                 │  │                 │               │
│  │ → NetCDF Parser │  │ → CSV Parser    │  │ → Text Extractor│               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
        │                        │                        │
        ▼                        ▼                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  PARSED DATA    │    │  STRUCTURED     │    │  TEXT CONTENT   │
│                 │    │  METADATA       │    │                 │
│ Float ID: 5906  │    │ Profile Index   │    │ "INCOIS deploy  │
│ Cycle: 001      │    │ Location: Lat/  │    │ 8 floats in Q4  │
│ Date: 2023-03   │    │ Lon coords      │    │ 2023..."        │
│ Coordinates: [] │    │ Variables: T,S  │    │                 │
│ Measurements:   │    │ QC flags        │    │ "Salinity QC    │
│ - depth: 5.0    │    │                 │    │ procedures..."  │
│ - temp: 28.5    │    │                 │    │                 │
│ - salinity: 35.2│    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
        │                        │                        │
        ▼                        ▼                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           DATA NORMALIZATION                                   │
│                                                                                 │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ PROFILE SUMMARY GENERATION                                                 │
│  │                                                                            │
│  │ Input: Parsed NetCDF Data                                                  │
│  │ Output: "Float 5906073 cycle 001 (2023-03-15): surface temp 28.5°C,       │
│  │         mean depth temp 12.3°C; salinity mean 35.2 PSU. 80 levels."       │
│  └────────────────────────────────────────────────────────────────────────────│
│                                                                                │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ METADATA ENRICHMENT                                                        │
│  │                                                                            │
│  │ • Add region classification (Arabian Sea, Bay of Bengal)                   │
│  │ • Calculate depth statistics (min, max, mean)                              │
│  │ • Assess data quality flags                                                │
│  │ • Link to source files for provenance                                      │
│  └────────────────────────────────────────────────────────────────────────────│
└─────────────────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                             TEXT CHUNKING                                      │
│                                                                                │
│  ┌─────────────────┐                              ┌─────────────────┐         │
│  │ PROFILE CHUNKS  │                              │ DOCUMENT CHUNKS │         │
│  │                 │                              │                 │         │
│  │ Chunk 1:        │                              │ Chunk 1:        │         │
│  │ "Float 5906073  │                              │ "INCOIS deploys │         │
│  │ recorded temp   │                              │ floats in Arab  │         │
│  │ 28.5°C at surf" │                              │ Sea for monsoon │         │
│  │                 │                              │ monitoring..."  │         │
│  │ Chunk 2:        │                              │                 │         │
│  │ "Salinity shows │                              │ Chunk 2:        │         │
│  │ seasonal var    │                              │ "Quality control│         │
│  │ 34.8-35.6 PSU"  │                              │ procedures use  │         │
│  │                 │                              │ automated and   │         │
│  │ Metadata:       │                              │ expert review"  │         │
│  │ - float_id      │                              │                 │         │
│  │ - coordinates   │                              │ Metadata:       │         │
│  │ - date          │                              │ - source_doc    │         │
│  │ - parameters    │                              │ - doc_type      │         │
│  └─────────────────┘                              └─────────────────┘         │
└─────────────────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           EMBEDDING GENERATION                                 │
│                                                                                │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ SENTENCE TRANSFORMER PROCESSING                                            │
│  │                                                                            │
│  │ Model: all-MiniLM-L6-v2                                                    │
│  │ Input: Text chunks (400 tokens avg)                                        │
│  │ Output: 384-dimensional vectors                                             │
│  │                                                                            │
│  │ Batch Processing:                                                          │
│  │ Chunks 1-100   → Embeddings [0.1, 0.3, -0.2, ...] × 384                  │
│  │ Chunks 101-200 → Embeddings [0.2, 0.1, 0.4, ...]  × 384                  │
│  │ ...                                                                        │
│  │                                                                            │
│  │ Normalization: L2 norm for cosine similarity                               │
│  └────────────────────────────────────────────────────────────────────────────│
└─────────────────────────────────────────────────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              STORAGE LAYER                                     │
│                                                                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │   VECTOR DB     │  │    MONGODB      │  │   OBJECT STORE  │               │
│  │                 │  │                 │  │                 │               │
│  │ FAISS Index:    │  │ profiles:       │  │ MinIO/S3:       │               │
│  │ - Embeddings    │  │ - Structured    │  │ - Raw NetCDF    │               │
│  │ - Vector IDs    │  │   profile data  │  │ - PDF files     │               │
│  │               │  │ - Metadata      │  │ - Backups       │               │
│  │ SQLite Meta:    │  │ - Geospatial    │  │                 │               │
│  │ - Chunk text    │  │   indexes       │  │                 │               │
│  │ - Metadata      │  │                 │  │                 │               │
│  │ - Source refs   │  │ knowledge_base: │  │                 │               │
│  │                 │  │ - RAG docs      │  │                 │               │
│  │                 │  │ - Embeddings    │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 4. Mobile-First Responsive Design Wireframes

### 4.1 Mobile Chat Interface

```
┌─────────────────────────────┐
│ 🌊 FloatChat      ☰ ⚙️ ❓  │
├─────────────────────────────┤
│                             │
│ 💬 Chat                     │
│ ┌─────────────────────────┐ │
│ │👤 Show temp near Mumbai│ │
│ │                        │ │
│ │🤖 Found 15 profiles... │ │
│ │Surface: 26-30°C        │ │
│ │Thermocline: 50-100m    │ │
│ │                        │ │
│ │Sources: Float 5906073  │ │
│ │                        │ │
│ │📊 📥 🗺️              │ │
│ └─────────────────────────┘ │
│                             │
│ ┌─────────────────────────┐ │
│ │💬 Ask about ocean data..│ │
│ │              [🎤] [📤] │ │
│ └─────────────────────────┘ │
│                             │
│ 🎯 Quick Queries            │
│ • Temperature Arabian Sea   │
│ • Salinity Bay of Bengal    │
│ • Float locations          │
│                             │
│ ┌─────────────────────────┐ │
│ │📊 Temperature Profile   │ │
│ │                        │ │
│ │  30°C ██               │ │
│ │  25°C ████             │ │
│ │  20°C ██████           │ │
│ │  15°C ████████         │ │
│ │       0m    1000m      │ │
│ └─────────────────────────┘ │
│                             │
│ [📊 View All Charts]        │
└─────────────────────────────┘
```

### 4.2 Tablet Layout

```
┌─────────────────────────────────────────────────────────────────────────┐
│ 🌊 FloatChat ARGO                           [Settings] [Help] [Export] │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│ ┌─────────────────────────────┐  ┌─────────────────────────────────────┐ │
│ │      💬 Chat Interface       │  │       📊 Visualizations           │ │
│ │                             │  │                                    │ │
│ │ ┌─────────────────────────┐ │  │ ┌─────────────────────────────────┐ │ │
│ │ │👤 User: Show salinity   │ │  │ │    Temperature vs Depth        │ │ │
│ │ │near Mumbai in 2023      │ │  │ │                                │ │ │
│ │ │                         │ │  │ │  30°C ┌─────────────────────   │ │ │
│ │ │🤖 AI: Found 15 profiles │ │  │ │       │ ████████████████████   │ │ │
│ │ │Mean salinity: 35.1 PSU  │ │  │ │  20°C │ ████████████████       │ │ │
│ │ │Seasonal variation:      │ │  │ │       │ ████████               │ │ │
│ │ │• Pre-monsoon: 35.4 PSU  │ │  │ │  10°C │ ████                   │ │ │
│ │ │• Monsoon: 34.8 PSU      │ │  │ │       └─────────────────────   │ │ │
│ │ │• Post-monsoon: 35.2 PSU │ │  │ │         0m     1000m    2000m   │ │ │
│ │ │                         │ │  │ └─────────────────────────────────┘ │ │
│ │ │Sources: 3 floats        │ │  │                                    │ │
│ │ │[📊View] [📥Export]      │ │  │ ┌─────────────────────────────────┐ │ │
│ │ └─────────────────────────┘ │  │ │        Geographic Map           │ │ │
│ │                             │  │ │                                │ │ │
│ │ ┌─────────────────────────┐ │  │ │   🔵 Float Locations           │ │ │
│ │ │💬 Type your question... │ │  │ │                                │ │ │
│ │ │            [🎤] [Send]  │ │  │ │  Arabian Sea    🔵  🔵         │ │ │
│ │ └─────────────────────────┘ │  │ │      🔵     🔵     🔵          │ │ │
│ └─────────────────────────────┘  │ │          Mumbai ⭐              │ │ │
│                                 │ └─────────────────────────────────┘ │ │
│ 📋 Recent: Temp Arabian Sea     │                                    │ │
│           Salinity Bay Bengal   │ [📊 Switch Chart] [🗺️ Full Map]    │ │
│           BGC oxygen zones      │                                    │ │
└─────────────────────────────────┘  └─────────────────────────────────────┘ │
│                                                                         │
│ 📊 [Active Floats: 156] [Profiles: 12.5K] [Coverage: 98.5%]           │
└─────────────────────────────────────────────────────────────────────────┘
```

## 5. Backend Service Architecture Wireframes

### 5.1 Service Layer Dependencies

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                         BACKEND SERVICE ARCHITECTURE                           │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              PRESENTATION LAYER                                │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │  FastAPI Routes │  │    Middleware   │  │  WebSocket      │               │
│  │  /chat/query    │  │  - CORS         │  │  Real-time      │               │
│  │  /visualize/*   │  │  - Rate Limit   │  │  Updates        │               │
│  │  /health        │  │  - Auth         │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
                                     │
                              Dependency Injection
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                               SERVICE LAYER                                    │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │ QueryProcessor  │  │   RAG Chain     │  │  Visualization  │               │
│  │                 │  │                 │  │   Service       │               │
│  │ • Parameter Ext │  │ • LLM Calls     │  │ • Chart Gen     │               │
│  │ • Intent Class  │  │ • Prompt Build  │  │ • Map Creation  │               │
│  │ • Query Build   │  │ • Response Parse│  │ • Data Export   │               │
│  │                 │  │                 │  │                 │               │
│  │ Dependencies:   │  │ Dependencies:   │  │ Dependencies:   │               │
│  │ - EmbeddingServ │  │ - Mistral API   │  │ - MongoDB       │               │
│  │ - VectorStore   │  │ - Groq API      │  │ - Query Results │               │
│  │ - MongoDB       │  │ - Knowledge DB  │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
                                     │
                               Service Dependencies
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              INTEGRATION LAYER                                 │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │ EmbeddingService│  │   VectorStore   │  │ DataIngestion   │               │
│  │                 │  │                 │  │   Pipeline      │               │
│  │ • Sentence Trans│  │ • FAISS Local   │  │ • FTP Crawler   │               │
│  │ • Batch Process │  │ • MongoDB Atlas │  │ • Web Scraper   │               │
│  │ • Normalization │  │ • Similarity    │  │ • File Parsers  │               │
│  │                 │  │   Search        │  │ • Data Transform│               │
│  │ Tech Stack:     │  │                 │  │                 │               │
│  │ - transformers  │  │ Tech Stack:     │  │ Tech Stack:     │               │
│  │ - torch         │  │ - faiss-cpu     │  │ - netCDF4       │               │
│  │ - numpy         │  │ - motor         │  │ - BeautifulSoup │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
                                     │
                               Database Connections
                                     ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                               DATA LAYER                                       │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │   MongoDB       │  │     Redis       │  │   Object Store  │               │
│  │   Service       │  │    Service      │  │   (MinIO/S3)    │               │
│  │                 │  │                 │  │                 │               │
│  │ • Connection    │  │ • Cache Mgmt    │  │ • File Storage  │               │
│  │   Management    │  │ • Rate Limiting │  │ • Binary Data   │               │
│  │ • Query Exec    │  │ • Session Store │  │ • Backup        │               │
│  │ • Index Mgmt    │  │ • Pub/Sub       │  │                 │               │
│  │ • Aggregation   │  │                 │  │ Tech Stack:     │               │
│  │                 │  │ Tech Stack:     │  │ - boto3/minio   │               │
│  │ Tech Stack:     │  │ - redis-py      │  │ - async i/o     │               │
│  │ - motor         │  │ - asyncio       │  │                 │               │
│  │ - pymongo       │  │                 │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Database Schema Design

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           MONGODB COLLECTIONS DESIGN                           │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│ Collection: argo_profiles                                                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│ {                                                                               │
│   "_id": ObjectId("..."),                                                      │
│   "float_id": "5906073",                                                       │
│   "profile_id": "5906073_001",                                                 │
│   "cycle_number": 1,                                                           │
│   "date": ISODate("2023-03-15T12:30:00Z"),                                    │
│   "coordinates": {                                                             │
│     "type": "Point",                                                           │
│     "coordinates": [75.50, 15.20]  // [longitude, latitude]                   │
│   },                                                                           │
│   "region": "Arabian Sea",                                                     │
│   "measurements": [                                                            │
│     {                                                                          │
│       "depth": 5.0,                                                           │
│       "pressure": 5.1,                                                        │
│       "temperature": 28.5,                                                    │
│       "salinity": 35.2,                                                       │
│       "oxygen": 220.5,      // BGC floats only                               │
│       "qc_flags": {"temp": 1, "sal": 1, "oxy": 2}                            │
│     },                                                                         │
│     // ... more depth levels                                                  │
│   ],                                                                           │
│   "metadata": {                                                               │
│     "platform_type": "ARGO_FLOAT",                                            │
│     "data_center": "INCOIS",                                                  │
│     "pi_name": "Dr. Ocean Researcher",                                        │
│     "float_type": "core",  // core, bgc, deep                                 │
│     "sensors": ["CTD", "DOXY"]                                                │
│   },                                                                           │
│   "data_quality": {                                                           │
│     "position_qc": 1,                                                         │
│     "time_qc": 1,                                                             │
│     "profile_qc": "A",                                                        │
│     "good_measurements": 78,                                                  │
│     "suspect_measurements": 2                                                 │
│   },                                                                           │
│   "derived_stats": {                                                          │
│     "max_depth": 1850.0,                                                      │
│     "temp_surface": 28.5,                                                     │
│     "temp_mean": 12.3,                                                        │
│     "temp_min": 2.1,                                                          │
│     "salinity_mean": 34.8,                                                    │
│     "thermocline_depth": 75.0                                                 │
│   },                                                                           │
│   "source_file": "s3://floatchat/argo_ftp/dac/incois/5906073/D5906073_001.nc",│
│   "processed_at": ISODate("2024-01-15T10:00:00Z"),                           │
│   "rag_summary": "Float 5906073 cycle 001: surface temp 28.5°C, mean 12.3°C" │
│ }                                                                              │
│                                                                                │
│ Indexes:                                                                       │
│ • {"coordinates": "2dsphere"}  // Geospatial queries                          │
│ • {"date": 1, "float_id": 1}   // Time-series queries                         │
│ • {"region": 1, "date": 1}     // Regional analysis                           │
│ • {"metadata.float_type": 1}   // Float type filtering                        │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│ Collection: knowledge_base                                                      │
├─────────────────────────────────────────────────────────────────────────────────┤
│ {                                                                               │
│   "_id": ObjectId("..."),                                                      │
│   "content": "Salinity in the Arabian Sea shows seasonal variation...",        │
│   "embedding": [0.1, 0.2, -0.1, ...],  // 384-dimensional vector             │
│   "metadata": {                                                               │
│     "source": "INCOIS_annual_report_2023.pdf",                               │
│     "page": 45,                                                               │
│     "section": "Regional Oceanography",                                       │
│     "float_id": "5906073",  // if profile-specific                            │
│     "region": "Arabian Sea",                                                  │
│     "parameters": ["salinity", "temperature"],                                │
│     "doc_type": "report"  // report, profile_summary, qc_procedure            │
│   },                                                                           │
│   "keywords": ["salinity", "seasonal", "arabian sea", "monsoon"],             │
│   "chunk_id": "chunk_001_p45",                                                │
│   "token_count": 387,                                                         │
│   "created_at": ISODate("2024-01-15T10:00:00Z")                              │
│ }                                                                              │
│                                                                                │
│ Vector Search Index: (MongoDB Atlas)                                           │
│ {                                                                              │
│   "name": "vector_index",                                                     │
│   "type": "vectorSearch",                                                     │
│   "definition": {                                                             │
│     "fields": [{                                                              │
│       "type": "vector",                                                       │
│       "path": "embedding",                                                    │
│       "numDimensions": 384,                                                   │
│       "similarity": "cosine"                                                  │
│     }, {                                                                      │
│       "type": "filter",                                                       │
│       "path": "metadata.region"                                               │
│     }]                                                                        │
│   }                                                                           │
│ }                                                                              │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│ Collection: user_sessions                                                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│ {                                                                               │
│   "_id": ObjectId("..."),                                                      │
│   "session_id": "sess_abc123def456",                                          │
│   "user_id": "user_xyz789",  // optional                                      │
│   "chat_history": [                                                           │
│     {                                                                          │
│       "timestamp": ISODate("2024-01-15T10:00:00Z"),                          │
│       "query": "Show me temperature profiles near Mumbai",                     │
│       "response": "I found 15 temperature profiles...",                       │
│       "processing_time": 1.23,                                                │
│       "sources_used": ["Float 5906073", "Float 5906074"],                     │
│       "mongo_query": {                                                        │
│         "coordinates": {"$near": {...}},                                      │
│         "measurements.temperature": {"$exists": true}                          │
│       },                                                                       │
│       "results_count": 15,                                                    │
│       "visualizations_generated": ["temperature_profile", "geographic_map"]    │
│     }                                                                          │
│   ],                                                                           │
│   "preferences": {                                                            │
│     "default_region": "Arabian Sea",                                          │
│     "preferred_units": "metric",                                              │
│     "chart_style": "scientific"                                               │
│   },                                                                           │
│   "created_at": ISODate("2024-01-15T09:00:00Z"),                             │
│   "last_activity": ISODate("2024-01-15T10:30:00Z"),                          │
│   "total_queries": 5,                                                         │
│   "avg_session_duration": 1800  // seconds                                    │
│ }                                                                              │
│                                                                                │
│ TTL Index: {"last_activity": 1} expires after 30 days                         │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│ Collection: float_trajectories                                                  │
├─────────────────────────────────────────────────────────────────────────────────┤
│ {                                                                               │
│   "_id": ObjectId("..."),                                                      │
│   "float_id": "5906073",                                                       │
│   "deployment_info": {                                                         │
│     "date": ISODate("2023-01-01T00:00:00Z"),                                  │
│     "location": {"type": "Point", "coordinates": [75.0, 15.0]},               │
│     "deploying_ship": "SAGAR_SAMPADA",                                         │
│     "project": "Indian Ocean Argo"                                            │
│   },                                                                           │
│   "current_status": "active",  // active, inactive, dead, unknown             │
│   "last_position": {                                                          │
│     "type": "Point",                                                          │
│     "coordinates": [75.5, 15.2],                                              │
│     "date": ISODate("2023-12-15T14:30:00Z")                                   │
│   },                                                                           │
│   "trajectory_points": [                                                      │
│     {                                                                          │
│       "date": ISODate("2023-01-15T12:00:00Z"),                               │
│       "location": {"type": "Point", "coordinates": [75.1, 15.1]},             │
│       "cycle_number": 1,                                                      │
│       "surface_time_hours": 6.5,                                              │
│       "drift_distance_km": 12.3                                               │
│     }                                                                          │
│     // ... more trajectory points                                             │
│   ],                                                                           │
│   "float_specifications": {                                                   │
│     "model": "APEX",                                                          │
│     "manufacturer": "Teledyne Webb Research",                                 │
│     "sensors": [                                                              │
│       {"type": "CTD", "model": "SBE-41CP", "serial": "12345"},               │
│       {"type": "DOXY", "model": "Aanderaa-4330", "serial": "67890"}          │
│     ],                                                                         │
│     "target_depth": 2000,                                                     │
│     "cycle_period_days": 10,                                                  │
│     "expected_lifetime_cycles": 150                                           │
│   },                                                                           │
│   "performance_stats": {                                                      │
│     "total_cycles": 45,                                                       │
│     "successful_profiles": 43,                                                │
│     "data_transmission_rate": 95.6,                                           │
│     "battery_voltage": 12.1,                                                  │
│     "estimated_remaining_cycles": 105                                         │
│   }                                                                            │
│ }                                                                              │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 6. API Interaction Wireframes

### 6.1 Request/Response Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           API ENDPOINT INTERACTIONS                            │
└─────────────────────────────────────────────────────────────────────────────────┘

Frontend Request:
POST /chat/query
{
  "query": "Show me temperature profiles near Mumbai in Arabian Sea during 2023",
  "session_id": "sess_abc123"
}

                                    │
                                    ▼

┌─────────────────────────────────────────────────────────────────────────────────┐
│                           BACKEND PROCESSING FLOW                              │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│ 1. Request Validation                                                           │
│    ├─ Input sanitization                                                       │
│    ├─ Query length validation                                                  │
│    └─ Rate limiting check                                                      │
│                                                                                 │
│ 2. Query Processing                                                            │
│    ├─ Parameter extraction: location="Mumbai", time="2023", param="temperature"│
│    ├─ Intent classification: "data_retrieval"                                  │
│    └─ Query embedding generation                                               │
│                                                                                 │
│ 3. Vector Search                                                               │
│    ├─ Similarity search in knowledge_base                                      │
│    ├─ Metadata filtering by region                                             │
│    └─ Top-K retrieval (K=8)                                                    │
│                                                                                 │
│ 4. Database Query                                                              │
│    ├─ MongoDB geospatial query generation                                      │
│    ├─ Profile data retrieval                                                   │
│    └─ Result aggregation                                                       │
│                                                                                 │
│ 5. Response Generation                                                          │
│    ├─ LLM prompt construction                                                  │
│    ├─ Context injection                                                        │
│    ├─ Mistral API call (with Groq fallback)                                   │
│    └─ Response post-processing                                                 │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

                                    │
                                    ▼

API Response:
{
  "response": "I found 15 temperature profiles in the Arabian Sea near Mumbai during 2023. The data reveals interesting seasonal patterns:\n\n**Surface Temperature Variations:**\n• Pre-monsoon (March-May): 28-30°C\n• Monsoon (June-September): 26-28°C\n• Post-monsoon (October-February): 27-29°C\n\n**Key Observations:**\n• Clear thermocline established at 50-100m depth\n• Maximum temperature gradient occurs during pre-monsoon period\n• Deep water temperatures remain stable at 4-6°C below 1000m\n\n**Data Sources:** Float 5906073, Float 5906074, Float 5906075\n**Quality Control:** All profiles passed real-time and delayed-mode QC",
  
  "retrieved_sources": [
    "Float 5906073",
    "Float 5906074", 
    "Float 5906075",
    "INCOIS_deployment_report_2023.pdf"
  ],
  
  "structured_data_count": 15,
  
  "mongo_query": {
    "coordinates": {
      "$near": {
        "$geometry": {"type": "Point", "coordinates": [72.8777, 19.0760]},
        "$maxDistance": 100000
      }
    },
    "date": {"$gte": "2023-01-01T00:00:00Z", "$lte": "2023-12-31T23:59:59Z"},
    "measurements.temperature": {"$exists": true, "$ne": null}
  },
  
  "visualization_suggestions": [
    "temperature_depth_profile",
    "geographic_map", 
    "seasonal_time_series"
  ],
  
  "processing_time": 1.234,
  "session_updated": true
}

┌─────────────────────────────────────────────────────────────────────────────────┐
│                          VISUALIZATION API CALLS                               │
├─────────────────────────────────────────────────────────────────────────────────┤
│                                                                                 │
│ GET /visualize/temperature_profile/5906073                                     │
│                                                                                 │
│ Response:                                                                       │
│ {                                                                              │
│   "chart_config": {                                                           │
│     "data": [{                                                                │
│       "x": [28.5, 28.2, 27.8, 25.1, 22.3, ...],  // temperatures            │
│       "y": [0, 10, 20, 50, 100, ...],             // depths                  │
│       "type": "scatter",                                                      │
│       "mode": "lines+markers",                                                │
│       "name": "Float 5906073",                                                │
│       "line": {"width": 3, "color": "red"}                                    │
│     }],                                                                        │
│     "layout": {                                                               │
│       "title": "Temperature Profile - Float 5906073",                         │
│       "xaxis": {"title": "Temperature (°C)"},                                 │
│       "yaxis": {"title": "Depth (m)", "autorange": "reversed"}               │
│     }                                                                          │
│   },                                                                           │
│   "data_points": 80,                                                          │
│   "float_id": "5906073",                                                      │
│   "chart_type": "temperature_profile",                                        │
│   "metadata": {                                                               │
│     "profile_date": "2023-03-15T12:30:00Z",                                  │
│     "max_depth": 1850.0,                                                      │
│     "surface_temp": 28.5,                                                     │
│     "deep_temp": 4.2,                                                         │
│     "thermocline_depth": 75.0                                                 │
│   }                                                                            │
│ }                                                                              │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## 7. Error Handling & Edge Cases Wireframes

### 7.1 Error Response Flow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              ERROR HANDLING FLOW                               │
└─────────────────────────────────────────────────────────────────────────────────┘

User Query: "Show me XYZ data for location ABC123 invalid query!!!"

                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           VALIDATION LAYER                                     │
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐             │
│  │ Input Sanitizer │    │ Query Validator │    │ Rate Limiter    │             │
│  │                 │    │                 │    │                 │             │
│  │ ❌ Contains     │    │ ❌ Invalid      │    │ ✅ Within       │             │
│  │   special chars │    │   location      │    │   limits        │             │
│  │ ❌ Too long     │    │ ❌ Malformed    │    │                 │             │
│  │ ❌ Suspicious   │    │   parameters    │    │                 │             │
│  │   patterns      │    │                 │    │                 │             │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘             │
│           │                       │                       │                    │
│           └───────────────────────┼───────────────────────┘                    │
│                                   │                                            │
│                            Error Detected                                      │
│                                   ▼                                            │
└─────────────────────────────────────────────────────────────────────────────────┘

HTTP 400 Bad Request Response:
{
  "error": "Invalid query format",
  "details": {
    "code": "VALIDATION_ERROR",
    "message": "Query contains invalid location identifier 'ABC123'",
    "suggestions": [
      "Try: 'Show me temperature data near Mumbai'",
      "Try: 'Show me salinity profiles in Arabian Sea'",
      "Try: 'Find oxygen data for Bay of Bengal'"
    ],
    "valid_locations": [
      "Mumbai", "Chennai", "Kochi", "Arabian Sea", "Bay of Bengal"
    ]
  },
  "timestamp": "2024-01-15T10:00:00Z",
  "request_id": "req_abc123"
}

┌─────────────────────────────────────────────────────────────────────────────────┐
│                          SERVICE FAILURE HANDLING                              │
│                                                                                 │
│  Valid Query: "Show me temperature near Mumbai"                                │
│                                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐             │
│  │ Vector Search   │    │ LLM Service     │    │ Database Query  │             │
│  │                 │    │                 │    │                 │             │
│  │ ✅ Success      │    │ ❌ Mistral      │    │ ✅ Success      │             │
│  │   8 chunks ret  │    │   API timeout   │    │   15 profiles   │             │
│  │                 │    │ ✅ Groq         │    │                 │             │
│  │                 │    │   Fallback OK   │    │                 │             │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘             │
│                                   │                                            │
│                            Graceful Fallback                                  │
│                                   ▼                                            │
└─────────────────────────────────────────────────────────────────────────────────┘

HTTP 200 OK Response (with warning):
{
  "response": "I found 15 temperature profiles near Mumbai in the Arabian Sea...",
  "retrieved_sources": ["Float 5906073", "Float 5906074"],
  "structured_data_count": 15,
  "visualization_suggestions": ["temperature_profile", "geographic_map"],
  "processing_time": 2.156,
  "warnings": [
    {
      "type": "service_fallback",
      "message": "Primary LLM service temporarily unavailable, used backup service",
      "impact": "minimal"
    }
  ],
  "service_status": {
    "vector_search": "healthy",
    "database": "healthy", 
    "llm_primary": "degraded",
    "llm_fallback": "healthy"
  }
}
```

### 7.2 No Data Found Scenarios

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          NO DATA FOUND HANDLING                                │
└─────────────────────────────────────────────────────────────────────────────────┘

User Query: "Show me temperature data near Antarctica from INCOIS floats"

Processing Results:
• Vector Search: 2 relevant chunks found (general info about polar regions)
• Database Query: 0 profiles found (no INCOIS floats in Antarctic waters)
• LLM Context: Limited oceanographic knowledge about Antarctic regions

                                    │
                                    ▼

HTTP 200 OK Response:
{
  "response": "I couldn't find any INCOIS ARGO float data near Antarctica. This is expected since INCOIS (Indian National Centre for Ocean Information Services) primarily operates floats in the Indian Ocean region, including the Arabian Sea and Bay of Bengal.\n\n**Why no data exists:**\n• INCOIS focuses on Indian Ocean waters\n• Antarctic waters are covered by other Argo programs (primarily Australian, Chilean, and international collaborations)\n• Extreme conditions in polar regions require specialized floats\n\n**Alternative suggestions:**\n• Explore INCOIS data in Arabian Sea or Bay of Bengal\n• For Antarctic data, consider accessing the Global Argo database\n• Southern Ocean data is available from other data centers\n\n**Would you like me to show you:**\n• Temperature profiles from Indian Ocean regions?\n• Available INCOIS float locations?\n• General information about polar oceanography?",

  "retrieved_sources": [
    "INCOIS_coverage_report.pdf",
    "Global_Argo_regions.pdf"
  ],
  
  "structured_data_count": 0,
  "mongo_query": {
    "coordinates": {
      "$near": {
        "$geometry": {"type": "Point", "coordinates": [0, -70]},
        "$maxDistance": 500000
      }
    },
    "metadata.data_center": "INCOIS"
  },
  
  "visualization_suggestions": [],
  
  "alternative_suggestions": [
    {
      "query": "Show me INCOIS temperature data in Arabian Sea",
      "reason": "Data available in primary INCOIS coverage area"
    },
    {
      "query": "What regions do INCOIS floats cover?", 
      "reason": "Learn about available data coverage"
    },
    {
      "query": "Show me all active float locations",
      "reason": "Visualize global float distribution"
    }
  ],
  
  "processing_time": 0.834,
  "data_availability": {
    "requested_region": "Antarctica",
    "data_center": "INCOIS",
    "profiles_found": 0,
    "nearest_data_distance_km": 2500,
    "alternative_regions": ["Arabian Sea", "Bay of Bengal", "Southern Indian Ocean"]
  }
}
```

## 8. Performance & Scalability Wireframes

### 8.1 System Performance Monitoring

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           PERFORMANCE DASHBOARD                                │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                              REAL-TIME METRICS                                 │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │ API Performance │  │ Database Perf   │  │ AI Services     │               │
│  │                 │  │                 │  │                 │               │
│  │ Requests/sec: 45│  │ Query Time:     │  │ Embedding:      │               │
│  │ Avg Response:   │  │ • Profiles: 45ms│  │ • Batch: 230ms  │               │
│  │   1.2 seconds   │  │ • Vector: 15ms  │  │ • Single: 45ms  │               │
│  │                 │  │ • Geo: 25ms     │  │                 │               │
│  │ Success Rate:   │  │                 │  │ LLM Response:   │               │
│  │   99.2%         │  │ Connection Pool:│  │ • Mistral: 800ms│               │
│  │                 │  │   8/20 active   │  │ • Groq: 1200ms  │               │
│  │ Rate Limited:   │  │                 │  │                 │               │
│  │   0.1%          │  │ Index Usage:    │  │ Fallback Rate:  │               │
│  │                 │  │   95% optimal   │  │   2.3%          │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │ System Resources│  │ Cache Hit Rates │  │ Error Rates     │               │
│  │                 │  │                 │  │                 │               │
│  │ CPU Usage: 35%  │  │ Redis Cache:    │  │ 4xx Errors: 2%  │               │
│  │ Memory: 2.1GB   │  │   Hit: 78%      │  │ 5xx Errors: 0.1%│               │
│  │ Disk I/O:       │  │   Miss: 22%     │  │                 │               │
│  │   Read: 50MB/s  │  │                 │  │ Vector Search   │               │
│  │   Write: 12MB/s │  │ Query Cache:    │  │   Failures: 0%  │               │
│  │                 │  │   Hit: 65%      │  │                 │               │
│  │ Network:        │  │   Miss: 35%     │  │ DB Timeouts:    │               │
│  │   In: 25Mbps    │  │                 │  │   0.05%         │               │
│  │   Out: 45Mbps   │  │ Embedding Cache:│  │                 │               │
│  │                 │  │   Hit: 89%      │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────┐
│                            TRAFFIC PATTERNS                                    │
│                                                                                 │
│  Hour  │ Requests │ Avg Response │ Cache Hit │ Errors │ Active Users            │
│  ──────┼──────────┼──────────────┼───────────┼────────┼────────────────────── │
│  08:00 │    156   │    1.1s      │    82%    │   1%   │    23                 │
│  09:00 │    234   │    1.3s      │    79%    │   2%   │    34                 │
│  10:00 │    445   │    1.2s      │    85%    │   1%   │    67                 │
│  11:00 │    398   │    1.4s      │    76%    │   3%   │    58                 │
│  12:00 │    289   │    1.1s      │    88%    │   1%   │    45                 │
│                                                                                 │
│  Peak Usage Patterns:                                                          │
│  • Morning hours (9-11 AM): Research institutions accessing data               │
│  • Afternoon (2-4 PM): Student queries and educational use                     │  
│  • Evening (6-8 PM): International users in different time zones              │
│                                                                                 │
│  Geographic Distribution:                                                       │
│  • India: 65% of traffic (primary target users)                               │
│  • International: 35% (researchers, students globally)                        │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 8.2 Scaling Strategy Wireframe

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            HORIZONTAL SCALING PLAN                             │
└─────────────────────────────────────────────────────────────────────────────────┘

Current State (Single Instance):
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │   Frontend      │  │   Backend       │  │   Databases     │               │
│  │   Streamlit     │  │   FastAPI       │  │                 │               │
│  │   Single Pod    │  │   Single Pod    │  │  MongoDB Atlas  │               │
│  │                 │  │                 │  │  Redis Cluster  │               │
│  │   Capacity:     │  │   Capacity:     │  │  Vector Store   │               │
│  │   50 users      │  │   100 req/sec   │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘

Scaled State (High Traffic):
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          LOAD BALANCER                                         │
│                     (Nginx/CloudFlare)                                         │
│                              │                                                 │
│                    ┌─────────┼─────────┐                                       │
│                    │         │         │                                       │
│  ┌─────────────────▼─┐  ┌────▼────┐  ┌─▼─────────────────┐                    │
│  │   Frontend #1     │  │Frontend │  │   Frontend #3     │                    │
│  │   Streamlit       │  │   #2    │  │   Streamlit       │                    │
│  │   (50 users)      │  │         │  │   (50 users)      │                    │
│  └─────────────────┬─┘  └────┬────┘  └─┬─────────────────┘                    │
│                    │         │         │                                       │
│                    └─────────┼─────────┘                                       │
│                              │                                                 │
│                    ┌─────────▼─────────┐                                       │
│                    │   API Gateway     │                                       │
│                    │  (Rate Limiting)  │                                       │
│                    │                   │                                       │
│          ┌─────────┼─────────┼─────────┼─────────┐                             │
│          │         │         │         │         │                             │
│  ┌───────▼──┐ ┌────▼────┐ ┌──▼──────┐ ┌─▼───────┐                             │
│  │Backend #1│ │Backend  │ │Backend  │ │Backend  │                             │
│  │FastAPI   │ │  #2     │ │   #3    │ │   #4    │                             │
│  │(Chat)    │ │(Viz)    │ │(Chat)   │ │(Viz)    │                             │
│  └───────┬──┘ └────┬────┘ └──┬──────┘ └─┬───────┘                             │
│          │         │         │         │                                       │
│          └─────────┼─────────┼─────────┘                                       │
│                    │         │                                                 │
│  ┌─────────────────▼─────────▼─────────────────┐                               │
│  │              DATABASE LAYER                 │                               │
│  │                                             │                               │
│  │  MongoDB Atlas (Sharded):                  │                               │
│  │  ├─ Shard 1: Arabian Sea data              │                               │
│  │  ├─ Shard 2: Bay of Bengal data            │                               │
│  │  └─ Shard 3: Global data + indexes         │                               │
│  │                                             │                               │
│  │  Redis Cluster (3 nodes):                  │                               │
│  │  ├─ Cache partition 1: Query results       │                               │
│  │  ├─ Cache partition 2: Embeddings          │                               │
│  │  └─ Cache partition 3: Sessions            │                               │
│  │                                             │                               │
│  │  Vector Store (Distributed):               │                               │
│  │  ├─ Primary: MongoDB Vector Search         │                               │
│  │  └─ Backup: FAISS cluster                  │                               │
│  └─────────────────────────────────────────────┘                               │
│                                                                                 │
│  Capacity: 500+ concurrent users, 1000+ req/sec                               │
└─────────────────────────────────────────────────────────────────────────────────┘

Auto-Scaling Triggers:
┌─────────────────────────────────────────────────────────────────────────────────┐
│  Metric                    │ Threshold │ Action                                 │
│  ─────────────────────────┼───────────┼─────────────────────────────────────── │
│  CPU Usage                │   > 70%   │ Scale out backend pods                 │
│  Memory Usage             │   > 80%   │ Scale out backend pods                 │
│  Request Queue Depth      │   > 50    │ Scale out immediately                  │
│  Response Time            │   > 3s    │ Scale out + investigate               │
│  Error Rate               │   > 5%    │ Alert + failover                      │
│  Concurrent Users         │   > 400   │ Pre-emptive scaling                   │
│  Database Connections     │   > 80%   │ Scale connection pool                 │
│  Vector Search Latency    │   > 200ms │ Scale vector service                  │
└─────────────────────────────────────────────────────────────────────────────────┘
```

This comprehensive wireframe documentation provides a complete blueprint for implementing the FloatChat ARGO system, covering everything from user interface design to backend scalability planning. The system is designed to handle real-world oceanographic research needs while maintaining scientific accuracy and user accessibility.   │
│  │ - Sanitization  │    │ - Data Query    │    │ - Location: Mumbai           │
│  │ - Length Check  │    │ - Visualization │    │ - Parameter: Salinity        │
│  │ - Safety Filter │    │ - Analysis      │    │ - Time: 2023                 │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘             │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 2: VECTOR SIMILARITY SEARCH                                              │
│                                                                                 │
│  Query Embedding                 Vector Database              Retrieved Chunks  │
│  ┌─────────────────┐            ┌─────────────────┐          ┌─────────────────┐ │
│  │ "Show salinity  │   Encode   │ Float 5906073:  │  Top-K   │ Chunk 1: Float  │ │
│  │ profiles near   │     ───→   │ Arabian Sea sal  │   ───→   │ 5906073 salinity│ │
│  │ Mumbai in 2023" │            │ 35.2 PSU mean..│          │ 35.2 PSU mean   │ │
│  │                 │            │                 │          │                 │ │
│  │ [0.1, 0.3, ..] │            │ Vector: [0.1..] │          │ Chunk 2: Mumbai │ │
│  └─────────────────┘            │                 │          │ region salinity │ │
│                                 │ Chunk: "Float.."│          │ patterns...     │ │
│                                 └─────────────────┘          └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 3: STRUCTURED DATABASE QUERY                                             │
│                                                                                 │
│  Generated MongoDB Query:                                                      │
│  {                                                                             │
│    "coordinates": {                                                            │
│      "$near": {                                                               │
│        "$geometry": {"type": "Point", "coordinates": [72.8777, 19.0760]},     │
│        "$maxDistance": 100000                                                  │
│      }                                                                         │
│    },                                                                          │
│    "date": {"$gte": "2023-01-01", "$lte": "2023-12-31"},                     │
│    "measurements.salinity": {"$exists": true, "$ne": null}                    │
│  }                                                                             │
│                                                                                │
│  Result: 15 profiles found                                                     │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 4: CONTEXT ASSEMBLY & LLM GENERATION                                     │
│                                                                                 │
│  Context Assembly:                                                             │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ System: You are FloatChat, expert in oceanographic data...                │
│  │                                                                            │
│  │ Retrieved Context:                                                         │
│  │ 1. Float 5906073 recorded salinity 35.2 PSU mean in Arabian Sea...        │
│  │ 2. Mumbai region shows salinity range 34.8-35.6 PSU during 2023...        │
│  │ 3. Monsoon influence reduces surface salinity June-September...            │
│  │                                                                            │
│  │ Structured Data: 15 profiles, average salinity 35.1 PSU                   │
│  │                                                                            │
│  │ User Query: Show me salinity profiles near Mumbai in 2023                 │
│  └────────────────────────────────────────────────────────────────────────────│
│                                    │                                          │
│                               LLM Processing                                  │
│                                    │                                          │
│  ┌─────────────────────────────────────────────────────────────────────────────┤
│  │ Generated Response:                                                        │
│  │                                                                            │
│  │ I found 15 salinity profiles near Mumbai in the Arabian Sea during 2023.  │
│  │ The data shows mean salinity values of 35.1 PSU with seasonal variation:  │
│  │                                                                            │
│  │ • Pre-monsoon (Mar-May): 35.4-35.6 PSU (higher due to evaporation)       │
│  │ • Monsoon (Jun-Sep): 34.8-35.2 PSU (reduced by freshwater input)         │
│  │ • Post-monsoon (Oct-Feb): 35.2-35.4 PSU (recovery period)                │
│  │                                                                            │
│  │ Notable features:                                                          │
│  │ - Clear halocline at 30-50m depth                                         │
│  │ - Maximum salinity at 100-150m depth                                      │
│  │                                                                            │
│  │ Sources: Float 5906073, Float 5906074, Float 5906075                      │
│  └────────────────────────────────────────────────────────────────────────────│
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  STEP 5: VISUALIZATION GENERATION                                              │
│                                                                                 │
│  Suggested Visualizations:                                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐               │
│  │ Salinity-Depth  │  │ Geographic Map  │  │ Seasonal Trends │               │
│  │ Profile Chart   │  │ Float Locations │  │ Time Series     │               │
│  │                 │  │                 │  │                 │               │
│  │ 36 PSU ┌─────── │  │ Mumbai ⭐       │  │ 36 ┌────╱╲───  │               │
│  │        │ ████   │  │   ● ● ●         │  │    │   ╱  ╲    │               │
│  │ 35 PSU │ ██████ │  │     ● ●         │  │ 35 │  ╱    ╲   │               │
│  │        │ ██████ │  │   ● ● ●         │  │    │ ╱      ╲  │               │
│  │ 34 PSU │ ████   │  │                 │  │ 34 └──────────  │               │
│  │        └─────── │  │ Arabian Sea     │  │    J M A S O N  │               │
│  │     0m    200m  │  │                 │  │                 │               │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘               │
└─────────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Data Ingestion Wireframe

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                        DATA INGESTION PIPELINE FLOW                            │
└─────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐                              ┌─────────────────┐
│  ARGO GLOBAL    │                              │  INCOIS PORTAL  │
│  FTP SERVER     │                              │  WEB INTERFACE  │
│                 │                              │                 │
│ ┌─────────────┐ │                              │ ┌─────────────┐ │
│ │ar_index_    │ │                              │ │HTML Reports │ │
│ │global_prof  │ │                              │ │PDF Docs     │ │
│ │.txt         │ │                              │ │CSV Tables   │ │
│ └─────────────┘ │                              │ └─────────────┘ │
│                 │                              │                 │
│ ┌─────────────┐ │                              │ ┌─────────────┐ │
│ │NetCDF Files │ │                              │ │Status Pages │ │
│ │R*.nc, D*.nc │ │                              │ │Deployment   │ │
│ │             │ │                              │ │Info         │ │
│ └─────────────┘ │                              │ └─────────────┘ │
└─────────────────┘                              └─────────────────┘
        │                                                │
        │ FTP Download                                   │ HTTP Scraping
        ▼                                                ▼
┌─────────────────┐                              ┌─────────────────┐
│   FTP CRAWLER   │                              │  WEB SCRAPER    │
│                 │                              │                 │
│ • ftplib client │                              │ • requests      │
│ • File scanning │
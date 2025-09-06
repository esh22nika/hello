ARGO Global FTP Dataset Questions (5)
1. Temperature Analysis Query
"Show me temperature profiles in Arabian Sea near Mumbai from 2023 with depth analysis"
Expected RAG Pipeline Flow:

Chunking: Extracts NetCDF temperature measurements into 500-token chunks
FAISS Search: Retrieves temperature profile chunks with geographical filtering
Mistral LLM: Generates response with proper oceanographic units (°C)
Visualization: Temperature-depth profile chart showing thermocline structure

Expected Response Format:
I found 23 temperature profiles in the Arabian Sea near Mumbai from 2023. The data shows:

Surface temperatures: 26.8-29.2°C (seasonal variation)
Thermocline depth: 45-80m (typical for monsoon-influenced waters)
Deep water temperatures: 4.2-6.1°C below 1000m depth

Key findings:
- Clear seasonal thermocline development during monsoon months
- Maximum surface warming in April-May (pre-monsoon)
- Cooling effect during southwest monsoon (June-September)

Sources: Float 5906073, Float 5906074, Float 5906076


2. Salinity Comparison Query


"Compare salinity patterns between Bay of Bengal and Arabian Sea during monsoon season"
RAG Components:

Parameter Extraction: Identifies salinity parameter and regional comparison
Vector Search: Retrieves salinity chunks from both regions
LLM Reasoning: Explains monsoon-driven salinity differences
Visualization: Side-by-side salinity contour plots



3. BGC Float Discovery Query



"What BGC parameters are available from ARGO floats in Indian Ocean and show oxygen data"
Technical Flow:

Chunking: BGC parameter descriptions from NetCDF metadata
FAISS: Semantic search for biogeochemical content
Mistral: Lists available parameters with scientific context
Visualization: Oxygen minimum zone depth profiles

4. Deep Float Analysis Query


"Find the deepest ARGO measurements in Southern Indian Ocean and analyze temperature structure"
RAG Processing:

Structured Query: MongoDB geospatial query for Southern Indian Ocean
Vector Search: Deep profile text chunks
LLM Response: Deep water mass characteristics
Visualization: Deep temperature-pressure profiles to 4000m

5. Float Trajectory Query



"Track float 5906073 trajectory and show its temperature measurements over time"
Pipeline Elements:

Metadata Chunking: Float deployment and trajectory information
Time Series Retrieval: Chronological profile data
Contextual Response: Float lifecycle and data quality
Visualization: Trajectory map with temperature color coding






INCOIS Portal Dataset Questions (5)


6. Indian Float Deployment Query
"What Indian ARGO floats has INCOIS deployed in 2023 and their current status?"
RAG Process:

Web Content Chunking: INCOIS deployment reports and status pages
Semantic Search: Institution-specific deployment information
LLM Integration: Synthesizes deployment strategy and operational status
Visualization: Deployment timeline and regional distribution map




7. Quality Control Procedures Query
"Explain INCOIS quality control procedures for ARGO data and their three-way QC process"
Technical Implementation:

Document Chunking: QC procedure documentation from INCOIS portal
Domain Knowledge: Quality flag interpretation (1=Good, 2=Probably good, etc.)
Expert Response: Detailed QC methodology explanation
Visualization: QC flag distribution charts and data quality metrics




8. Regional Coverage Query
"Show INCOIS ARGO float coverage in Arabian Sea and Bay of Bengal with deployment strategy"
RAG Components:

Institutional Content: INCOIS regional strategy documents
Coverage Analysis: Float density and geographical distribution
Strategic Context: Regional oceanographic priorities
Visualization: Coverage density heatmap with deployment locations




9. Collaboration Query
"How does INCOIS collaborate with global ARGO network and data sharing protocols?"
Processing Flow:

Organizational Chunking: INCOIS collaboration and data sharing documentation
Vector Retrieval: International cooperation content
Contextual Response: India's role in global ARGO program
Visualization: Data flow diagram and collaboration network



10. Research Applications Query
"What research applications and scientific findings has INCOIS published using ARGO data from Indian Ocean?"
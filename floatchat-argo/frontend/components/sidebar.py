# frontend/components/sidebar.py
"""
Sidebar component with navigation, query templates, and system status.
"""

import streamlit as st
from typing import List, Optional

class Sidebar:
    """Sidebar component for navigation and quick actions"""
    
    def __init__(self):
        self.query_templates = [
            "Show me temperature profiles near Mumbai",
            "Compare salinity in Arabian Sea vs Bay of Bengal",
            "What BGC parameters are available in the Indian Ocean?",
            "Find floats deployed by INCOIS in 2023",
            "Show me oxygen minimum zones",
            "What's the deepest ARGO measurement available?",
            "Display float trajectories in the Arabian Sea",
            "Compare pre-monsoon and post-monsoon temperatures"
        ]
    
    def render_header(self):
        """Render sidebar header"""
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1.5rem;
            border-radius: 15px;
            color: white;
            text-align: center;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        ">
            <h2 style="margin: 0; font-size: 1.8rem;">🌊 FloatChat ARGO</h2>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">AI-Powered Ocean Data Explorer</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_quick_queries(self) -> Optional[str]:
        """Render quick query templates"""
        st.markdown("### 🎯 Quick Query Templates")
        st.markdown("Click any template to start exploring:")
        
        selected_template = None
        
        for i, template in enumerate(self.query_templates):
            if st.button(
                template,
                key=f"template_{i}",
                help="Click to use this query template"
            ):
                selected_template = template
        
        return selected_template
    
    def render_system_status(self):
        """Render system status metrics"""
        st.markdown("---")
        st.markdown("### 📊 System Status")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Active Floats", "156", delta="12", delta_color="normal")
            st.metric("Response Time", "1.2s", delta="-0.3s", delta_color="inverse")
        
        with col2:
            st.metric("Profiles", "12.5K", delta="234", delta_color="normal")
            st.metric("Coverage", "98.5%", delta="0.2%", delta_color="normal")
        
        # Status indicators
        st.markdown("#### Service Health")
        status_items = [
            ("🟢 Backend API", "Operational"),
            ("🟢 Vector Search", "Operational"),
            ("🟡 LLM Service", "Degraded"),
            ("🟢 Database", "Operational")
        ]
        
        for status, description in status_items:
            st.markdown(f"{status}: {description}")
    
    def render_filters(self):
        """Render data filters and options"""
        st.markdown("---")
        st.markdown("### 🛠️ Filters & Options")
        
        # Region filter
        region = st.selectbox(
            "Focus Region",
            ["All Regions", "Arabian Sea", "Bay of Bengal", "Indian Ocean", "Southern Ocean"],
            index=0
        )
        
        # Data quality filter
        quality = st.selectbox(
            "Data Quality",
            ["All Data", "Good Quality Only", "Real-time Only", "Delayed-mode Only"],
            index=1
        )
        
        # Time range
        time_range = st.selectbox(
            "Time Period",
            ["All Time", "Last Month", "Last 6 Months", "Last Year", "Custom Range"],
            index=3
        )
        
        # Max results
        max_results = st.slider("Max Results", 1, 100, 20)
        
        # Parameter selection
        st.markdown("#### Parameters")
        params = {
            "Temperature": st.checkbox("Temperature", value=True),
            "Salinity": st.checkbox("Salinity", value=True),
            "Oxygen": st.checkbox("Oxygen", value=False),
            "pH": st.checkbox("pH", value=False),
            "Nitrate": st.checkbox("Nitrate", value=False),
            "Chlorophyll": st.checkbox("Chlorophyll", value=False)
        }
        
        return {
            "region": region,
            "quality": quality,
            "time_range": time_range,
            "max_results": max_results,
            "parameters": [k for k, v in params.items() if v]
        }
    
    def render_actions(self):
        """Render action buttons"""
        st.markdown("---")
        st.markdown("### ⚡ Quick Actions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🗑️ Clear Chat", help="Clear chat history"):
                return "clear_chat"
        
        with col2:
            if st.button("📊 Dashboard", help="Go to dashboard view"):
                return "dashboard"
        
        if st.button("📥 Export Data", help="Export current data"):
            return "export"
        
        if st.button("❓ Help", help="Show help information"):
            return "help"
        
        return None
    
    def render_complete_sidebar(self):
        """Render complete sidebar"""
        with st.sidebar:
            self.render_header()
            
            # Quick queries
            selected_template = self.render_quick_queries()
            
            # System status
            self.render_system_status()
            
            # Filters
            filters = self.render_filters()
            
            # Actions
            action = self.render_actions()
            
            return {
                "selected_template": selected_template,
                "filters": filters,
                "action": action
            }


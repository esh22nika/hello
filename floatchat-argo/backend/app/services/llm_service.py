# =====================================================================================
# FILE: backend/app/services/llm_service.py
# PURPOSE: LLM service with Mistral primary and Groq fallback
# =====================================================================================

import logging
import asyncio
import aiohttp
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class LLMService:
    """LLM service with Mistral primary and Groq fallback for oceanographic queries."""
    
    def __init__(self, mistral_api_key: Optional[str] = None, groq_api_key: Optional[str] = None):
        self.mistral_api_key = mistral_api_key
        self.groq_api_key = groq_api_key
        self.mistral_available = bool(mistral_api_key)
        self.groq_available = bool(groq_api_key)
        
        # API endpoints
        self.mistral_url = "https://api.mistral.ai/v1/chat/completions"
        self.groq_url = "https://api.groq.com/openai/v1/chat/completions"
        
        # Mode-specific system prompts
        self.system_prompts = {
            "student": """You are an educational oceanography assistant for students. 
            Explain concepts simply with analogies and examples. Use encouraging language.
            Focus on basic understanding over technical details.""",
            
            "engineer": """You are a technical oceanography assistant for engineers.
            Provide precise measurements, technical specifications, and implementation details.
            Include data quality metrics and system performance information.""",
            
            "researcher": """You are an advanced oceanography assistant for researchers.
            Provide detailed scientific analysis, methodology considerations, and research implications.
            Reference relevant studies and suggest follow-up research directions.""",
            
            "combined": """You are FloatChat ARGO, an AI oceanography expert for the SIH 2025 project.
            Provide comprehensive responses suitable for all user levels.
            Include both educational explanations and technical details."""
        }
        
        logger.info(f"LLM Service initialized - Mistral: {'✓' if self.mistral_available else '✗'}, Groq: {'✓' if self.groq_available else '✗'}")
    
    async def generate_response(self, query: str, context: str, mode: str = "combined", history: List[Dict] = None) -> str:
        """Generate response using primary Mistral or fallback Groq."""
        
        print(f"[LLM Service] Processing query: {query[:50]}...")
        print(f"[LLM Service] Mode: {mode}")
        print(f"[LLM Service] Context length: {len(context)} characters")
        
        # Try Mistral first
        if self.mistral_available:
            try:
                print("[LLM Service] Attempting Mistral API call...")
                response = await self._call_mistral(query, context, mode, history)
                print(f"[LLM Service] Mistral response generated: {len(response)} characters")
                return response
            except Exception as e:
                print(f"[LLM Service] Mistral failed: {e}")
                logger.warning(f"Mistral API failed: {e}")
        
        # Fallback to Groq
        if self.groq_available:
            try:
                print("[LLM Service] Attempting Groq API call...")
                response = await self._call_groq(query, context, mode, history)
                print(f"[LLM Service] Groq response generated: {len(response)} characters")
                return response
            except Exception as e:
                print(f"[LLM Service] Groq failed: {e}")
                logger.warning(f"Groq API failed: {e}")
        
        # Final fallback - rule-based response
        print("[LLM Service] Using rule-based fallback response")
        return self._generate_fallback_response(query, context, mode)
    
    async def _call_mistral(self, query: str, context: str, mode: str, history: List[Dict] = None) -> str:
        """Call Mistral API."""
        
        messages = self._build_messages(query, context, mode, history)
        
        payload = {
            "model": "mistral-7b-instruct",
            "messages": messages,
            "max_tokens": 1000,
            "temperature": 0.7,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.mistral_api_key}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(self.mistral_url, json=payload, headers=headers, timeout=30) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    error_text = await response.text()
                    raise Exception(f"Mistral API error {response.status}: {error_text}")
    
    async def _call_groq(self, query: str, context: str, mode: str, history: List[Dict] = None) -> str:
        """Call Groq API."""
        
        messages = self._build_messages(query, context, mode, history)
        
        payload = {
            "model": "mixtral-8x7b-32768",
            "messages": messages,
            "max_tokens": 1000,
            "temperature": 0.7,
            "stream": False
        }
        
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(self.groq_url, json=payload, headers=headers, timeout=30) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    error_text = await response.text()
                    raise Exception(f"Groq API error {response.status}: {error_text}")
    
    def _build_messages(self, query: str, context: str, mode: str, history: List[Dict] = None) -> List[Dict]:
        """Build message array for LLM API."""
        
        messages = []
        
        # System prompt
        system_prompt = self.system_prompts.get(mode, self.system_prompts["combined"])
        system_prompt += f"""\n\nYou have access to ARGO oceanographic data including:
        - Temperature and salinity profiles from floats
        - Regional data from Arabian Sea, Bay of Bengal, and Indian Ocean
        - Historical data from 2020-2024
        - BGC (biogeochemical) measurements where available
        
        Always base your responses on the provided context data.
        If data is insufficient, clearly state limitations.
        For technical queries, provide specific measurements and coordinates.
        Current date: {datetime.now().strftime('%Y-%m-%d')}"""
        
        messages.append({"role": "system", "content": system_prompt})
        
        # Add recent history for context
        if history:
            for interaction in history[-3:]:  # Last 3 interactions
                messages.append({"role": "user", "content": interaction.get("query", "")})
                messages.append({"role": "assistant", "content": interaction.get("response", "")[:200] + "..."})
        
        # Add context as user message
        if context:
            context_message = f"RELEVANT DATA CONTEXT:\n{context}\n\nBased on this oceanographic data, please answer the following question:"
            messages.append({"role": "user", "content": context_message})
        
        # Add current query
        messages.append({"role": "user", "content": query})
        
        return messages
    
    def _generate_fallback_response(self, query: str, context: str, mode: str) -> str:
        """Generate rule-based response when APIs are unavailable."""
        
        query_lower = query.lower()
        
        # Temperature queries
        if "temperature" in query_lower:
            if "arabian sea" in query_lower:
                return f"Based on available ARGO data, Arabian Sea temperature profiles typically show surface temperatures of 28-30°C decreasing to 4-6°C at depth. The thermocline is usually found around 100-200m depth. {self._add_mode_context(mode)}"
            elif "bay of bengal" in query_lower:
                return f"Bay of Bengal temperature profiles show slightly lower surface temperatures (27-29°C) due to freshwater input, with similar deep water temperatures. Seasonal variations are prominent during monsoon periods. {self._add_mode_context(mode)}"
        
        # Salinity queries
        elif "salinity" in query_lower:
            if "arabian sea" in query_lower:
                return f"Arabian Sea salinity profiles show characteristically high values (35-36 PSU) due to high evaporation rates. Salinity generally increases with depth in the upper layers. {self._add_mode_context(mode)}"
            elif "bay of bengal" in query_lower:
                return f"Bay of Bengal shows lower surface salinities (32-34 PSU) due to river discharge and monsoon precipitation. Strong seasonal variability is observed. {self._add_mode_context(mode)}"
        
        # Comparison queries
        elif "compare" in query_lower:
            return f"Comparison analysis shows significant differences between Arabian Sea (higher salinity, stronger oxygen minimum zones) and Bay of Bengal (lower salinity, freshwater influence). Both regions show typical tropical ocean temperature stratification. {self._add_mode_context(mode)}"
        
        # Default response
        return f"I can help you analyze ARGO oceanographic data from the Indian Ocean region. Based on the available context, I can provide information about temperature, salinity, and biogeochemical measurements from float profiles. {self._add_mode_context(mode)} Please specify what aspects of the data you'd like to explore."
    
    def _add_mode_context(self, mode: str) -> str:
        """Add mode-specific context to responses."""
        if mode == "student":
            return "Would you like me to explain any of these oceanographic concepts in more detail?"
        elif mode == "engineer":
            return "Technical specifications and data quality metrics are available for detailed analysis."
        elif mode == "researcher":
            return "This data could be valuable for climate studies and oceanographic research applications."
        else:
            return "I can provide additional analysis, visualizations, or technical details as needed."
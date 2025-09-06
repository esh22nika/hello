# =====================================================================================
# FILE: backend/app/embeddings/chunker.py
# PURPOSE: Fix ImportError - Text chunking with oceanographic context
# =====================================================================================

import re
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

def chunk_text(text: str, chunk_size: int = 400, overlap: int = 80) -> List[str]:
    """
    Split text into overlapping chunks for embeddings with oceanographic context preservation.
    
    Args:
        text: Input text to chunk
        chunk_size: Maximum characters per chunk
        overlap: Overlap characters between chunks
        
    Returns:
        List of text chunks
    """
    if not text or len(text) < chunk_size:
        return [text] if text else []
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Split into sentences for better semantic boundaries
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        # Check if adding sentence exceeds chunk size
        if len(current_chunk + sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Start new chunk with overlap
            current_chunk = current_chunk[-overlap:] + " " + sentence
        else:
            current_chunk += " " + sentence if current_chunk else sentence
    
    # Add final chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks

def profile_to_text(profile: Dict[str, Any]) -> str:
    """
    Convert ARGO float profile dictionary to readable text for RAG processing.
    
    Args:
        profile: Dictionary containing ARGO profile data
        
    Returns:
        Human-readable text representation
    """
    if not isinstance(profile, dict):
        return str(profile)
    
    text_parts = []
    
    # Basic profile information
    float_id = profile.get('float_id', 'unknown')
    region = profile.get('region', 'unknown')
    date = profile.get('date')
    
    text_parts.append(f"ARGO Float {float_id} profile in {region}")
    
    if date:
        if isinstance(date, datetime):
            date_str = date.strftime('%Y-%m-%d')
        else:
            date_str = str(date)
        text_parts.append(f"recorded on {date_str}")
    
    # Measurement summary
    measurements = profile.get('measurements', [])
    if measurements:
        depths = [m.get('depth', 0) for m in measurements if 'depth' in m]
        temps = [m.get('temperature') for m in measurements if m.get('temperature') is not None]
        salinities = [m.get('salinity') for m in measurements if m.get('salinity') is not None]
        
        if depths:
            max_depth = max(depths)
            text_parts.append(f"with {len(measurements)} measurements down to {max_depth}m depth")
        
        if temps:
            temp_range = f"{min(temps):.1f}-{max(temps):.1f}°C"
            text_parts.append(f"temperature range {temp_range}")
        
        if salinities:
            sal_range = f"{min(salinities):.1f}-{max(salinities):.1f} PSU"
            text_parts.append(f"salinity range {sal_range}")
        
        # Check for BGC parameters
        bgc_params = []
        for measurement in measurements[:5]:  # Check first few measurements
            for param in ['oxygen', 'ph', 'nitrate', 'chlorophyll']:
                if param in measurement and measurement[param] is not None:
                    bgc_params.append(param)
        
        if bgc_params:
            unique_params = list(set(bgc_params))
            text_parts.append(f"BGC parameters: {', '.join(unique_params)}")
    
    # Quality information
    quality = profile.get('data_quality', {})
    if quality:
        profile_qc = quality.get('profile_qc', '')
        if profile_qc in ['A', 'B']:
            text_parts.append("passed quality control")
        elif profile_qc in ['C', 'D']:
            text_parts.append("flagged in quality control")
    
    # Derived statistics
    stats = profile.get('derived_stats', {})
    if stats:
        if 'thermocline_depth' in stats:
            text_parts.append(f"thermocline at {stats['thermocline_depth']}m")
        if 'temperature_mean' in stats:
            text_parts.append(f"mean temperature {stats['temperature_mean']:.1f}°C")
        if 'salinity_mean' in stats:
            text_parts.append(f"mean salinity {stats['salinity_mean']:.1f} PSU")
    
    return ". ".join(text_parts) + "."

def create_oceanographic_chunks(profile_data: Dict[str, Any]) -> List[str]:
    """
    Create specialized chunks for oceanographic data with domain context.
    
    Args:
        profile_data: ARGO profile data dictionary
        
    Returns:
        List of contextual text chunks
    """
    chunks = []
    
    # Main profile summary
    main_text = profile_to_text(profile_data)
    chunks.extend(chunk_text(main_text, chunk_size=300, overlap=50))
    
    # Detailed measurement chunks
    measurements = profile_data.get('measurements', [])
    if len(measurements) > 10:
        # Create depth-binned summaries
        depth_bins = [
            (0, 50, "surface waters"),
            (50, 200, "mixed layer"),
            (200, 1000, "intermediate waters"),
            (1000, 4000, "deep waters"),
            (4000, 6000, "abyssal waters")
        ]
        
        for min_depth, max_depth, layer_name in depth_bins:
            layer_measurements = [
                m for m in measurements 
                if min_depth <= m.get('depth', 0) < max_depth
            ]
            
            if layer_measurements:
                layer_text = f"Float {profile_data.get('float_id')} {layer_name} ({min_depth}-{max_depth}m): "
                
                # Temperature summary
                temps = [m['temperature'] for m in layer_measurements if 'temperature' in m]
                if temps:
                    layer_text += f"temperature {min(temps):.1f}-{max(temps):.1f}°C, "
                
                # Salinity summary
                sals = [m['salinity'] for m in layer_measurements if 'salinity' in m]
                if sals:
                    layer_text += f"salinity {min(sals):.1f}-{max(sals):.1f} PSU, "
                
                layer_text += f"{len(layer_measurements)} measurements"
                chunks.append(layer_text)
    
    return chunks
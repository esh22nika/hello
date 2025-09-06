"""
Common helpers and logging setup.
"""
import logging
import json
from datetime import datetime
from typing import Any

LOG_FORMAT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"


def configure_logging(level: str = "INFO"):
    logging.basicConfig(level=getattr(logging, level.upper(), logging.INFO), format=LOG_FORMAT)


def jsonify(obj: Any):
    """
    Convert common python objects (datetime, numpy types) to JSON-serializable.
    Minimal; prefer using pydantic models in API responses.
    """
    def default(o):
        if hasattr(o, "isoformat"):
            return o.isoformat()
        try:
            import numpy as np
            if isinstance(o, (np.integer,)):
                return int(o)
            if isinstance(o, (np.floating,)):
                return float(o)
            if isinstance(o, (np.ndarray,)):
                return o.tolist()
        except Exception:
            pass
        return str(o)
    return json.loads(json.dumps(obj, default=default))

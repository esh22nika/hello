# =====================================================================================
# FILE: backend/app/data_ingestion/__init__.py
# PURPOSE: Mark package and expose core ingestion classes
# =====================================================================================

from .argo_ftp_crawler import ArgoFTPCrawler
from .incois_scraper import INCOISScraper

__all__ = ["ArgoFTPCrawler", "INCOISScraper"]

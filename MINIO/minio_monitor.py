# ==============================
# minio_monitor.py
# ==============================

import time
from minio import Minio
import subprocess

minio_client = Minio("127.0.0.1:9000", access_key="minioadmin", secret_key="minioadmin", secure=False)
bucket = "incois-data"
processed_files = set()

while True:
    objs = minio_client.list_objects(bucket, recursive=True)
    for obj in objs:
        if obj.object_name not in processed_files:
            print(f"New file detected: {obj.object_name}")
            # Trigger parser and FAISS update
            subprocess.run(["python", "argo_parser.py"])
            subprocess.run(["python", "rag_update.py"])
            processed_files.add(obj.object_name)
    time.sleep(600)  # Check every 10 minutes

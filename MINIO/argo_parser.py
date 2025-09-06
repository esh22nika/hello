# ==============================
# argo_parser.py
# ==============================

import os
import netCDF4
import json
from pymongo import MongoClient
from minio import Minio
from datetime import datetime
from langchain.embeddings import HuggingFaceEmbeddings

# MinIO config
minio_client = Minio("127.0.0.1:9000", access_key="minioadmin", secret_key="minioadmin", secure=False)
bucket = "incois-data"

# MongoDB
mongo = MongoClient("mongodb://localhost:27017/")
db = mongo["floatchat"]
meta_col = db["metadata"]

# HuggingFace embeddings
embeddings = HuggingFaceEmbeddings()

def list_objects(bucket_name):
    objs = minio_client.list_objects(bucket_name, recursive=True)
    return [o.object_name for o in objs]

def parse_nc_file(file_path):
    ds = netCDF4.Dataset(file_path)
    data = {}
    for var in ds.variables:
        try:
            data[var] = ds.variables[var][:].tolist()
        except:
            pass
    ds.close()
    return data

def process_season(season_folder):
    objects = list_objects(f"{bucket}/{season_folder}")
    for obj in objects:
        local_path = f"temp/{os.path.basename(obj)}"
        minio_client.fget_object(bucket, obj, local_path)
        parsed_data = parse_nc_file(local_path)
        vec = embeddings.embed_query(json.dumps(parsed_data))
        meta_col.insert_one({
            "season": season_folder,
            "file": obj,
            "timestamp": datetime.now(),
            "embedding": vec
        })
        os.remove(local_path)
        print(f"Processed {obj}")

if __name__ == "__main__":
    seasons = ["argo", "incois"]
    for s in seasons:
        process_season(s)

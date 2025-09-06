# minio_client.py
from minio import Minio
import os

MINIO_ENDPOINT = "127.0.0.1:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin"

client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=False
)

def list_objects(bucket_name, prefix=""):
    return [obj.object_name for obj in client.list_objects(bucket_name, prefix=prefix, recursive=True)]

def download_object(bucket_name, object_name, local_path):
    client.fget_object(bucket_name, object_name, local_path)

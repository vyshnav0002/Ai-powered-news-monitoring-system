import boto3
import os
import sys
from datetime import datetime
import yaml

# Add the project root directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Starting upload to S3...")

# Load config
with open("config/config.yaml", "r") as f:
    config = yaml.safe_load(f)

DATA_DIR = "data/processed"
TODAY = datetime.today().strftime('%Y-%m-%d')

def upload_file(local_path, s3_path):
    s3 = boto3.client('s3', region_name=config["aws"]["region"])
    try:
        s3.upload_file(local_path, config["aws"]["bucket_name"], s3_path)
        logger.info(f"Uploaded: {local_path} → s3://{config['aws']['bucket_name']}/{s3_path}")
    except Exception as e:
        logger.error(f"Error uploading {local_path}: {e}")

def upload_all_files():
    for filename in os.listdir(DATA_DIR):
        if filename.endswith(f"{TODAY}.json"):
            local_path = os.path.join(DATA_DIR, filename)
            s3_path = f"news-data/{TODAY}/{filename}"
            upload_file(local_path, s3_path)

if __name__ == "__main__":
    upload_all_files()
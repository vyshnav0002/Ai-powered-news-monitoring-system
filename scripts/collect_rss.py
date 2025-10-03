import feedparser
import json
import os
from datetime import datetime
import boto3
import yaml
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.logger import get_logger

logger = get_logger(__name__)

# Load config
with open("config/config.yaml", "r") as f:
    config = yaml.safe_load(f)

def collect_rss_articles():
    logger.info("Started collecting RSS feeds.")
    try:
        articles = fetch_articles()
        filename = f"data/raw/rss_articles_{datetime.now().date()}.json"
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        save_to_json(articles, filename)
        logger.info(f"Saved {len(articles)} RSS articles to {filename}")
        upload_to_s3(filename, config["aws"]["bucket_name"], f"news-data/{datetime.now().date()}/{os.path.basename(filename)}")
    except Exception as e:
        logger.error(f"Error collecting RSS articles: {e}")

def fetch_articles():
    all_articles = []
    for source, url in config["rss_feeds"].items():
        logger.info(f"Fetching articles from {source}")
        feed = feedparser.parse(url)
        for entry in feed.entries:
            article = {
                "source": source,
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": entry.get("summary", "")
            }
            all_articles.append(article)
    return all_articles

def save_to_json(articles, filename):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(articles, f, indent=4)

def upload_to_s3(local_file, bucket_name, s3_file):
    s3 = boto3.client('s3', region_name=config["aws"]["region"])
    try:
        s3.upload_file(local_file, bucket_name, s3_file)
        logger.info(f"Uploaded: {local_file} → s3://{bucket_name}/{s3_file}")
    except Exception as e:
        logger.error(f"Error uploading {local_file}: {e}")

if __name__ == "__main__":
    collect_rss_articles()
import praw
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

# Reddit API credentials
reddit = praw.Reddit(
    client_id=config["reddit"]["client_id"],
    client_secret=config["reddit"]["client_secret"],
    user_agent=config["reddit"]["user_agent"]
)

def collect_reddit():
    logger.info("Started collecting Reddit posts.")
    try:
        posts = fetch_posts(limit=100)  # Reduced limit for simplicity
        filename = f"data/raw/reddit_posts_{datetime.now().date()}.json"
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        save_to_json(posts, filename)
        logger.info(f"Saved {len(posts)} Reddit posts to {filename}")
        upload_to_s3(filename, config["aws"]["bucket_name"], f"news-data/{datetime.now().date()}/{os.path.basename(filename)}")
    except Exception as e:
        logger.error(f"Error collecting Reddit posts: {e}")

def fetch_posts(limit=100):
    all_posts = []
    for subreddit in config["reddit"]["subreddits"]:
        logger.info(f"Fetching posts from r/{subreddit}")
        for post in reddit.subreddit(subreddit).hot(limit=limit // len(config["reddit"]["subreddits"])):
            post_info = {
                "id": post.id,
                "subreddit": subreddit,
                "title": post.title,
                "text": post.selftext,
                "created_utc": post.created_utc,
                "score": post.score,
                "num_comments": post.num_comments,
                "url": post.url
            }
            all_posts.append(post_info)
    return all_posts

def save_to_json(data, filename):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def upload_to_s3(local_file, bucket_name, s3_file):
    s3 = boto3.client('s3', region_name=config["aws"]["region"])
    try:
        s3.upload_file(local_file, bucket_name, s3_file)
        logger.info(f"Uploaded: {local_file} → s3://{bucket_name}/{s3_file}")
    except Exception as e:
        logger.error(f"Error uploading {local_file}: {e}")

if __name__ == "__main__":
    collect_reddit()
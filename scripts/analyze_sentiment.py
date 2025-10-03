import json
import os
import sys
from transformers import pipeline
from datetime import datetime
# Add the project root directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Starting sentiment analysis...")

sentiment_analyzer = pipeline("sentiment-analysis")

INPUT_DIR = "data/processed"
OUTPUT_DIR = "data/processed"
TODAY = datetime.today().strftime('%Y-%m-%d')  # Reverted to dynamic date
def analyze_sentiment():
    for file in os.listdir(INPUT_DIR):
        if file.endswith(f"{TODAY}.json"):
            input_path = os.path.join(INPUT_DIR, file)
            logger.info(f"Processing {input_path}")
            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                for item in data:
                    text = item.get("summary", item.get("text", ""))
                    if text and len(text) > 0:
                        sentiment = sentiment_analyzer(text)[0]
                        item["sentiment"] = sentiment["label"]
                        item["sentiment_score"] = sentiment["score"]
                with open(input_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4)
                logger.info(f"Saved sentiment analysis to {input_path}")
            except Exception as e:
                logger.error(f"Error processing {input_path}: {e}")

if __name__ == "__main__":
    analyze_sentiment()
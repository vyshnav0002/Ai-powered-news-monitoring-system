import json
import os
import sys
from keybert import KeyBERT
from datetime import datetime

# Add the project root directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Starting topic extraction...")

kw_model = KeyBERT()

INPUT_DIR = "data/processed"
OUTPUT_DIR = "data/processed"
TODAY = datetime.today().strftime('%Y-%m-%d')  # Reverted to dynamic date
def extract_topics():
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
                        keywords = kw_model.extract_keywords(text, keyphrase_ngram_range=(1, 2), stop_words='english', top_n=5)
                        item["topics"] = [keyword[0] for keyword in keywords]
                with open(input_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4)
                logger.info(f"Saved topics to {input_path}")
            except Exception as e:
                logger.error(f"Error processing {input_path}: {e}")

if __name__ == "__main__":
    extract_topics()
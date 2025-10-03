import json
import os
import sys
from datetime import datetime
from transformers import pipeline, BartTokenizer
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Starting article summarization...")

# Load summarization model
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
tokenizer = BartTokenizer.from_pretrained("sshleifer/distilbart-cnn-12-6")

INPUT_DIR = "data/raw"
OUTPUT_DIR = "data/processed"
TODAY = datetime.today().strftime('%Y-%m-%d')

def summarize_articles():
    for filename in os.listdir(INPUT_DIR):
        if filename.endswith(f"{TODAY}.json"):
            input_path = os.path.join(INPUT_DIR, filename)
            output_path = os.path.join(OUTPUT_DIR, filename)

            try:
                logger.info(f"Processing {input_path}")
                with open(input_path, "r", encoding="utf-8") as f:
                    articles = json.load(f)

                summarized = []
                for item in articles:
                    if "summary" in item and item["summary"]:
                        summarized.append(item)
                        continue

                    # Use existing text if present, else construct from Reddit fields
                    text = item.get("text", "")
                    if not text and "title" in item and "selftext" in item:
                        text = f"{item['title'].strip()} {item['selftext'].strip()}"

                    # If text still invalid, skip
                    if not text or len(text.strip()) < 50:
                        summarized.append(item)
                        continue

                    try:
                        # Use input length to adapt max_length
                        tokenized = tokenizer(text, truncation=True, return_tensors="pt")
                        input_len = tokenized["input_ids"].shape[1]
                        max_len = min(150, max(30, input_len // 2))

                        summary = summarizer(text, max_length=max_len, min_length=30, do_sample=False)[0]["summary_text"]
                        item["summary"] = summary
                    except Exception as e:
                        logger.warning(f"Summarization failed: {e}")
                        item["summary"] = text[:200]  # fallback

                    summarized.append(item)

                # ✅ Final save (untouched)
                os.makedirs(OUTPUT_DIR, exist_ok=True)
                with open(output_path, "w", encoding="utf-8") as f:
                    json.dump(summarized, f, indent=4)

                logger.info(f"Saved summarized articles to {output_path}")

            except Exception as e:
                logger.error(f"Error processing {filename}: {e}")

if __name__ == "__main__":
    summarize_articles()

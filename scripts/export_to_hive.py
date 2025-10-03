import os
import sys
import json
import pandas as pd
from datetime import datetime

# Add project root for utils import
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.logger import get_logger

logger = get_logger(__name__)

def export_to_csv():
    today = datetime.today().strftime('%Y-%m-%d')
    input_path = f"data/processed/rss_articles_{today}.json"
    output_path = "data/combined_data.csv"

    if not os.path.exists(input_path):
        logger.error(f"❌ File not found: {input_path}")
        return

    try:
        with open(input_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        records = []
        for article in data:
            # Only process if it contains the required fields
            if "summary" not in article or "misinformation_label" not in article:
                continue

            record = {
                "id": article.get("id", ""),
                "text_clean": f"{article.get('title', '')} {article.get('summary', '')}",
                "sentiment_score": article.get("sentiment_score", 0.0),
                "misinformation_label": article.get("misinformation_label", -1)
            }

            topic_probs = article.get("topic_probs", [0.0] * 5)
            for i in range(5):
                record[f"topic_{i}"] = topic_probs[i] if i < len(topic_probs) else 0.0

            records.append(record)

        df = pd.DataFrame(records)
        os.makedirs("data", exist_ok=True)
        df.to_csv("data/combined_data.csv", index=False, header=False)


        logger.info(f"✅ Exported {len(df)} records to: {output_path}")

    except Exception as e:
        logger.error(f"❌ Failed to export to Hive CSV: {e}")

if __name__ == "__main__":
    export_to_csv()

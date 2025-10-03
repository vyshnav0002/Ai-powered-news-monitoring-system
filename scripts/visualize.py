import os
import sys ,json
from datetime import datetime
import matplotlib.pyplot as plt
from collections import Counter

# Add the project root directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.logger import get_logger

logger = get_logger(__name__)
logger.info("Starting visualization...")

INPUT_DIR = "data/processed"
TODAY = datetime.today().strftime('%Y-%m-%d')  # Reverted to dynamic date
def create_dashboard():
    logger.info(f"Scanning directory: {INPUT_DIR}")
    sentiments = []
    topics = []
    misinformation_labels = []

    for file in os.listdir(INPUT_DIR):
        if file.endswith(f"{TODAY}.json"):
            path = os.path.join(INPUT_DIR, file)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                for item in data:
                    if "sentiment" in item:
                        sentiments.append(item["sentiment"])
                    if "topics" in item and item["topics"]:
                        topics.extend(item["topics"])
                    if "misinformation_label" in item:
                        misinformation_labels.append(item["misinformation_label"])
            except Exception as e:
                logger.error(f"Error reading {path}: {e}")

    # Sentiment Distribution
    sentiment_counts = Counter(sentiments)
    sentiment_chart = {
        "type": "bar",
        "data": {
            "labels": list(sentiment_counts.keys()),
            "datasets": [{
                "label": "Sentiment Distribution",
                "data": list(sentiment_counts.values()),
                "backgroundColor": ["#36A2EB", "#FF6384", "#FFCE56"],
                "borderColor": ["#2C82C9", "#D0483F", "#D4A017"],
                "borderWidth": 1
            }]
        },
        "options": {
            "scales": {
                "y": {
                    "beginAtZero": True,
                    "title": {"display": True, "text": "Count"}
                },
                "x": {
                    "title": {"display": True, "text": "Sentiment"}
                }
            },
            "plugins": {
                "title": {"display": True, "text": "Sentiment Distribution"}
            }
        }
    }

    # Topic Distribution
    topic_counts = Counter(topics)
    top_topics = dict(sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5])
    topic_chart = {
        "type": "pie",
        "data": {
            "labels": list(top_topics.keys()),
            "datasets": [{
                "label": "Top Topics",
                "data": list(top_topics.values()),
                "backgroundColor": ["#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0", "#9966FF"],
                "borderColor": ["#D0483F", "#2C82C9", "#D4A017", "#3A9A9A", "#7A52CC"],
                "borderWidth": 1
            }]
        },
        "options": {
            "plugins": {
                "title": {"display": True, "text": "Top 5 Topics"}
            }
        }
    }

    # Misinformation Distribution
    misinformation_counts = Counter(misinformation_labels)
    misinformation_chart = {
        "type": "bar",
        "data": {
            "labels": list(misinformation_counts.keys()),
            "datasets": [{
                "label": "Misinformation Distribution",
                "data": list(misinformation_counts.values()),
                "backgroundColor": ["#FF6384", "#36A2EB"],
                "borderColor": ["#D0483F", "#2C82C9"],
                "borderWidth": 1
            }]
        },
        "options": {
            "scales": {
                "y": {
                    "beginAtZero": True,
                    "title": {"display": True, "text": "Count"}
                },
                "x": {
                    "title": {"display": True, "text": "Misinformation Label"}
                }
            },
            "plugins": {
                "title": {"display": True, "text": "Misinformation Distribution"}
            }
        }
    }

    # Save charts as images
    plt.figure(figsize=(15, 5))
    
    plt.subplot(1, 3, 1)
    plt.bar(sentiment_counts.keys(), sentiment_counts.values(), color=["#36A2EB", "#FF6384", "#FFCE56"])
    plt.title("Sentiment Distribution")
    plt.xlabel("Sentiment")
    plt.ylabel("Count")

    plt.subplot(1, 3, 2)
    plt.pie(top_topics.values(), labels=top_topics.keys(), colors=["#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0", "#9966FF"])
    plt.title("Top 5 Topics")

    plt.subplot(1, 3, 3)
    plt.bar(misinformation_counts.keys(), misinformation_counts.values(), color=["#FF6384", "#36A2EB"])
    plt.title("Misinformation Distribution")
    plt.xlabel("Label")
    plt.ylabel("Count")

    plt.tight_layout()
    output_file = f"dashboard_{datetime.now().date()}.png"
    plt.savefig(output_file)
    plt.close()
    logger.info(f"Saved dashboard to {output_file}")

if __name__ == "__main__":
    create_dashboard()
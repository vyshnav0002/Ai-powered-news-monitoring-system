import json
import os
import sys
from datetime import datetime
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.logger import get_logger

# ✅ Set up logger
logger = get_logger(__name__)
logger.info("Starting misinformation detection...")

# ✅ Model setup
MODEL_DIR = r"C:\Users\MOHAMMED HAMRAS\Desktop\Ai\models\misinfo_model_final"
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

# ✅ I/O config
INPUT_DIR = "data/processed"
OUTPUT_DIR = "data/processed"
TODAY = datetime.today().strftime('%Y-%m-%d')

def predict_label(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=384)
    with torch.no_grad():
        logits = model(**inputs).logits
        probs = torch.softmax(logits, dim=1).squeeze().tolist()
    return {
        "label": int(probs[1] > 0.408),  # 🔧 optimized threshold
        "confidence": round(probs[1], 3),
        "probabilities": probs
    }

def detect_misinformation():
    for file in os.listdir(INPUT_DIR):
        if file.endswith(f"{TODAY}.json"):
            input_path = os.path.join(INPUT_DIR, file)
            logger.info(f"Processing {input_path}")
            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                for item in data:
                    text = item.get("summary", item.get("text", ""))
                    if text:
                        result = predict_label(text)
                        item["misinformation_label"] = result["label"]
                        item["misinformation_score"] = result["confidence"]

                with open(input_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4)

                logger.info(f"✅ Saved predictions to {input_path}")
            except Exception as e:
                logger.error(f"❌ Error processing {input_path}: {e}")

if __name__ == "__main__":
    detect_misinformation()

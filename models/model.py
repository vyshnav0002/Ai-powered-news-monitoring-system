from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np

# ✅ Load local model and tokenizer
model_path = "./misinfo_model_final"  # Adjust if needed

tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
model = AutoModelForSequenceClassification.from_pretrained(model_path, local_files_only=True)
model.eval()

# ✅ Prediction function
def predict(text, threshold=0.5):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True, max_length=384)
    with torch.no_grad():
        outputs = model(**inputs)
        probs = torch.softmax(outputs.logits, dim=1)[0].numpy()
        label = int(probs[1] > threshold)
        return {
            "label": label,
            "confidence": round(probs[label], 3),
            "probabilities": probs
        }

# ✅ Example usage
print(predict("Vaccines contain microchips."))

import os
import pandas as pd
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from torch.optim import AdamW
from transformers import RobertaTokenizerFast, RobertaForSequenceClassification, get_scheduler
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt
from tqdm.auto import tqdm

# Load dataset
df = pd.read_csv("../data/LIAR_dataset.csv")  # Adjust path if needed
df = df[["statement", "label"]].dropna()

# Encode labels to integers
label_encoder = LabelEncoder()
df["label_encoded"] = label_encoder.fit_transform(df["label"])

# Initialize tokenizer
tokenizer = RobertaTokenizerFast.from_pretrained("distilroberta-base")

# Tokenize all statements
encoded = tokenizer(
    df["statement"].tolist(),
    truncation=True,
    padding=True,
    max_length=128,
    return_tensors="pt"
)

input_ids = encoded["input_ids"]
attention_mask = encoded["attention_mask"]
labels = torch.tensor(df["label_encoded"].values)

# Split indices for train/val/test maintaining label stratification
train_idx, temp_idx = train_test_split(np.arange(len(labels)), test_size=0.3, stratify=labels.numpy(), random_state=42)
val_idx, test_idx = train_test_split(temp_idx, test_size=0.5, stratify=labels[temp_idx].numpy(), random_state=42)

# Dataset class for convenience
class TextDataset(Dataset):
    def __init__(self, input_ids, attention_mask, labels):
        self.input_ids = input_ids
        self.attention_mask = attention_mask
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return {
            "input_ids": self.input_ids[idx],
            "attention_mask": self.attention_mask[idx],
            "labels": self.labels[idx]
        }

# Create datasets and dataloaders
train_dataset = TextDataset(input_ids[train_idx], attention_mask[train_idx], labels[train_idx])
val_dataset = TextDataset(input_ids[val_idx], attention_mask[val_idx], labels[val_idx])
test_dataset = TextDataset(input_ids[test_idx], attention_mask[test_idx], labels[test_idx])

train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=16)
test_loader = DataLoader(test_dataset, batch_size=16)

# Initialize model for sequence classification
num_labels = len(label_encoder.classes_)
model = RobertaForSequenceClassification.from_pretrained("distilroberta-base", num_labels=num_labels)

# Setup device (GPU if available)
device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
model.to(device)

# Optimizer and learning rate scheduler
optimizer = AdamW(model.parameters(), lr=5e-5)
num_epochs = 3
num_training_steps = num_epochs * len(train_loader)
lr_scheduler = get_scheduler(
    "linear",
    optimizer=optimizer,
    num_warmup_steps=0,
    num_training_steps=num_training_steps
)

# Training loop
train_losses = []
val_accuracies = []

for epoch in range(num_epochs):
    print(f"Epoch {epoch + 1}/{num_epochs}")
    model.train()
    train_loss = 0
    loop = tqdm(train_loader, leave=True)

    for batch in loop:
        optimizer.zero_grad()

        input_ids_batch = batch["input_ids"].to(device)
        attention_mask_batch = batch["attention_mask"].to(device)
        labels_batch = batch["labels"].to(device)

        outputs = model(input_ids=input_ids_batch, attention_mask=attention_mask_batch, labels=labels_batch)
        loss = outputs.loss
        loss.backward()
        optimizer.step()
        lr_scheduler.step()

        train_loss += loss.item()
        loop.set_description(f"Training Loss: {loss.item():.4f}")

    avg_train_loss = train_loss / len(train_loader)
    train_losses.append(avg_train_loss)
    print(f"Average Training Loss: {avg_train_loss:.4f}")

    # Validation loop
    model.eval()
    val_preds = []
    val_labels = []

    with torch.no_grad():
        for batch in val_loader:
            input_ids_batch = batch["input_ids"].to(device)
            attention_mask_batch = batch["attention_mask"].to(device)
            labels_batch = batch["labels"].to(device)

            outputs = model(input_ids=input_ids_batch, attention_mask=attention_mask_batch)
            preds = torch.argmax(outputs.logits, dim=-1)

            val_preds.extend(preds.cpu().numpy())
            val_labels.extend(labels_batch.cpu().numpy())

    val_acc = accuracy_score(val_labels, val_preds)
    val_accuracies.append(val_acc)
    print(f"Validation Accuracy: {val_acc:.4f}")

# Plot training loss and validation accuracy
plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
plt.plot(range(1, num_epochs + 1), train_losses, marker='o', color='blue')
plt.title("Training Loss per Epoch")
plt.xlabel("Epoch")
plt.ylabel("Loss")

plt.subplot(1, 2, 2)
plt.plot(range(1, num_epochs + 1), val_accuracies, marker='o', color='green')
plt.title("Validation Accuracy per Epoch")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")

plt.tight_layout()
plt.show()

# Test evaluation
model.eval()
test_preds = []
test_labels = []

with torch.no_grad():
    for batch in test_loader:
        input_ids_batch = batch["input_ids"].to(device)
        attention_mask_batch = batch["attention_mask"].to(device)
        labels_batch = batch["labels"].to(device)

        outputs = model(input_ids=input_ids_batch, attention_mask=attention_mask_batch)
        preds = torch.argmax(outputs.logits, dim=-1)

        test_preds.extend(preds.cpu().numpy())
        test_labels.extend(labels_batch.cpu().numpy())

test_acc = accuracy_score(test_labels, test_preds)
print(f"Test Accuracy: {test_acc:.4f}")

# Confusion matrix plot
cm = confusion_matrix(test_labels, test_preds)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=label_encoder.classes_)
disp.plot(cmap=plt.cm.Blues)
plt.title("Confusion Matrix on Test Set")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Save model and tokenizer
output_dir = "../saved_model/"
os.makedirs(output_dir, exist_ok=True)  # Create directory if not exists

model.save_pretrained(output_dir)
tokenizer.save_pretrained(output_dir)

print(f"Model and tokenizer saved to {output_dir}")

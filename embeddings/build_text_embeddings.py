import pandas as pd
import numpy as np
import torch
import pickle
import faiss
from transformers import CLIPProcessor, CLIPModel
from pathlib import Path

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "usda_foods.xlsx"

print("🔥 RUNNING FILE:", __file__)
print("📂 DATA_PATH:", DATA_PATH)
print("📂 EXISTS:", DATA_PATH.exists())

# -----------------------------
# Device
# -----------------------------
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# -----------------------------
# Load CLIP
# -----------------------------
model_name = "openai/clip-vit-base-patch32"

model = CLIPModel.from_pretrained(model_name).to(DEVICE)
processor = CLIPProcessor.from_pretrained(model_name)

# -----------------------------
# Load data
# -----------------------------
df = pd.read_excel(DATA_PATH, header=1)

# clean column names
df.columns = df.columns.str.strip()

texts = df['Main food description'].fillna("").astype(str).tolist()

print("Total texts:", len(texts))

# -----------------------------
# Create embeddings
# -----------------------------
embeddings = []
BATCH_SIZE = 32

for i in range(0, len(texts), BATCH_SIZE):
    batch = texts[i:i+BATCH_SIZE]

    inputs = processor(
        text=batch,
        padding=True,
        truncation=True,
        return_tensors="pt"
    ).to(DEVICE)

    with torch.no_grad():
        # 🔥 MANUAL CLIP TEXT EMBEDDING (FINAL FIX)
        outputs = model.text_model(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"]
        )

        pooled_output = outputs.pooler_output

        # project to CLIP embedding space
        text_features = model.text_projection(pooled_output)

    # normalize for cosine similarity
    text_features = text_features / text_features.norm(dim=-1, keepdim=True)

    embeddings.append(text_features.cpu().numpy())

# -----------------------------
# Stack + normalize (extra safety)
# -----------------------------
embeddings = np.vstack(embeddings).astype("float32")
faiss.normalize_L2(embeddings)

print("Embedding shape:", embeddings.shape)

# -----------------------------
# Save embeddings
# -----------------------------
np.save(BASE_DIR / "data" / "usda_embeddings.npy", embeddings)

metadata = df[['Food code', 'Main food description']].to_dict(orient="records")

with open(BASE_DIR / "data" / "usda_metadata.pkl", "wb") as f:
    pickle.dump(metadata, f)

print("✅ Text Embeddings created successfully!")
import faiss
import pickle
import numpy as np
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

index = faiss.read_index(os.path.join(BASE_DIR, "../data/usda_faiss.index"))

with open(os.path.join(BASE_DIR, "../data/usda_metadata.pkl"), "rb") as f:
    metadata = pickle.load(f)


def search_food(image_embeddings, top_k=5):
    if image_embeddings.ndim == 1:
        image_embeddings = image_embeddings.reshape(1, -1)

    # safety normalization
    faiss.normalize_L2(image_embeddings)

    distances, indices = index.search(image_embeddings, top_k)

    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx == -1:
            continue

        results.append({
            "Food code": metadata[idx]['Food code'],
            "Main food description": metadata[idx]['Main food description'],
            "score": float(dist)
        })

    return results
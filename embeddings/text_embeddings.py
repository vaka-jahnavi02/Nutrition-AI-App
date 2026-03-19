import torch
import numpy as np
from transformers import CLIPModel,CLIPProcessor

DEVICE="cuda" if torch.cuda.is_available() else "cpu"

model= CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(DEVICE)
processor= CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

def embed_text(text:str)->np.ndarray:
    inputs=processor(
        text=[text],
        return_tensors="pt",
        padding=True
    ).to(DEVICE)

    with torch.no_grad():
        outputs = model.text_model(
            input_ids=inputs["input_ids"],
            attention_mask=inputs["attention_mask"]
    )

        pooled_output = outputs.pooler_output
        text_features = model.text_projection(pooled_output)

    text_features=text_features/text_features.norm(dim=-1,keepdim=True)
    return text_features.cpu().numpy().astype("float32")

print("USING get_text_features ✅")

import torch
import numpy as np
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import io

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

model_name = "openai/clip-vit-base-patch32"

model = CLIPModel.from_pretrained(model_name).to(DEVICE)
processor = CLIPProcessor.from_pretrained(model_name)


def embed_image(image_input):
    print("✅ NEW EMBED FUNCTION RUNNING")  # DEBUG

    if image_input is None:
        return None

    # handle input types
    if isinstance(image_input, Image.Image):
        image = image_input.convert("RGB")
    elif isinstance(image_input, (bytes, bytearray)):
        image = Image.open(io.BytesIO(image_input)).convert("RGB")
    elif isinstance(image_input, str):
        image = Image.open(image_input).convert("RGB")
    else:
        raise ValueError(f"unsupported image type: {type(image_input)}")

    inputs = processor(images=image, return_tensors="pt").to(DEVICE)

    with torch.no_grad():
        outputs = model.vision_model(
            pixel_values=inputs["pixel_values"]
    )

        pooled_output = outputs.pooler_output

    # project to CLIP embedding space
        image_features = model.visual_projection(pooled_output)

    # normalize
    image_features = image_features / image_features.norm(dim=-1, keepdim=True)

    return image_features.cpu().numpy().astype("float32")

print("USING get_image_features ✅")
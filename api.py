from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
import uuid

from pipeline import analyze_image_pipeline

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATE_STORE = {}


@app.get("/")
def home():
    return {"message": "API is running"}


@app.post("/analyze-image")
async def analyze_image(
    file: UploadFile | None = File(None),
    text: str | None = Form(None)
):
    # ✅ validation
    if not file and not text:
        return {
            "status": "error",
            "message": "Provide either image or text"
        }

    image_bytes = await file.read() if file else None

    try:
        result = analyze_image_pipeline(image=image_bytes, text=text)
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

    # ✅ safe access
    if result.get("status") == "need_confirmation":
        state_id = str(uuid.uuid4())
        STATE_STORE[state_id] = result

        return {
            "status": "need_confirmation",
            "state_id": state_id,
            "options": result["options"]
        }

    return result


@app.post("/confirm-food")
def confirm_food(payload: dict):
    state_id = payload.get("state_id")
    chosen_food = payload.get("food")

    if state_id not in STATE_STORE:
        return {
            "status": "error",
            "message": "Invalid state_id"
        }

    state = STATE_STORE.pop(state_id)

    selected = next(
        (c for c in state["candidates"]
         if c["Main food description"] == chosen_food),
        None
    )

    if not selected:
        return {
            "status": "error",
            "message": "Invalid food selection"
        }

    from usda.fetch_nutrition_excel import fetch_usda_nutrition_from_excel
    from llm.mistral import explain_nutrition_with_recipes

    nutrition = fetch_usda_nutrition_from_excel(selected["Food code"])
    explanation = explain_nutrition_with_recipes(
        food=selected,
        nutrition=nutrition
    )

    return {
        "status": "done",
        "food": selected["Main food description"],
        "nutrition": nutrition,
        "explanation": explanation
    }
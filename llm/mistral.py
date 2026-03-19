from langchain_mistralai.chat_models import ChatMistralAI
import os
from dotenv import load_dotenv

load_dotenv()

llm= ChatMistralAI(api_key=os.getenv("MISTRAL_API_KEY"),temperature=0.3)

def explain_nutrition_with_recipes(food:str,nutrition:dict)->str:
    """
    Uses Mistral to explain nutrition and suggest recipe ideas
    """
    prompt=f"""
       You are a nutrition assistant.

       Food:{food}
       Nutrition per serving:
        calories: {nutrition.get('calories')}
        Protein:{nutrition.get('protein')}
        carbs:{nutrition.get('carbs')}
        Fat:{nutrition.get('fat')}

       Tasks:
       1. Explain this nutrition in simple, non-medical language
       2. Suggest 2 healthy recipe or preparation ideas
       3. Do not calculate or modify nutrition numbers
       4. keep it consise (4-6 lines).
"""
    return llm.invoke(prompt).content

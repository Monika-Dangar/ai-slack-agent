# agent/gemini_client.py

import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# JSON model for decision making
json_model = genai.GenerativeModel(
    # "gemini-2.0-flash-exp",
    "gemini-2.5-flash",
    generation_config={
        "response_mime_type": "application/json"
    }
)

# Text model for content generation
text_model = genai.GenerativeModel("gemini-2.5-flash")


async def call_gemini(prompt: str, json_mode: bool = False):
    """
    Calls the Gemini API.
    
    Args:
        prompt: The prompt to send
        json_mode: If True, returns JSON. If False, returns plain text.
    """
    print(f"Calling Gemini (json_mode={json_mode}) with prompt: {prompt[:100]}...")

    try:
        model = json_model if json_mode else text_model
        
        response = model.generate_content(
            [
                {
                    "role": "user",
                    "parts": [{"text": prompt}]
                }
            ]
        )

        result = response.text.strip()
        print(f"Gemini response: {result[:200]}...")
        return result

    except Exception as e:
        print(f"Gemini API Error: {e}")
        return ""
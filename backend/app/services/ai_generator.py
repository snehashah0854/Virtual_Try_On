import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
import base64
import io

# Load environment variables from .env file
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

def generate_try_on_image(person_img: Image.Image, cloth_img: Image.Image, cloth_desc: str):
    """
    Calls the Google Gemini API to generate the virtual try-on result.
    """
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY not found in environment variables")

    client = genai.Client(api_key=API_KEY)
    
    # Construct a specific prompt for the VTON task
    prompt = (
        f"A photorealistic image of the person in the first image wearing the {cloth_desc} "
        "shown in the second image. Maintain the person's pose, face, and body shape exactly. "
        "Replace their current outfit with the new clothing item. "
        "Ensure the lighting and shadows match naturally. "
        "Output ONLY the resulting image."
    )

    try:
        response = client.models.generate_content(
            model="gemini-3-pro-image-preview", # Check latest model availability
            contents=[
                prompt,
                person_img,
                cloth_img
            ]
        )
        
        # NOTE: The exact response structure depends on the model's output format.
        # This assumes the API returns a generated image in the candidate parts.
        # We will need to verify this during integration testing.
        return response
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        raise e
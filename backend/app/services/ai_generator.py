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

def generate_try_on_image(person_img: Image.Image, cloth_img: Image.Image, cloth_desc: str) -> Image.Image:
    """
    Calls the Google Gemini API to generate the virtual try-on result.
    Returns: PIL Image object of the generated result.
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
        
        # EXTRACT IMAGE LOGIC
        # We look for inline image data in the response parts
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    # Convert raw bytes back to a PIL Image
                    image_data = base64.b64decode(part.inline_data.data)
                    return Image.open(io.BytesIO(image_data))
        
        # If we got here, no image was found
        print("No image found in response. Raw text:", response.text)
        return None
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        # Return None so the app doesn't crash, but logs the error
        return None
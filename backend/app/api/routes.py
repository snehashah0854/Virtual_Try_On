from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.schemas import TryOnResponse

# Create a router instance. 
# Think of this as a "mini-app" that only handles specific requests.
router = APIRouter()

@router.post("/generate", response_model=TryOnResponse)
async def generate_try_on(
    person_image: UploadFile = File(...),  # "..." means required
    cloth_image: UploadFile = File(...),
    cloth_desc: str = Form(...)            # Text description matches our earlier logic
):
    """
    Receives the user's photo and the cloth image.
    Currently a PLACEHOLDER that just validates inputs.
    """
    
    # 1. VALIDATION LAYER
    # Check if files are actually images
    if person_image.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Invalid person image format. Use JPEG or PNG.")
    
    if cloth_image.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Invalid cloth image format. Use JPEG or PNG.")

    # 2. LOGIC LAYER 
    
    print(f"Received request: {person_image.filename} trying on {cloth_image.filename}")

    # 3. RESPONSE LAYER
    return TryOnResponse(
        message="Inputs received successfully. AI processing not yet connected.",
        image_url=None
    )
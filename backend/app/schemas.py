from pydantic import BaseModel
from typing import Optional

# This defines the "Shape" of the data we send back to the frontend.
class TryOnResponse(BaseModel):
    image_url: Optional[str] = None  # The URL/Base64 of the generated image
    error: Optional[str] = None      # An error message, if any
    message: str                     # A success/failure message

    class Config:
        # This tells Pydantic to be flexible with data types
        from_attributes = True
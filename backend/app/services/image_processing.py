import logging
from rembg import remove
from PIL import Image
from io import BytesIO
from typing import Optional, Union
import asyncio
from concurrent.futures import ThreadPoolExecutor

logger = logging.getLogger(__name__)

# a module-level executor and semaphore to limit concurrency
#Add resource / concurrency limits : a simple semaphore to limit concurrent rembg calls.
_executor = ThreadPoolExecutor(max_workers=4)
_semaphore = asyncio.Semaphore(4)  # tune to CPU/memory

class BackgroundRemovalError(RuntimeError):
    pass

def _to_pil(image: Union[bytes, str, Image.Image]) -> Image.Image:
    if isinstance(image, Image.Image):
        return image
    if isinstance(image, bytes):
        return Image.open(BytesIO(image))
    if isinstance(image, str):
        # treat as file path
        return Image.open(image)
    raise TypeError("image must be a PIL.Image, bytes, or file path string")

def remove_background_sync(image: Union[bytes, str, Image.Image], ensure_alpha: bool = True) -> Image.Image:
    """
    Synchronous background removal. Returns a PIL.Image with transparency (RGBA) by default.
    Raises BackgroundRemovalError on failure.
    """
    pil = _to_pil(image)
    try:
        out = remove(pil)  # rembg accepts PIL images
        if ensure_alpha and out.mode != "RGBA":
            out = out.convert("RGBA")
        return out
    except Exception as exc:
        logger.exception("remove_background failed")
        raise BackgroundRemovalError(str(exc)) from exc

async def remove_background(image: Union[bytes, str, Image.Image], ensure_alpha: bool = True) -> Image.Image:
    """
    Async wrapper safe to call from FastAPI endpoints.
    Runs the CPU-bound removal in a threadpool and limits concurrency with a semaphore.
    """
    async with _semaphore:
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(_executor, remove_background_sync, image, ensure_alpha)
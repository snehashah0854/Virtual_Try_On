import requests
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO

def load_image_from_web(url: str) -> Image.Image:
    """
    Downloads an image from a URL and converts it to a PIL Image object.
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status() # Raise error if status is 404 or 500
        return Image.open(BytesIO(response.content))
    except Exception as e:
        print(f"Error downloading image: {e}")
        return None

def scrape_product_image(url: str) -> Image.Image:
    """
    Scrapes the provided e-commerce URL to find the main product image.
    Strategy: 
    1. Look for Open Graph (og:image) meta tags (Standard for social sharing).
    2. Fallback to finding the largest image on the page.
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Strategy 1: Open Graph Image (Most reliable)
        #First, it looks for an "Open Graph" meta tag named og:image. Many product pages include a meta tag like <meta property="og:image" content="https://..."> — that usually points to the main image. If found, it downloads that image using load_image_from_web.

        og_image = soup.find("meta", property="og:image")
        if og_image and og_image.get("content"):
            return load_image_from_web(og_image["content"])
            
        # Strategy 2: Largest Image Fallback
        #If there is no og:image, it looks at all <img> tags on the page and picks the first reasonable-looking image URL it finds. It skips images with 'svg', 'logo', or 'icon' in their URL to avoid small site graphics.
        images = soup.find_all('img')
        best_img_url = None
        
        for img in images:
            img_url = img.get('src')
            if not img_url: 
                continue
            
            # Simple heuristic: ignore SVGs and small icons
            if 'svg' in img_url or 'logo' in img_url or 'icon' in img_url:
                continue
                
            if img_url.startswith('http'):
                # In a real app, we might check image dimensions here
                best_img_url = img_url
                break 
        
        if best_img_url:
            return load_image_from_web(best_img_url)
            
        return None

    except Exception as e:
        print(f"Scraping failed: {e}")
        return None
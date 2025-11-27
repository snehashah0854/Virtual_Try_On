import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from PIL import Image
from io import BytesIO
import requests
from urllib.parse import urljoin

def setup_driver():
    """
    Configures a 'Headless' Chrome browser.
    Headless means it runs in the background without a UI window.
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run without GUI
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # We fake a real user agent so Amazon thinks we are a human on a Mac
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36")

    # This automatically downloads the correct driver for your Chrome version
    service = Service(ChromeDriverManager().install())
    
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def load_image_from_web(url: str) -> Image.Image:
    """
    Downloads an image from a URL and converts it to a PIL Image object.
    (Same helper as before)
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return Image.open(BytesIO(response.content))
    except Exception as e:
        print(f"Error downloading image from {url}: {e}")
        return None

def scrape_product_image(url: str) -> Image.Image:
    """
    Uses Selenium to fully render the page (triggering lazy loads)
    before handing off to BeautifulSoup to find the image.
    """
    print(f"🚀 Launching Headless Chrome for: {url}")
    driver = None
    
    try:
        driver = setup_driver()
        driver.get(url)
        
        # --- THE MAGIC TRICK: SCROLLING ---
        # We simulate a user scrolling down to trigger "Lazy Loading" images
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
        time.sleep(2) # Wait for half-scroll load
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2) # Wait for full-scroll load
        
        # Now the DOM (HTML) is fully populated with real image URLs
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # --- Strategy: Filter for Large Images ---
        candidates = []
        img_tags = soup.find_all('img')
        
        for img in img_tags:
            # Selenium usually resolves 'src' to the full URL, but we check 'src' first now
            # because the browser has already done the "swapping" of lazy load attributes.
            img_url = img.get('src')
            
            if not img_url:
                continue

            # Resolve relative URLs just in case
            img_url = urljoin(url, img_url)
            
            # Filter out junk
            lower = img_url.lower()
            if any(x in lower for x in ['svg', 'logo', 'icon', 'transparent', 'blank', 'gif', 'play-button']):
                continue
                
            candidates.append(img_url)

        # Remove duplicates
        candidates = list(set(candidates))
        print(f"Found {len(candidates)} images. Checking sizes...")

        best_image = None
        max_area = 0
        
        # Check top candidates
        for img_url in candidates:
            # Optimization: Skip URLs that look small in the string (e.g. "thumbnail")
            if "thumb" in img_url.lower():
                continue
                
            img = load_image_from_web(img_url)
            if img:
                area = img.width * img.height
                # Must be reasonably big (e.g., > 300x300)
                if area > 90000: 
                    if area > max_area:
                        max_area = area
                        best_image = img
                        # print(f"  New best: {img.width}x{img.height}")
                        
                        # Optimization: If we find a 1000px+ image, stop searching. It's probably the one.
                        if img.width > 800:
                            break

        if best_image:
            print(f"✅ Success! Found image: {best_image.width}x{best_image.height}")
            return best_image
            
        print("❌ No suitable product image found.")
        return None

    except Exception as e:
        print(f"Selenium Error: {e}")
        return None
    finally:
        # CRITICAL: Always close the browser, or your RAM will explode with zombie Chrome processes
        if driver:
            driver.quit()
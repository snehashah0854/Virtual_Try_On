from app.services import ai_generator, image_processing, scraping
from PIL import Image  # Import Image directly
import onnxruntime as ort

url = "https://www.amazon.in/KOTTY-Womens-Printed-Oversized-T-Shirts/dp/B0CJR4FYJC/ref=sr_1_13?sr=8-13&psc=1"

print("1. Scraping...")
product_img = scraping.scrape_product_image(url)

if product_img:
    product_img.save("scraped_product_image.png")
    print("   - Product saved.")

    print("2. Preprocessing...")
    processed_img = image_processing.remove_background_sync(product_img)
    processed_img.save("processed_product_image.png")
    print("   - Background removed.")

    if processed_img:
        cloth_description = "A body con black floral party dress."
        
        # FIX: Use Image.open directly. 
        # Make sure 'black_dress_photo.jpg' is in the SAME folder where you run the script
        print("3. Loading Person Image...")
        try:
            person_img = Image.open("black_dress_photo.jpg")
            
            print("4. Generating AI Try-On...")
            # The service now returns a PIL Image object, NOT a response object with .image_url
            result_img = ai_generator.generate_try_on_image(person_img, processed_img, cloth_description)
            
            if result_img:
                result_img.save("final_try_on_result.png")
                print("SUCCESS: Image generated and saved as 'final_try_on_result.png'")
            else:
                print("FAILURE: AI did not return an image.")
                
        except FileNotFoundError:
            print("ERROR: Could not find 'black_dress_photo.jpg'. Please make sure the file exists.")
else:
    print("Failed to scrape the product image.")
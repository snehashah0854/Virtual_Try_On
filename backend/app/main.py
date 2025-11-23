from fastapi import FastAPI
from app.api.routes import router as api_router # Import and include API routes from the routes module

# Initialize the app
app = FastAPI(
    title="Virtual Try-On AI",
    version="1.0.0",
    description="A professional AI backend for Virtual Try-On applications"
)

# A simple "Health Check" route
# Industry Standard: Always have a /health or /ping endpoint so monitoring tools know your app is alive.
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "virtual-try-on-api"}

app.include_router(api_router, prefix="/api/v1")  # Versioning the API is
# an industry best practice for future-proofing your application.
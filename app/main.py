from fastapi import FastAPI

from app.api.health import router as health_router


app = FastAPI(
    title="Image Relevance & Auto-Tagging",
    description="AI-powered image understanding and semantic content matching service.",
    version="0.1.0",
)


app.include_router(health_router)


@app.get("/")
def root():
    return {
        "message": "Image Relevance & Auto-Tagging API"
    }
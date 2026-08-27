from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.images import router as images_router
from app.api.posts import router as posts_router
from app.api.suggestions import router as suggestions_router
from app.api.reports import router as reports_router

app = FastAPI(
    title="Image Relevance & Auto-Tagging",
    description=(
        "AI-powered image understanding and "
        "semantic content matching service."
    ),
    version="0.1.0",
)


app.include_router(health_router)
app.include_router(images_router)
app.include_router(posts_router)
app.include_router(suggestions_router)
app.include_router(reports_router)

@app.get("/")
def root():
    return {
        "message": "Image Relevance & Auto-Tagging API"
    }
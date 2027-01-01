
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.health import router as health_router
from app.api import suggestions


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered canvas design suggestions and refinement API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    # allow_origins=settings.cors_origins_list,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(
    suggestions.router,
    prefix="/api/v1",
    tags=["Design Suggestions"],
)


@app.get("/")
async def root():
    return {
        "message": "Canvas AI Design Assistant API is running"
    }

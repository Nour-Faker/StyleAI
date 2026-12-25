"""StyleAI API entry point."""

import logging
import threading
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.ai.tagger import TaggerUnavailable, fashion_tagger
from app.api.routes import chat, profile, recommendations, wardrobe
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)
settings = get_settings()


def _warm_up_tagger() -> None:
    try:
        fashion_tagger.load()
    except TaggerUnavailable as error:
        logger.warning("FashionCLIP not loaded, will retry on the first upload: %s", error)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # In the background, so the rest of the API is available right away
    threading.Thread(target=_warm_up_tagger, daemon=True).start()
    yield


app = FastAPI(
    title="StyleAI",
    description="Your wardrobe, today's weather, one outfit.",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(recommendations.router)
app.include_router(wardrobe.router)
app.include_router(chat.router)
app.include_router(profile.router)

Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "tagger_loaded": fashion_tagger.loaded}

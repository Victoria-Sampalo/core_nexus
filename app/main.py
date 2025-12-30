from fastapi import FastAPI
from app.api.v1.routes.feed import router as feed_router

app = FastAPI(title="Belboon Nexus API", version="1.0.0")
app.include_router(feed_router, prefix="/apexiti/v1")

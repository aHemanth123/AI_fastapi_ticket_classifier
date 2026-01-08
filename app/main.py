from fastapi import FastAPI

from app.core.database import engine, Base
from app.models import ticket  # noqa: F401
from app.api.tickets import router as ticket_router

app = FastAPI(
    title="AI Customer Support Ticket Classifier",
    version="1.0.0",
)


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


app.include_router(ticket_router)


@app.get("/")
async def root():
    return {"message": "Ticket Classifier API is running"}

from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.routers import incidents, services


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="OnCall Incident API", version="0.1.0", lifespan=lifespan)
app.include_router(services.router)
app.include_router(incidents.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "oncall-api"}
"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    init_db()
    yield


app = FastAPI(
    title="Optimal Honeypot Placement API",
    description="Bio-inspired cybersecurity optimization using Genetic Algorithms and CICIDS2017 ML classification.",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
from app.api.routes.topology import router as topology_router
from app.api.routes.ids_model import router as ids_model_router
from app.api.routes.attack_sim import router as attack_sim_router
from app.api.routes.optimize import router as optimize_router
from app.api.routes.baselines import router as baselines_router
from app.api.routes.experiments import router as experiments_router

app.include_router(topology_router)
app.include_router(ids_model_router)
app.include_router(attack_sim_router)
app.include_router(optimize_router)
app.include_router(baselines_router)
app.include_router(experiments_router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "honeypot-placement-api",
        "version": "1.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)

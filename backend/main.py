"""FastAPI application entry point for the Multi-Agent Research System."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from models.schemas import HealthResponse
from routes.research import router as research_router

app = FastAPI(
    title="Multi-Agent Research System",
    description="Autonomous research system powered by LangGraph + Gemini",
    version="1.0.0",
)

# CORS — allow the React frontend (Vite dev server on 5173)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routes
app.include_router(research_router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint — also reports missing API keys."""
    missing = settings.validate()
    return HealthResponse(
        status="ok" if not missing else "degraded",
        missing_keys=missing,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

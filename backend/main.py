"""
FitPro FastAPI Application Entry Point
"""
import os

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.database import create_tables
from backend.routers import (
    admin,
    appointments,
    auth,
    coaches,
    evaluations,
    meal_plans,
    progress,
    routines,
    users,
    chat,
)

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------

app = FastAPI(
    title="FitPro API",
    description="Backend profesional para la plataforma SaaS de fitness FitPro.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# ---------------------------------------------------------------------------
# CORS — permitir todos los orígenes en desarrollo
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(coaches.router, prefix="/api")
app.include_router(evaluations.router, prefix="/api")
app.include_router(routines.router, prefix="/api")
app.include_router(meal_plans.router, prefix="/api")
app.include_router(appointments.router, prefix="/api")
app.include_router(progress.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(chat.router, prefix="/api")

# ---------------------------------------------------------------------------
# Static files (frontend)
# ---------------------------------------------------------------------------

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

if os.path.isdir(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ---------------------------------------------------------------------------
# Root and health endpoints
# ---------------------------------------------------------------------------

@app.get("/health", tags=["Sistema"])
def health_check():
    """Endpoint de verificación de salud del sistema."""
    return {
        "status": "ok",
        "message": "FitPro API está funcionando correctamente.",
        "version": "1.0.0",
    }


@app.get("/", include_in_schema=False)
def root(request: Request):
    """Sirve el frontend index.html o retorna información de la API."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    return JSONResponse(
        content={
            "message": "Bienvenido a FitPro API",
            "docs": "/api/docs",
            "health": "/health",
            "version": "1.0.0",
        }
    )


@app.get("/{full_path:path}", include_in_schema=False)
def catch_all(full_path: str):
    """Redirige todas las rutas desconocidas al index.html del frontend (SPA support)."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.isfile(index_path):
        return FileResponse(index_path)
    return JSONResponse(
        status_code=404,
        content={"detail": f"Ruta '{full_path}' no encontrada."},
    )


# ---------------------------------------------------------------------------
# Startup event
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def startup_event():
    """Crea las tablas de la base de datos y ejecuta el seed inicial al arrancar."""
    create_tables()
    try:
        from backend.seed import run_seed
        run_seed()
    except Exception as e:
        print(f"[SEED] Advertencia durante el seed inicial: {e}")

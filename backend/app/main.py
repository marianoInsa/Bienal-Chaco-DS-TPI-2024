from contextlib import asynccontextmanager
from os import getenv

from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi_pagination import add_pagination
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config.db import get_db
from app.config.migrations import apply_migrations
from app.routes.authorsRoutes import author
from app.routes.authRoutes import auth
from app.routes.contactsRoutes import contact
from app.routes.eventsRoutes import events
from app.routes.imagenesRoutes import router as imagenes_router
from app.routes.obrasRoutes import obras
from app.routes.tokenQRRoutes import token
from app.routes.usersRoutes import user
from app.routes.votosRoutes import votos
from app.seeds.seedAll import seed_all
from app.utils.tags import tags

load_dotenv()

DEFAULT_CORS_ORIGINS = [
    "http://localhost",
    "http://localhost:3000",
    "http://localhost:3010",
    "http://localhost:8080",
    "http://127.0.0.1:3010",
]


def _parse_cors_origins(raw: str | None) -> list[str]:
    if not raw:
        return DEFAULT_CORS_ORIGINS
    parsed = [origin.strip() for origin in raw.split(",") if origin.strip()]
    return parsed or DEFAULT_CORS_ORIGINS


def _env_bool(name: str, default: bool) -> bool:
    raw = getenv(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _should_run_startup_task(env_var: str) -> bool:
    default = getenv("APP_ENV", "development").strip().lower() != "production"
    return _env_bool(env_var, default)


origins = _parse_cors_origins(getenv("CORS_ORIGINS"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    if _should_run_startup_task("RUN_MIGRATIONS"):
        apply_migrations()
    if _should_run_startup_task("RUN_SEEDS"):
        seed_all()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="DESARROLLO DE SOFTWARE G-10",
    description="TPI Bienal Chaco",
    openapi_tags=tags,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "connected"}
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "db": "disconnected"},
        )


app.include_router(user)
app.include_router(author)
app.include_router(contact)
app.include_router(auth)
app.include_router(obras)
app.include_router(events)
app.include_router(votos)
app.include_router(imagenes_router)
app.include_router(token)
add_pagination(app)

from contextlib import asynccontextmanager
from os import getenv
import time

from dotenv import load_dotenv
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi_pagination import add_pagination
from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.config.db import engine, get_db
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


def _validate_secrets() -> None:
    missing = [
        name
        for name in ("SECRET_KEY", "SECRET_KEY_QR", "ALGORITHM")
        if not (getenv(name) or "").strip()
    ]
    if missing:
        raise RuntimeError(
            "Faltan variables de seguridad: "
            + ", ".join(missing)
            + ". Configuralas en el entorno o en backend/.env."
        )


def _wait_for_db(db_engine: Engine = engine, attempts: int = 30, delay: float = 2.0) -> None:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            with db_engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except Exception as exc:  # noqa: BLE001 - startup retry reports the last error
            last_error = exc
            if attempt < attempts:
                time.sleep(delay)
    raise RuntimeError(
        f"No se pudo conectar a MySQL en {attempts} intentos: {last_error}"
    )


origins = _parse_cors_origins(getenv("CORS_ORIGINS"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    _validate_secrets()
    _wait_for_db()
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

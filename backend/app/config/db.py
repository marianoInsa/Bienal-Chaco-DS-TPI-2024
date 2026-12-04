from os import getenv
import ssl

import certifi
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

load_dotenv()


def _is_truthy(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on", "required"}


def build_connect_args() -> dict:
    if not _is_truthy(getenv("DB_SSL")):
        return {}
    cafile = getenv("DB_SSL_CA") or certifi.where()
    return {"ssl": ssl.create_default_context(cafile=cafile)}


DB_USER = getenv("DB_USER") or "root"
DB_PASSWORD = getenv("DB_PASSWORD") or ""
DB_HOST = getenv("DB_HOST") or "127.0.0.1"
DB_PORT = int(getenv("DB_PORT") or "3306")
DB_NAME = getenv("DB_NAME") or "bienaldb"

SQLALCHEMY_DATABASE_URL = URL.create(
    "mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"},
)

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,
    connect_args=build_connect_args(),
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

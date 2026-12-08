"""Tests de salud, CORS, TLS y flags de arranque para Fase 0."""
import contextlib
import os
import ssl
import sys
import unittest
from unittest.mock import patch

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from fastapi.testclient import TestClient

from app.config.db import build_connect_args, get_db
from app.main import (
    DEFAULT_CORS_ORIGINS,
    _parse_cors_origins,
    _should_run_startup_task,
    _wait_for_db,
    app,
)


class _OkDB:
    def execute(self, *_args, **_kwargs):
        return 1


class _FailDB:
    def execute(self, *_args, **_kwargs):
        raise RuntimeError("DB down")


class _FlakyEngine:
    def __init__(self, failures: int):
        self.failures = failures
        self.calls = 0

    def connect(self):
        self.calls += 1
        if self.calls <= self.failures:
            raise RuntimeError("DB down")
        return contextlib.nullcontext(_OkDB())


def _ok_get_db():
    yield _OkDB()


def _fail_get_db():
    yield _FailDB()


class HealthAndConfigTest(unittest.TestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def test_health_ok_returns_200(self):
        app.dependency_overrides[get_db] = _ok_get_db
        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get("/health")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"status": "ok", "db": "connected"})

    def test_health_db_error_returns_503(self):
        app.dependency_overrides[get_db] = _fail_get_db
        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get("/health")
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(resp.json(), {"status": "error", "db": "disconnected"})

    def test_parse_cors_origins_default_and_custom(self):
        self.assertEqual(_parse_cors_origins(None), DEFAULT_CORS_ORIGINS)
        self.assertEqual(_parse_cors_origins("  , "), DEFAULT_CORS_ORIGINS)
        self.assertEqual(
            _parse_cors_origins("https://a.example.com, https://b.example.com "),
            ["https://a.example.com", "https://b.example.com"],
        )

    def test_should_run_startup_task_respects_env_and_overrides(self):
        with patch.dict(os.environ, {"APP_ENV": "development"}, clear=False):
            os.environ.pop("RUN_SEEDS", None)
            self.assertTrue(_should_run_startup_task("RUN_SEEDS"))

        with patch.dict(os.environ, {"APP_ENV": "production"}, clear=False):
            os.environ.pop("RUN_SEEDS", None)
            self.assertFalse(_should_run_startup_task("RUN_SEEDS"))

        with patch.dict(os.environ, {"APP_ENV": "production", "RUN_SEEDS": "true"}, clear=False):
            self.assertTrue(_should_run_startup_task("RUN_SEEDS"))

        with patch.dict(os.environ, {"APP_ENV": "development", "RUN_SEEDS": "false"}, clear=False):
            self.assertFalse(_should_run_startup_task("RUN_SEEDS"))

    def test_wait_for_db_retries_until_ready(self):
        flaky = _FlakyEngine(failures=2)
        _wait_for_db(flaky, attempts=5, delay=0)
        self.assertEqual(flaky.calls, 3)

    def test_wait_for_db_raises_after_last_attempt(self):
        flaky = _FlakyEngine(failures=5)
        with self.assertRaisesRegex(RuntimeError, "No se pudo conectar a MySQL"):
            _wait_for_db(flaky, attempts=2, delay=0)
        self.assertEqual(flaky.calls, 2)

    def test_build_connect_args_ssl(self):
        with patch.dict(os.environ, {"DB_SSL": "false"}, clear=False):
            self.assertEqual(build_connect_args(), {})

        with patch.dict(os.environ, {"DB_SSL": "true"}, clear=False):
            args = build_connect_args()
            self.assertIn("ssl", args)
            self.assertIsInstance(args["ssl"], ssl.SSLContext)


if __name__ == "__main__":
    unittest.main()

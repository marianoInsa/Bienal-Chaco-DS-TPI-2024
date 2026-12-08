"""Tests de seguridad para el flujo de token QR atado a obra."""
import sys
import os
import unittest
from datetime import timedelta

# Asegurar que el backend esté en sys.path para importaciones
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app
from app.config.db import get_db
from app.utils.jwt import create_qr_token, decode_qr_token


def _dummy_get_db():
    yield None


def _dummy_get_current_user():
    return {"id": 1, "rol": "votante"}


class QRSecurityTest(unittest.TestCase):
    def setUp(self):
        # Overrides mínimos para tests que no llegan a la DB
        app.dependency_overrides[get_db] = _dummy_get_db

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_create_and_verify_valid_token(self):
        token = create_qr_token({"obra_id": 1})
        decoded = decode_qr_token(token)
        self.assertFalse(decoded["expirado"])
        self.assertEqual(decoded["payload"].get("obra_id"), 1)

        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get(f"/qr/verify?token={token}&obra_id=1")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertFalse(body.get("expirado"))
        self.assertEqual(body.get("obra_id"), 1)

    def test_verify_token_obra_mismatch(self):
        token = create_qr_token({"obra_id": 1})
        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get(f"/qr/verify?token={token}&obra_id=2")
        self.assertEqual(resp.status_code, 401)

    def test_verify_expired_token(self):
        token = create_qr_token({"obra_id": 1}, expires_delta=timedelta(seconds=-1))
        decoded = decode_qr_token(token)
        self.assertTrue(decoded["expirado"])

        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get(f"/qr/verify?token={token}&obra_id=1")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body.get("expirado"))

    def test_post_voto_without_qr_token_returns_403(self):
        from app.utils.jwt import get_current_user
        app.dependency_overrides[get_current_user] = _dummy_get_current_user

        client = TestClient(app, raise_server_exceptions=False)
        body = {"usuario_id": 1, "obra_id": 1, "estrellas": 5}
        resp = client.post("/votos", json=body)
        self.assertEqual(resp.status_code, 403)

    def test_post_voto_with_token_wrong_obra_returns_401(self):
        from app.utils.jwt import get_current_user
        app.dependency_overrides[get_current_user] = _dummy_get_current_user

        token = create_qr_token({"obra_id": 1})
        client = TestClient(app, raise_server_exceptions=False)
        body = {"usuario_id": 1, "obra_id": 2, "estrellas": 5, "qr_token": token}
        resp = client.post("/votos", json=body)
        self.assertEqual(resp.status_code, 401)

    def test_happy_path_post_voto_no_qr_token_on_model(self):
        """Valid QR + valid vote persists without qr_token leaking into VotosModel."""
        from unittest.mock import patch, MagicMock
        from app.controllers.votosController import VotosController
        from app.dtos.votosDto import VotosCreate

        captured = {}

        class FakeQuery:
            def filter(self, *a, **kw):
                return self
            def one_or_none(self):
                return None  # no existing voto

        class FakeDB:
            def query(self, *a, **kw):
                return FakeQuery()
            def execute(self, *a, **kw):
                return None
            def add(self, obj):
                captured["added"] = obj
            def flush(self):
                pass
            def commit(self):
                pass
            def refresh(self, obj):
                pass
            def rollback(self):
                pass

        voto = VotosCreate(usuario_id=1, obra_id=1, estrellas=5, qr_token=create_qr_token({"obra_id": 1}))
        fake_db = FakeDB()

        with patch("app.controllers.votosController.UserController.exists_user_by_id"), \
             patch("app.controllers.votosController.ObraController.exists_obra_by_id"), \
             patch("app.controllers.votosController.ObraController.recalcular_agregados"):
            result = VotosController.post_voto(voto, fake_db)

        self.assertEqual(result["ok"], True)
        new_voto = captured["added"]
        # qr_token must not leak onto the SQLAlchemy model
        self.assertFalse(hasattr(new_voto, "qr_token") and "qr_token" in new_voto.__table__.columns)
        self.assertEqual(new_voto.estrellas, 5)


if __name__ == "__main__":
    unittest.main()

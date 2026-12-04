"""Tests de autenticación y autorización por rol."""
import sys
import os
import unittest

# Asegurar que el backend esté en sys.path para importaciones
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from fastapi.testclient import TestClient

from app.main import app
from app.config.db import get_db
from app.utils.jwt import create_access_token, require_admin, require_qr_viewer


def _dummy_get_db():
    yield None


class AuthRolesTest(unittest.TestCase):
    def setUp(self):
        app.dependency_overrides[get_db] = _dummy_get_db

    def tearDown(self):
        app.dependency_overrides.clear()

    def _token(self, rol: str, user_id: int = 1, sub: str = "x@y.com") -> str:
        return create_access_token({"sub": sub, "id": user_id, "rol": rol})

    def test_get_usuarios_sin_token_401(self):
        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get("/usuarios")
        self.assertEqual(resp.status_code, 401)

    def test_get_usuarios_con_token_votante_403(self):
        client = TestClient(app, raise_server_exceptions=False)
        token = self._token("votante")
        resp = client.get("/usuarios", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(resp.status_code, 403)

    def test_get_qr_sin_token_401(self):
        client = TestClient(app, raise_server_exceptions=False)
        resp = client.get("/qr?obra_id=1")
        self.assertEqual(resp.status_code, 401)

    def test_get_qr_con_token_votante_403(self):
        client = TestClient(app, raise_server_exceptions=False)
        token = self._token("votante")
        resp = client.get("/qr?obra_id=1", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(resp.status_code, 403)

    def test_post_votos_sin_token_401(self):
        client = TestClient(app, raise_server_exceptions=False)
        body = {"usuario_id": 1, "obra_id": 1, "estrellas": 5, "qr_token": "fake"}
        resp = client.post("/votos", json=body)
        self.assertEqual(resp.status_code, 401)

    def test_require_admin_votante_403(self):
        from fastapi import HTTPException
        payload = {"sub": "x@y.com", "id": 1, "rol": "votante"}
        with self.assertRaises(HTTPException) as ctx:
            require_admin(payload)
        self.assertEqual(ctx.exception.status_code, 403)

    def test_require_admin_admin_devuelve_payload(self):
        payload = {"sub": "x@y.com", "id": 1, "rol": "admin"}
        result = require_admin(payload)
        self.assertEqual(result, payload)

    def test_require_qr_viewer_visualizador_devuelve_payload(self):
        payload = {"sub": "x@y.com", "id": 1, "rol": "visualizadorQR"}
        result = require_qr_viewer(payload)
        self.assertEqual(result, payload)

    def test_require_qr_viewer_votante_403(self):
        from fastapi import HTTPException
        payload = {"sub": "x@y.com", "id": 1, "rol": "votante"}
        with self.assertRaises(HTTPException) as ctx:
            require_qr_viewer(payload)
        self.assertEqual(ctx.exception.status_code, 403)


if __name__ == "__main__":
    unittest.main()

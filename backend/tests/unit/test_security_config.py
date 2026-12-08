"""Tests de validación de secretos, rate limit y política de contraseñas."""
import os
import sys
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.dtos.usersDto import UserCreate
from app.main import _validate_secrets
from app.utils.rate_limit import (
    check_login_rate_limit,
    record_login_failure,
    reset_login_rate_limit,
)


class SecurityConfigTest(unittest.TestCase):
    def setUp(self):
        reset_login_rate_limit()

    def test_validate_secrets_requires_all_keys(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "SECRET_KEY"):
                _validate_secrets()

        with patch.dict(
            os.environ,
            {
                "SECRET_KEY": "x" * 32,
                "SECRET_KEY_QR": "y" * 32,
                "ALGORITHM": "HS256",
            },
            clear=True,
        ):
            _validate_secrets()

    def test_login_rate_limit_blocks_after_ten_failures(self):
        key = "ana@example.com"
        for _ in range(10):
            record_login_failure(key)
        with self.assertRaises(HTTPException) as ctx:
            check_login_rate_limit(key)
        self.assertEqual(ctx.exception.status_code, 429)

    def test_login_rate_limit_isolates_buckets_per_email(self):
        for _ in range(10):
            record_login_failure("ana@example.com")
        record_login_failure("beto@example.com")
        check_login_rate_limit("beto@example.com")  # un solo fallo no bloquea
        with self.assertRaises(HTTPException) as ctx:
            check_login_rate_limit("ana@example.com")
        self.assertEqual(ctx.exception.status_code, 429)

    def test_password_requires_minimum_length(self):
        with self.assertRaises(ValidationError):
            UserCreate(
                nombre="Ana",
                apellido="Perez",
                correo="ana@example.com",
                contrasenia_hasheada="1234",
                rol="votante",
            )


if __name__ == "__main__":
    unittest.main()

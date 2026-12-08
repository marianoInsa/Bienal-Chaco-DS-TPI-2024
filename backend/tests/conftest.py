import os
import secrets
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("SECRET_KEY", secrets.token_hex(32))
os.environ.setdefault("SECRET_KEY_QR", secrets.token_hex(32))
os.environ.setdefault("ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
os.environ.setdefault("CLOUDINARY_CLOUD_NAME", "test-cloud")
os.environ.setdefault("CLOUDINARY_API_KEY", secrets.token_hex(8))
os.environ.setdefault("CLOUDINARY_API_SECRET", secrets.token_hex(8))

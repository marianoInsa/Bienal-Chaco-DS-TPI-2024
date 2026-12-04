import os
import sys

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

os.environ.setdefault("SECRET_KEY", "ci-test-secret-key")
os.environ.setdefault("SECRET_KEY_QR", "ci-test-qr-secret-key")
os.environ.setdefault("ALGORITHM", "HS256")
os.environ.setdefault("ACCESS_TOKEN_EXPIRE_MINUTES", "60")
os.environ.setdefault("CLOUDINARY_CLOUD_NAME", "ci-cloud")
os.environ.setdefault("CLOUDINARY_API_KEY", "ci-key")
os.environ.setdefault("CLOUDINARY_API_SECRET", "ci-secret")

from datetime import datetime, timedelta
from os import getenv
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

load_dotenv()
SECRET_KEY = getenv("SECRET_KEY")
SECRET_KEY_QR = getenv("SECRET_KEY_QR")
ALGORITHM = getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = getenv("ACCESS_TOKEN_EXPIRE_MINUTES")


def _access_token_minutes() -> int:
    try:
        return int(ACCESS_TOKEN_EXPIRE_MINUTES or 60)
    except ValueError:
        return 60


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now() + expires_delta
    else:
        expire = datetime.now() + timedelta(minutes=_access_token_minutes())
    # jose encodes naive datetimes as if they were UTC; send an epoch instead
    to_encode.update({"exp": int(expire.timestamp())})
    encode_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encode_jwt


def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    if credentials is None:
        raise HTTPException(status_code=401, detail="No autenticado")
    payload = verify_token(credentials.credentials)
    if payload is None:
        raise HTTPException(status_code=401, detail="Token inválido")
    return payload


def require_admin(payload=Depends(get_current_user)):
    if payload.get("rol") != "admin":
        raise HTTPException(status_code=403, detail="Requiere rol admin")
    return payload


def require_qr_viewer(payload=Depends(get_current_user)):
    if payload.get("rol") not in ("admin", "visualizadorQR"):
        raise HTTPException(status_code=403, detail="Requiere rol administrador o visualizadorQR")
    return payload


def create_qr_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = int((datetime.now() + expires_delta).timestamp())
    else:
        expire = int((datetime.now() + timedelta(minutes=1)).timestamp())
    to_encode.update({"exp": expire})
    encode_jwt = jwt.encode(to_encode, SECRET_KEY_QR, algorithm=ALGORITHM)
    return encode_jwt


def is_qr_token_expired(token: str):
    try:
        decoded_token = jwt.decode(
            token, SECRET_KEY_QR, algorithms=[ALGORITHM], options={"verify_exp": True}
        )
        return False
    except jwt.ExpiredSignatureError:
        return True
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido")


def decode_qr_token(token: str):
    """Decodifica un token QR.

    Devuelve un dict con las claves:
      - "payload": el payload decodificado (cuando la firma es válida)
      - "expirado": True/False
    Si la firma es inválida o el token no es decodificable, lanza HTTPException 401.
    """
    try:
        payload = jwt.decode(
            token, SECRET_KEY_QR, algorithms=[ALGORITHM], options={"verify_exp": True}
        )
        return {"payload": payload, "expirado": False}
    except jwt.ExpiredSignatureError:
        # Firma válida pero expirado: decodificar sin verificar exp para devolver payload
        try:
            payload = jwt.decode(
                token,
                SECRET_KEY_QR,
                algorithms=[ALGORITHM],
                options={"verify_exp": False},
            )
            return {"payload": payload, "expirado": True}
        except JWTError:
            raise HTTPException(status_code=401, detail="Token QR inválido")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token QR inválido")


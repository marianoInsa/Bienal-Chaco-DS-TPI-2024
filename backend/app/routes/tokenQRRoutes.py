from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.config.db import get_db
from app.controllers.obrasController import ObraController
from app.utils.jwt import create_qr_token, decode_qr_token, require_qr_viewer

token = APIRouter()


@token.get("/qr")
def create_qr(
    obra_id: int = Query(...),
    _: dict = Depends(require_qr_viewer),
    db: Session = Depends(get_db),
):
    # Validar que la obra exista (lanza 404 si no existe o está borrada)
    ObraController.exists_obra_by_id(obra_id, db)
    qr_token = create_qr_token({"obra_id": obra_id})
    return {"qr_token": qr_token}


@token.get("/qr/verify")
def verify_qr(token: str = Query(...), obra_id: int = Query(...)):
    decoded = decode_qr_token(token)
    payload = decoded["payload"]

    if decoded["expirado"]:
        # Expirado: 200 con flag (comportamiento del frontend)
        return {"expirado": True}

    # Verificar que obra_id del payload coincida
    payload_obra_id = payload.get("obra_id")
    try:
        payload_obra_id = int(payload_obra_id) if payload_obra_id is not None else None
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Token QR inválido")

    if payload_obra_id != int(obra_id):
        raise HTTPException(status_code=401, detail="Token QR no corresponde a la obra")

    return {"expirado": False, "obra_id": int(obra_id)}

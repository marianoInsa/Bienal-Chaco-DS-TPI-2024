from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.db import get_db
from app.controllers.votosController import VotosController
from app.dtos.votosDto import VotosCreate, VotosUpdate
from app.utils.jwt import decode_qr_token, get_current_user

votos = APIRouter()


def _ensure_own_voto(payload: dict, usuario_id: int):
    if payload.get("rol") == "admin":
        return
    if str(payload.get("id")) != str(usuario_id):
        raise HTTPException(
            status_code=403,
            detail="No autorizado para operar sobre votos de otro usuario",
        )


def _validate_qr_token_for_obra(qr_token, obra_id: int):
    if not qr_token:
        raise HTTPException(
            status_code=403,
            detail="Token QR requerido para votar",
        )
    decoded = decode_qr_token(qr_token)
    if decoded["expirado"]:
        raise HTTPException(
            status_code=401,
            detail="Token QR expirado",
        )
    payload = decoded["payload"]
    payload_obra_id = payload.get("obra_id")
    try:
        payload_obra_id = int(payload_obra_id) if payload_obra_id is not None else None
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Token QR inválido")
    if payload_obra_id != int(obra_id):
        raise HTTPException(
            status_code=401,
            detail="Token QR no corresponde a la obra",
        )


@votos.post("/votos", tags=["votos"])
def post_voto(voto: VotosCreate, db: Session = Depends(get_db), payload: dict = Depends(get_current_user)):
    _ensure_own_voto(payload, voto.usuario_id)
    _validate_qr_token_for_obra(voto.qr_token, voto.obra_id)
    return VotosController.post_voto(voto, db)


@votos.get("/votos/{usuario_id}/{obra_id}", tags=["votos"])
def get_voto(usuario_id: int, obra_id: int, db: Session = Depends(get_db), payload: dict = Depends(get_current_user)):
    _ensure_own_voto(payload, usuario_id)
    return VotosController.get_voto(usuario_id, obra_id, db)


@votos.patch("/votos/{usuario_id}/{obra_id}", tags=["votos"])
def update_voto(usuario_id: int, obra_id: int, updatedVoto: VotosUpdate, db: Session = Depends(get_db), payload: dict = Depends(get_current_user)):
    _ensure_own_voto(payload, usuario_id)
    return VotosController.update_voto(usuario_id, obra_id, updatedVoto, db)


@votos.delete("/votos/{usuario_id}/{obra_id}", tags=["votos"])
def delete_voto(usuario_id: int, obra_id: int, db: Session = Depends(get_db), payload: dict = Depends(get_current_user)):
    _ensure_own_voto(payload, usuario_id)
    return VotosController.delete_voto(usuario_id, obra_id, db)

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.db import get_db
from app.controllers.votosController import VotosController
from app.dtos.votosDto import VotosBase, VotosUpdate
from app.utils.jwt import get_current_user

votos = APIRouter()


def _ensure_own_voto(payload: dict, usuario_id: int):
    if payload.get("rol") == "admin":
        return
    if str(payload.get("id")) != str(usuario_id):
        raise HTTPException(
            status_code=403,
            detail="No autorizado para operar sobre votos de otro usuario",
        )


@votos.post("/votos", tags=["votos"])
def post_voto(voto: VotosBase, db: Session = Depends(get_db), payload: dict = Depends(get_current_user)):
    _ensure_own_voto(payload, voto.usuario_id)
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

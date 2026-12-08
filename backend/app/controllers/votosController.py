from datetime import datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.models.votosModel import VotosModel
from app.dtos.votosDto import VotosBase, VotosUpdate
from app.controllers.obrasController import ObraController
from app.controllers.usersController import UserController
from fastapi import HTTPException

class VotosController:
    def get_voto(usuario_id: int, obra_id: int, db: Session):
        voto = db.query(VotosModel).filter(VotosModel.usuario_id == usuario_id, VotosModel.obra_id == obra_id).one_or_none()
        if voto is None:
            raise HTTPException(status_code=404, detail="Voto no encontrado")
        elif voto.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Voto eliminado de forma lógica")
            # si ya voto, se le deberia habilitar la opcion de modificar su voto
        return voto

    def post_voto(voto: VotosBase, db: Session):
        # orden global de locks: usuario -> obra
        UserController.lock_user(voto.usuario_id, db)
        ObraController.lock_obra(voto.obra_id, db)
        new_voto = VotosModel(**voto.model_dump(exclude={"qr_token"}))
        # verificar si usuario y obra existen y no estan borrados
        UserController.exists_user_by_id(voto.usuario_id, db)
        ObraController.exists_obra_by_id(voto.obra_id, db)

        # verificar si el usuario ya voto por esa obra
        query = db.query(VotosModel).filter(VotosModel.usuario_id == voto.usuario_id, VotosModel.obra_id == voto.obra_id).one_or_none()
        if query is not None:
            raise HTTPException(status_code=409, detail="El usuario ya votó por esta obra")

        try:
            db.add(new_voto)
            db.flush()
            ObraController.recalcular_agregados(voto.obra_id, db)
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(status_code=409, detail="El usuario ya votó por esta obra")

        db.refresh(new_voto)
        return {"ok": True, "mensaje": "Registro del Voto correcto"}

    def update_voto(usuario_id: int, obra_id: int, updatedVoto: VotosUpdate, db: Session):
        UserController.lock_user(usuario_id, db)
        ObraController.lock_obra(obra_id, db)
        voto = db.query(VotosModel).filter(VotosModel.usuario_id == usuario_id, VotosModel.obra_id == obra_id).one_or_none()
        if voto is None:
            raise HTTPException(status_code=404, detail="Voto no encontrado")
        elif voto.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Voto eliminado de forma lógica")

        voto.estrellas = updatedVoto.estrellas
        db.flush()
        ObraController.recalcular_agregados(obra_id, db)
        db.commit()
        db.refresh(voto)
        return {"ok": True, "mensaje": "Actualización del Voto correcta", "voto": voto}

    def delete_voto(usuario_id: int, obra_id: int, db: Session):
        UserController.lock_user(usuario_id, db)
        ObraController.lock_obra(obra_id, db)
        voto = db.query(VotosModel).filter(VotosModel.usuario_id == usuario_id, VotosModel.obra_id == obra_id).one_or_none()
        if voto is None:
            raise HTTPException(status_code=404, detail="Voto no encontrado")
        elif voto.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Voto eliminado de forma lógica")
        
        voto.deleted_at = datetime.now()
        db.flush()
        ObraController.recalcular_agregados(obra_id, db)
        db.commit()
        return {"ok": True, "mensaje": "Eliminación lógica del Voto correcta"}

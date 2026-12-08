from datetime import datetime
from sqlalchemy.orm import Session, joinedload, selectinload
from sqlalchemy import func, select, update
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_pagination import Params
from fastapi import HTTPException
from app.models.obrasModel import ObrasModel
from app.models.votosModel import VotosModel
from app.models.eventsModel import EventModel
from app.dtos.obrasDto import ObraCreate, ObraUpdate, ObraOut
from app.dtos.imagenDto import ImagenBase
from app.controllers.authorsController import AuthorController

class ObraController:
    def get_obras(db: Session, params: Params):
        obras = db.query(ObrasModel).options(
            selectinload(ObrasModel.imagenes),
            joinedload(ObrasModel.autor),
        ).filter(ObrasModel.deleted_at == None)
        return paginate(obras, params)
    
    def get_obra_by_id(id: int, db: Session):
        obra = db.query(ObrasModel).options(
            selectinload(ObrasModel.imagenes),
            joinedload(ObrasModel.autor),
        ).filter(ObrasModel.id == id).one_or_none()
        if obra is None:
            raise HTTPException(status_code=404, detail="Obra no encontrada")
        elif obra.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Obra eliminada de forma lógica")
        return obra
    
    def get_obra_by_name(nombre_obra: str, db: Session):
        # Crea patrones para la búsqueda con Regex
        nombre_pattern = f"%{nombre_obra}%" if nombre_obra else "%"
        
        obra = db.query(ObrasModel).options(
            selectinload(ObrasModel.imagenes),
            joinedload(ObrasModel.autor),
        ).filter(
            ObrasModel.nombre_obra.ilike(nombre_pattern),
            ObrasModel.deleted_at.is_(None),
        ).order_by(
            ObrasModel.created_at.desc(),
            ObrasModel.id.desc(),
        ).first()
        if obra is None:
            raise HTTPException(status_code=404, detail="Obra no encontrada")
        return obra
        
    
    def get_obras_by_autor(nombre: str, apellido: str, db: Session, params: Params):
        # buscar el id del autor
        author = AuthorController.get_author_by_name_and_lastname(nombre, apellido, db)
        
        obra = db.query(ObrasModel).options(
            selectinload(ObrasModel.imagenes),
            joinedload(ObrasModel.autor),
        ).filter(ObrasModel.autor_id == author.id, ObrasModel.deleted_at == None)
        if obra is None:
            raise HTTPException(status_code=404, detail="Obras no encontradas")
        return paginate(obra, params)

    
    def create_obra(obra: ObraCreate, db: Session):
        AuthorController.get_author_by_id(obra.autor_id, db)
        event = (
            db.query(EventModel)
            .filter(
                EventModel.edicion == obra.id_edicion,
                EventModel.deleted_at.is_(None),
            )
            .one_or_none()
        )
        if event is None:
            raise HTTPException(status_code=404, detail="Evento no encontrado")

        new_obra = ObrasModel(**obra.model_dump(), cant_votos=0, puntaje_total=0)
        db.add(new_obra)
        db.commit()
        db.refresh(new_obra)
        return {'ok': True, 'mensaje': 'Creación de la Obra correcta', 'id': new_obra.id}

    def update_obra(id: int, updatedObra: ObraUpdate, db: Session):
        ObraController.lock_obra(id, db)
        obra = db.query(ObrasModel).filter(ObrasModel.id == id).one_or_none()
        if obra is None:
            raise HTTPException(status_code=404, detail="Obra no encontrada")
        elif obra.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Obra eliminada de forma lógica")

        changes = updatedObra.model_dump(exclude_unset=True)
        if "autor_id" in changes:
            AuthorController.get_author_by_id(changes["autor_id"], db)
        if "id_edicion" in changes:
            event = (
                db.query(EventModel)
                .filter(
                    EventModel.edicion == changes["id_edicion"],
                    EventModel.deleted_at.is_(None),
                )
                .one_or_none()
            )
            if event is None:
                raise HTTPException(status_code=404, detail="Evento no encontrado")

        for key, value in changes.items():
            setattr(obra, key, value)
        db.commit()
        db.refresh(obra)
        return {'ok': True, 'mensaje': 'Actualización de la Obra correcta'}
    
    @staticmethod
    def lock_obra(obra_id: int, db: Session):
        db.execute(
            select(ObrasModel.id)
            .where(ObrasModel.id == obra_id)
            .with_for_update()
        )

    # recalcular votos y puntaje de una obra desde la tabla de votos
    def recalcular_agregados(obra_id: int, db: Session):
        # el llamador debe mantener bloqueada la fila de la obra;
        # FOR UPDATE evita leer un snapshot viejo en REPEATABLE READ
        total_votos, puntaje_total = (
            db.query(
                func.count(VotosModel.usuario_id),
                func.coalesce(func.sum(VotosModel.estrellas), 0),
            )
            .filter(
                VotosModel.obra_id == obra_id,
                VotosModel.deleted_at.is_(None),
            )
            .with_for_update()
            .one()
        )
        db.execute(
            update(ObrasModel)
            .where(ObrasModel.id == obra_id)
            .values(
                cant_votos=int(total_votos or 0),
                puntaje_total=int(puntaje_total or 0),
            )
        )
      
    def delete_obra(id: int, db: Session):
        ObraController.lock_obra(id, db)
        obra = db.query(ObrasModel).filter(ObrasModel.id == id).one_or_none()
        if obra is None:
            raise HTTPException(status_code=404, detail="Obra no encontrada")
        elif obra.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Obra eliminada de forma lógica")
        
        obra.deleted_at = datetime.now()
        db.commit()
        return {"ok": True, "mensaje": "Borrado lógico de la Obra correcto"}
    
    def exists_obra_by_id(id: int, db: Session):
        obra = db.query(ObrasModel).filter(ObrasModel.id == id).one_or_none()
        if obra is None:
            raise HTTPException(status_code=404, detail="Obra no encontrada")
        elif obra.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Obra eliminada de forma lógica")
from datetime import datetime

from app.dtos.authorsDto import AuthorCreate, AuthorUpdate, AuthorOut
from app.models.authorsModel import AuthorModel
from app.models.obrasModel import ObrasModel
from fastapi import HTTPException
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_pagination import Params
from sqlalchemy.orm import Session, selectinload


class AuthorController:

    def get_authors(db: Session, params: Params):
        autores = db.query(AuthorModel).options(selectinload(AuthorModel.contactos)).filter(AuthorModel.deleted_at == None)
        return paginate(autores, params)

    def get_author_by_id(id: int, db: Session):
        author = db.query(AuthorModel).options(selectinload(AuthorModel.contactos)).filter(AuthorModel.id == id).one_or_none()
        if author is None:
            raise HTTPException(status_code=404, detail="Autor no encontrado")
        elif author.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Autor eliminado de forma lógica")
        return author
    
    def get_author_by_name_and_lastname(nombre: str, apellido: str, db: Session):
        filters = [AuthorModel.deleted_at.is_(None)]
        if nombre:
            filters.append(AuthorModel.nombre.ilike(f"%{nombre}%"))
        if apellido:
            filters.append(AuthorModel.apellido.ilike(f"%{apellido}%"))

        author = (
            db.query(AuthorModel)
            .options(selectinload(AuthorModel.contactos))
            .filter(*filters)
            .first()
        )
        if author is None:
            raise HTTPException(status_code=404, detail="Autor no encontrado")
        return author

    def create_author(author: AuthorCreate, db: Session):
        new_author = AuthorModel(**author.model_dump())
        db.add(new_author)
        db.commit()
        db.refresh(new_author)
        return {'ok': True, 'mensaje': 'Creación del Autor correcta'}

    def update_author(id: int, updatedAuthor: AuthorUpdate, db: Session):
        author = db.query(AuthorModel).filter(AuthorModel.id == id).one_or_none()
        if author is None:
            raise HTTPException(status_code=404, detail="Autor no encontrado")
        elif author.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Autor eliminado de forma lógica")

        for key, value in updatedAuthor.model_dump(exclude_unset=True).items():
            setattr(author, key, value)
        db.commit()
        db.refresh(author)
        return {'ok': True, 'mensaje': 'Actualización del Autor correcta'}

    def delete_author(id: int, db: Session):
        author = db.query(AuthorModel).filter(AuthorModel.id == id).one_or_none()
        
        if author is None:
            raise HTTPException(status_code=404, detail="Autor no encontrado")
        elif author.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Autor eliminado de forma lógica")

        active_obras = (
            db.query(ObrasModel)
            .filter(
                ObrasModel.autor_id == id,
                ObrasModel.deleted_at.is_(None),
            )
            .first()
        )
        if active_obras is not None:
            raise HTTPException(
                status_code=409,
                detail="No se puede eliminar un autor con obras activas",
            )

        author.deleted_at = datetime.now()
        db.commit()
        return {'ok': True, 'mensaje': 'Borrado lógico del Autor correcto'}


from datetime import datetime

from app.models.usersModel import UserModel
from app.dtos.usersDto import UserCreate, UserUpdate
from app.controllers.obrasController import ObraController
from app.models.votosModel import VotosModel
from fastapi import HTTPException, status
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class UserController:

    @staticmethod
    def lock_user(id: int, db: Session):
        db.execute(
            select(UserModel.id)
            .where(UserModel.id == id)
            .with_for_update()
        )

    def get_users(db: Session):
        return db.query(UserModel).filter(UserModel.deleted_at == None).all()

    def get_user_by_id(id: int, db: Session):
        user = db.query(UserModel).filter(UserModel.id == id).one_or_none()
        if user is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        elif user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Usuario eliminado de forma lógica")
        return user

    def create_user(user: UserCreate, db: Session):
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        user.contrasenia_hasheada = pwd_context.hash(user.contrasenia_hasheada)
        new_user = UserModel(**user.model_dump())
        
        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)

        except IntegrityError as e:
            db.rollback()

            error_message = str(e.orig)

            if "correo" in error_message:
                detail_message = "El correo ya existe"
            else:
                detail_message = error_message

            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail_message)
        
        return {'ok': True, 'mensaje': 'Creación del Usuario correcta', 'user': {'id': new_user.id, 'apellido': new_user.apellido, 'nombre': new_user.nombre, 'rol': new_user.rol, 'correo': new_user.correo}}

    def update_user(id: int, updatedUser: UserUpdate, db: Session):
        user = db.query(UserModel).filter(UserModel.id == id).one_or_none()
        if user is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        elif user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Usuario eliminado de forma lógica")

        for key, value in updatedUser.model_dump(exclude_unset=True).items():
            if key == 'contrasenia_hasheada':
                pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
                value = pwd_context.hash(value)
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        return {'ok': True, 'mensaje': 'Actualización del Usuario correcta'}

    def delete_user(id: int, db: Session):
        # orden global de locks: usuario -> obras
        UserController.lock_user(id, db)
        user = db.query(UserModel).filter(UserModel.id == id).one_or_none()
        if user is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        elif user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Usuario eliminado de forma lógica")

        obra_ids = [
            row[0]
            for row in db.query(VotosModel.obra_id)
            .filter(
                VotosModel.usuario_id == id,
                VotosModel.deleted_at.is_(None),
            )
            .distinct()
            .all()
        ]
        obra_ids.sort()
        for obra_id in obra_ids:
            ObraController.lock_obra(obra_id, db)

        user.deleted_at = datetime.now()
        if obra_ids:
            db.query(VotosModel).filter(
                VotosModel.usuario_id == id,
                VotosModel.obra_id.in_(obra_ids),
                VotosModel.deleted_at.is_(None),
            ).update(
                {VotosModel.deleted_at: datetime.now()},
                synchronize_session=False,
            )
        obra_ids.sort()
        db.flush()
        for obra_id in obra_ids:
            ObraController.recalcular_agregados(obra_id, db)
        db.commit()
        return {'ok': True, 'mensaje': 'Borrado lógico del Usuario correcto'}

    def exists_user_by_id(id: int, db: Session):
        user = db.query(UserModel).filter(UserModel.id == id).one_or_none()
        if user is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        elif user.deleted_at is not None:
            raise HTTPException(status_code=404, detail="Usuario eliminado de forma lógica")

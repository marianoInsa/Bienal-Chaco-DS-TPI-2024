from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.controllers.authController import AuthController
from app.dtos.usersDto import UserCreate, UserLogin
from app.config.db import get_db
from app.utils.rate_limit import check_login_rate_limit, record_login_failure

auth = APIRouter()

# manejamos la logica para registrar el usuario
@auth.post("/register",tags = ["autenticacion"])
def register(user: UserCreate, db: Session = Depends(get_db)):
    return AuthController.register(user, db)

# manejamos la logica para logear el usuario
@auth.post("/login",tags = ["autenticacion"])
def login(user: UserLogin, db: Session = Depends(get_db)):
    # el login pasa por Server Actions de Next.js: el IP es el del frontend, así que limitamos por cuenta
    rate_limit_key = user.correo.strip().lower()
    check_login_rate_limit(rate_limit_key)
    try:
        return AuthController.login(user, db)
    except HTTPException as exc:
        if exc.status_code == 401:
            record_login_failure(rate_limit_key)
        raise

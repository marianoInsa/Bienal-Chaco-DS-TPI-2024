from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session
from app.config.db import get_db
from app.controllers.imagenesController import ImagenesController
from app.utils.jwt import require_admin
import cloudinary.api
from fastapi import HTTPException

router = APIRouter(prefix="/imagenes", tags=["imagenes"])

@router.get("/cloudinary")
async def get_all_cloudinary_images(_: dict = Depends(require_admin)):
    return await ImagenesController.get_all_cloudinary_images()
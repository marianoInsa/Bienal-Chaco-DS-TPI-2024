from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.controllers.contactsController import ContactController
from app.dtos.contactsDto import ContactCreate, ContactUpdate
from app.utils.jwt import require_admin
from app.config.db import get_db

contact = APIRouter()

@contact.get("/contactos",tags = ["contactos"])
def get_contacts(db: Session = Depends(get_db), _: dict = Depends(require_admin)):
    return ContactController.get_contacts(db)

@contact.get("/contactos/{id}",tags = ["contactos"])
def get_contact_by_id(id: int, db: Session = Depends(get_db), _: dict = Depends(require_admin)):
    return ContactController.get_contact_by_id(id, db)

@contact.post("/contactos",tags = ["contactos"])
def create_contact(contact: ContactCreate, db: Session = Depends(get_db), _: dict = Depends(require_admin)):
    return ContactController.create_contact(contact, db)

@contact.patch("/contactos/{id}",tags = ["contactos"])
def update_contact(id: int, updatedContact: ContactUpdate, db: Session = Depends(get_db), _: dict = Depends(require_admin)):
    return ContactController.update_contact(id, updatedContact, db)

@contact.delete("/contactos/{id}",tags = ["contactos"])
def delete_contact(id: int, db: Session = Depends(get_db), _: dict = Depends(require_admin)):
    return ContactController.delete_contact(id, db)

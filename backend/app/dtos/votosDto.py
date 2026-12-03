# app/schemas/votos.py
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class VotosBase(BaseModel):
    usuario_id: int
    obra_id: int
    estrellas: int = Field(ge=1, le=5)

    class Config:
        from_attributes = True


class VotosCreate(VotosBase):
    qr_token: Optional[str] = None


class VotosUpdate(BaseModel):
    usuario_id: Optional[int] = None
    obra_id: Optional[int] = None
    estrellas: int = Field(ge=1, le=5)

    class Config:
        from_attributes = True


class Votos(VotosBase):
    id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]

    class Config:
        from_attributes = True

"""Verifica que las consultas de obras y autores no hagan N+1 (eager loading)."""
import os
import sys
from datetime import date, datetime

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app.config.db import Base
from app.controllers.authorsController import AuthorController
from app.controllers.obrasController import ObraController
from app.dtos.obrasDto import ObraOut
from app.models.authorsModel import AuthorModel
from app.models.contactsModel import ContactModel
from app.models.eventsModel import EventModel
from app.models.imagenesModel import ImagenesModel
from app.models.obrasModel import ObrasModel
from fastapi_pagination import Params


@pytest.fixture()
def engine():
    # sqlite:// es en memoria; los modelos importados registran todas las tablas.
    eng = create_engine("sqlite://")
    Base.metadata.create_all(eng)

    with Session(eng) as seed:
        event_row = EventModel(
            nombre="Bienal 2024",
            fecha_inicio=datetime(2024, 1, 1),
            fecha_fin=datetime(2024, 12, 31),
            lugar="Chaco",
            descripcion="Evento de prueba",
            tematica="Arte",
        )
        author = AuthorModel(
            nombre="Ana",
            apellido="Perez",
            fec_nac=date(1980, 5, 4),
            pais_origen="Argentina",
            biografia="Bio de prueba",
            url="https://example.com/ana",
            public_id="ana-public-id",
            contactos=[
                ContactModel(tipo="email", contenido="ana@example.com"),
                ContactModel(tipo="telefono", contenido="3624000000"),
            ],
        )
        for i in range(2):
            obra = ObrasModel(
                autor=author,
                id_edicion=1,
                nombre_obra=f"Obra {i}",
                descripcion="Descripcion de prueba",
                tecnica="Pintura",
                cant_votos=0,
                puntaje_total=0,
                imagenes=[
                    ImagenesModel(
                        url=f"https://example.com/obra-{i}-0.jpg",
                        etapa_obra="final",
                        public_id=f"obra-{i}-0",
                    ),
                    ImagenesModel(
                        url=f"https://example.com/obra-{i}-1.jpg",
                        etapa_obra="proceso",
                        public_id=f"obra-{i}-1",
                    ),
                ],
            )
            seed.add(obra)
        seed.add(event_row)
        seed.commit()

    yield eng
    eng.dispose()


@pytest.fixture()
def statements(engine):
    """Cuenta las sentencias SELECT emitidas contra el engine del test."""
    captured = []

    def record(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            captured.append(statement)

    listener = event.listen(engine, "before_cursor_execute", record)
    yield captured
    event.remove(engine, "before_cursor_execute", record)


def test_get_obras_carga_autor_e_imagenes_sin_n_plus_1(engine, statements):
    with Session(engine) as db:
        page = ObraController.get_obras(db, Params(page=1, size=10))
        count_after_query = len(statements)

        assert page.total == 2
        assert len(page.items) == 2
        for obra in page.items:
            ObraOut.model_validate(obra)  # simula la serialización del endpoint
            assert obra.autor is not None
            assert len(obra.imagenes) == 2

        # Serializar las relaciones ya cargadas no debe emitir consultas nuevas.
        assert len(statements) == count_after_query
        assert count_after_query <= 4


def test_get_authors_carga_contactos_sin_n_plus_1(engine, statements):
    with Session(engine) as db:
        page = AuthorController.get_authors(db, Params(page=1, size=10))
        count_after_query = len(statements)

        assert page.total == 1
        assert len(page.items) == 1
        for author in page.items:
            assert author.nombre == "Ana"
            assert len(author.contactos) == 2
            assert {contacto.tipo for contacto in author.contactos} == {"email", "telefono"}

        assert len(statements) == count_after_query
        assert count_after_query <= 4


def test_consultas_de_una_fila_no_hacen_lazy_loading(engine, statements):
    with Session(engine) as db:
        obra = ObraController.get_obra_by_id(1, db)
        before = len(statements)
        assert obra.autor.nombre == "Ana"
        assert len(obra.imagenes) == 2
        assert len(statements) == before

        obra_por_nombre = ObraController.get_obra_by_name("Obra 0", db)
        before = len(statements)
        assert obra_por_nombre.autor is not None
        assert len(obra_por_nombre.imagenes) == 2
        assert len(statements) == before

        obras_autor = ObraController.get_obras_by_autor("Ana", "Perez", db, Params(page=1, size=10))
        before = len(statements)
        for item in obras_autor.items:
            assert item.autor is not None
            assert len(item.imagenes) == 2
        assert len(statements) == before

        author = AuthorController.get_author_by_id(1, db)
        before = len(statements)
        assert len(author.contactos) == 2
        assert len(statements) == before

        author_by_name = AuthorController.get_author_by_name_and_lastname("Ana", "Perez", db)
        before = len(statements)
        assert len(author_by_name.contactos) == 2
        assert len(statements) == before

"""Concurrencia de votos: dos votos simultáneos no deben perder actualizaciones."""
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from threading import Barrier

import pytest

from app.config.db import SessionLocal
from app.config.migrations import apply_migrations
from app.controllers.votosController import VotosController
from app.controllers.usersController import UserController
from app.dtos.votosDto import VotosBase
from app.models.authorsModel import AuthorModel
from app.models.eventsModel import EventModel
from app.models.obrasModel import ObrasModel
from app.models.usersModel import UserModel
from app.models.votosModel import VotosModel
from app.seeds.seedAll import seed_all

pytestmark = [pytest.mark.integration]


@pytest.fixture(scope="module", autouse=True)
def prepared_mysql_db():
    apply_migrations()
    seed_all()
    yield


@pytest.fixture()
def voting_scenario():
    suffix = int(time.time() * 1000)
    with SessionLocal() as db:
        evento = db.query(EventModel).first()
        autor = AuthorModel(
            nombre="Concurrencia",
            apellido=f"Test{suffix}",
            fec_nac=date(1990, 1, 1),
            pais_origen="Argentina",
            biografia="test",
            url="test",
            public_id=f"concurrency-{suffix}",
        )
        db.add(autor)
        db.flush()
        obra = ObrasModel(
            autor_id=autor.id,
            id_edicion=evento.edicion,
            nombre_obra=f"Obra concurrencia {suffix}",
            descripcion="test",
            tecnica="test",
            cant_votos=0,
            puntaje_total=0,
        )
        db.add(obra)
        db.flush()
        users = [
            UserModel(
                nombre="Votante",
                apellido=f"Concurrencia{i}",
                contrasenia_hasheada="test1234",
                rol="votante",
                correo=f"concurrency_{suffix}_{i}@example.com",
            )
            for i in range(4)
        ]
        db.add_all(users)
        db.commit()
        scenario = {
            "obra_id": obra.id,
            "autor_id": autor.id,
            "usuario_ids": [u.id for u in users],
        }

    yield scenario

    with SessionLocal() as db:
        db.query(VotosModel).filter(VotosModel.obra_id == scenario["obra_id"]).delete()
        db.query(ObrasModel).filter(ObrasModel.id == scenario["obra_id"]).delete()
        db.query(AuthorModel).filter(AuthorModel.id == scenario["autor_id"]).delete()
        db.query(UserModel).filter(UserModel.id.in_(scenario["usuario_ids"])).delete()
        db.commit()


def test_concurrent_votes_do_not_lose_updates(voting_scenario):
    obra_id = voting_scenario["obra_id"]
    usuario_ids = voting_scenario["usuario_ids"]
    estrellas = [5, 3, 4, 2]
    barrier = Barrier(len(usuario_ids))

    def votar(usuario_id: int, estrellas_voto: int):
        barrier.wait()
        with SessionLocal() as db:
            VotosController.post_voto(
                VotosBase(
                    usuario_id=usuario_id,
                    obra_id=obra_id,
                    estrellas=estrellas_voto,
                ),
                db,
            )

    with ThreadPoolExecutor(max_workers=len(usuario_ids)) as pool:
        futures = [
            pool.submit(votar, usuario_id, estrellas_voto)
            for usuario_id, estrellas_voto in zip(usuario_ids, estrellas)
        ]
        for future in futures:
            future.result()

    with SessionLocal() as db:
        obra = db.query(ObrasModel).filter_by(id=obra_id).one()
        assert obra.cant_votos == len(usuario_ids)
        assert obra.puntaje_total == sum(estrellas)


def test_delete_user_and_vote_do_not_deadlock(voting_scenario):
    obra_id = voting_scenario["obra_id"]
    usuario_a, usuario_b, *_ = voting_scenario["usuario_ids"]

    with SessionLocal() as db:
        VotosController.post_voto(
            VotosBase(usuario_id=usuario_a, obra_id=obra_id, estrellas=5),
            db,
        )

    barrier = Barrier(2)

    def borrar_usuario():
        barrier.wait()
        with SessionLocal() as db:
            UserController.delete_user(usuario_a, db)

    def votar():
        barrier.wait()
        with SessionLocal() as db:
            VotosController.post_voto(
                VotosBase(usuario_id=usuario_b, obra_id=obra_id, estrellas=3),
                db,
            )

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(borrar_usuario), pool.submit(votar)]
        for future in futures:
            future.result()

    with SessionLocal() as db:
        obra = db.query(ObrasModel).filter_by(id=obra_id).one()
        activos = (
            db.query(VotosModel)
            .filter(
                VotosModel.obra_id == obra_id,
                VotosModel.deleted_at.is_(None),
            )
            .all()
        )
        assert len(activos) == 1
        assert activos[0].usuario_id == usuario_b
        assert obra.cant_votos == 1
        assert obra.puntaje_total == 3

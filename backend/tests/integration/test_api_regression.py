"""Tests de integración y regresión contra MySQL 8.4 real."""
import time
import pytest
from fastapi.testclient import TestClient

from app.config.db import SessionLocal
from app.config.migrations import apply_migrations
from app.main import app
from app.models.obrasModel import ObrasModel
from app.models.usersModel import UserModel
from app.seeds.seedAll import seed_all

pytestmark = [pytest.mark.integration, pytest.mark.regression]


@pytest.fixture(scope="module", autouse=True)
def prepared_mysql_db():
    apply_migrations()
    seed_all()
    yield


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def _login(client: TestClient, correo: str, password: str) -> str:
    resp = client.post(
        "/login",
        json={"correo": correo, "contrasenia_hasheada": password},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["token"]["access_token"]


def test_migrations_and_seeds_are_idempotent():
    apply_migrations()
    seed_all()
    with SessionLocal() as db:
        assert db.query(ObrasModel).count() >= 350
        for email in ("admin@admin.com", "visualizador@qr.com", "prueba@hotmail.com"):
            assert db.query(UserModel).filter_by(correo=email).count() == 1


def test_health_endpoint_with_real_mysql(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok", "db": "connected"}


def test_auth_rbac_and_public_register_forces_votante(client: TestClient):
    email = f"it_rbac_{int(time.time() * 1000)}@example.com"
    reg = client.post(
        "/register",
        json={
            "nombre": "Test",
            "apellido": "RBAC",
            "correo": email,
            "contrasenia_hasheada": "test1234",
            "rol": "admin",
        },
    )
    assert reg.status_code == 200, reg.text
    user_data = reg.json()["user"]
    assert user_data["rol"] == "votante"
    voter_token = reg.json()["token"]["access_token"]
    user_id = user_data["id"]

    try:
        assert client.get("/usuarios").status_code == 401
        assert (
            client.get(
                "/usuarios",
                headers={"Authorization": f"Bearer {voter_token}"},
            ).status_code
            == 403
        )
        admin_token = _login(client, "admin@admin.com", "admin")
        ok = client.get(
            "/usuarios",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert ok.status_code == 200
    finally:
        admin_token = _login(client, "admin@admin.com", "admin")
        client.delete(
            f"/usuarios/{user_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )


def test_crud_and_mysql_update_trigger(client: TestClient):
    admin_token = _login(client, "admin@admin.com", "admin")
    headers = {"Authorization": f"Bearer {admin_token}"}
    email = f"it_trig_{int(time.time() * 1000)}@example.com"

    created = client.post(
        "/usuarios",
        headers=headers,
        json={
            "nombre": "Before",
            "apellido": "Trigger",
            "correo": email,
            "contrasenia_hasheada": "secret123",
            "rol": "votante",
        },
    )
    assert created.status_code == 200, created.text
    user_id = created.json()["user"]["id"]

    try:
        patched = client.patch(
            f"/usuarios/{user_id}",
            headers=headers,
            json={"nombre": "After"},
        )
        assert patched.status_code == 200, patched.text
        with SessionLocal() as db:
            db_user = db.query(UserModel).filter_by(id=user_id).one()
            assert db_user.nombre == "After"
            assert db_user.updated_at is not None
    finally:
        client.delete(f"/usuarios/{user_id}", headers=headers)


def test_qr_voting_regression_flow_and_score_update(client: TestClient):
    admin_token = _login(client, "admin@admin.com", "admin")
    viewer_token = _login(client, "visualizador@qr.com", "visualizador")
    email = f"it_vote_{int(time.time() * 1000)}@example.com"

    reg = client.post(
        "/register",
        json={
            "nombre": "Voter",
            "apellido": "Regression",
            "correo": email,
            "contrasenia_hasheada": "vote1234",
            "rol": "votante",
        },
    )
    assert reg.status_code == 200, reg.text
    voter_id = reg.json()["user"]["id"]
    voter_token = reg.json()["token"]["access_token"]

    obras_resp = client.get("/obras?page=1")
    assert obras_resp.status_code == 200
    items = obras_resp.json()["items"]
    assert len(items) >= 2
    obra_id = items[0]["id"]
    other_obra_id = items[1]["id"]
    initial_votes = items[0]["cant_votos"]
    initial_score = items[0]["puntaje_total"]

    try:
        qr_resp = client.get(
            f"/qr?obra_id={obra_id}",
            headers={"Authorization": f"Bearer {viewer_token}"},
        )
        assert qr_resp.status_code == 200, qr_resp.text
        qr_token = qr_resp.json()["qr_token"]

        verify_resp = client.get(f"/qr/verify?token={qr_token}&obra_id={obra_id}")
        assert verify_resp.status_code == 200
        assert verify_resp.json()["expirado"] is False

        mismatch = client.post(
            "/votos",
            headers={"Authorization": f"Bearer {voter_token}"},
            json={
                "usuario_id": voter_id,
                "obra_id": other_obra_id,
                "estrellas": 5,
                "qr_token": qr_token,
            },
        )
        assert mismatch.status_code == 401

        vote_resp = client.post(
            "/votos",
            headers={"Authorization": f"Bearer {voter_token}"},
            json={
                "usuario_id": voter_id,
                "obra_id": obra_id,
                "estrellas": 5,
                "qr_token": qr_token,
            },
        )
        assert vote_resp.status_code == 200, vote_resp.text

        dup_resp = client.post(
            "/votos",
            headers={"Authorization": f"Bearer {voter_token}"},
            json={
                "usuario_id": voter_id,
                "obra_id": obra_id,
                "estrellas": 4,
                "qr_token": qr_token,
            },
        )
        assert dup_resp.status_code == 409

        with SessionLocal() as db:
            updated_obra = db.query(ObrasModel).filter_by(id=obra_id).one()
            assert updated_obra.cant_votos == initial_votes + 1
            assert updated_obra.puntaje_total == initial_score + 5

        patched = client.patch(
            f"/votos/{voter_id}/{obra_id}",
            headers={"Authorization": f"Bearer {voter_token}"},
            json={"estrellas": 3},
        )
        assert patched.status_code == 200, patched.text
        with SessionLocal() as db:
            updated_obra = db.query(ObrasModel).filter_by(id=obra_id).one()
            assert updated_obra.cant_votos == initial_votes + 1
            assert updated_obra.puntaje_total == initial_score + 3

        deleted = client.delete(
            f"/votos/{voter_id}/{obra_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert deleted.status_code == 200, deleted.text
        with SessionLocal() as db:
            updated_obra = db.query(ObrasModel).filter_by(id=obra_id).one()
            assert updated_obra.cant_votos == initial_votes
            assert updated_obra.puntaje_total == initial_score
    finally:
        client.delete(
            f"/votos/{voter_id}/{obra_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        client.delete(
            f"/usuarios/{voter_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )


def test_deleted_user_removes_vote_from_aggregates(client: TestClient):
    admin_token = _login(client, "admin@admin.com", "admin")
    viewer_token = _login(client, "visualizador@qr.com", "visualizador")
    email = f"it_delvote_{int(time.time() * 1000)}@example.com"

    reg = client.post(
        "/register",
        json={
            "nombre": "Delete",
            "apellido": "Vote",
            "correo": email,
            "contrasenia_hasheada": "delete123",
            "rol": "votante",
        },
    )
    assert reg.status_code == 200, reg.text
    voter_id = reg.json()["user"]["id"]
    voter_token = reg.json()["token"]["access_token"]

    obra = client.get("/obras?page=1").json()["items"][0]
    obra_id = obra["id"]
    initial_votes = obra["cant_votos"]
    initial_score = obra["puntaje_total"]

    qr_token = client.get(
        f"/qr?obra_id={obra_id}",
        headers={"Authorization": f"Bearer {viewer_token}"},
    ).json()["qr_token"]

    vote = client.post(
        "/votos",
        headers={"Authorization": f"Bearer {voter_token}"},
        json={
            "usuario_id": voter_id,
            "obra_id": obra_id,
            "estrellas": 5,
            "qr_token": qr_token,
        },
    )
    assert vote.status_code == 200, vote.text
    with SessionLocal() as db:
        voted_obra = db.query(ObrasModel).filter_by(id=obra_id).one()
        assert voted_obra.cant_votos == initial_votes + 1
        assert voted_obra.puntaje_total == initial_score + 5

    deleted = client.delete(
        f"/usuarios/{voter_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deleted.status_code == 200, deleted.text

    with SessionLocal() as db:
        updated_obra = db.query(ObrasModel).filter_by(id=obra_id).one()
        assert updated_obra.cant_votos == initial_votes
        assert updated_obra.puntaje_total == initial_score


def test_create_obra_ignores_derived_aggregates(client: TestClient):
    admin_token = _login(client, "admin@admin.com", "admin")
    headers = {"Authorization": f"Bearer {admin_token}"}

    autor = client.get("/autores?page=1&size=1").json()["items"][0]
    evento = client.get("/eventos?page=1&size=1").json()["items"][0]
    nombre = f"Obra API {int(time.time() * 1000)}"

    created = client.post(
        "/obras",
        headers=headers,
        json={
            "autor_id": autor["id"],
            "id_edicion": evento["edicion"],
            "nombre_obra": nombre,
            "descripcion": "Creada por test",
            "tecnica": "Madera",
        },
    )
    assert created.status_code == 200, created.text
    obra_id = created.json()["id"]

    patched = client.patch(
        f"/obras/{obra_id}",
        headers=headers,
        json={
            "nombre_obra": nombre + " editada",
            "cant_votos": 999,
            "puntaje_total": 999,
        },
    )
    assert patched.status_code == 200, patched.text

    bad_author = client.patch(
        f"/obras/{obra_id}",
        headers=headers,
        json={"autor_id": 999999},
    )
    assert bad_author.status_code == 404, bad_author.text

    obra = client.get(f"/obras/{obra_id}").json()
    assert obra["nombre_obra"].endswith("editada")
    assert obra["cant_votos"] == 0
    assert obra["puntaje_total"] == 0

    client.delete(f"/obras/{obra_id}", headers=headers)


def test_public_authors_hide_contacts_and_contact_routes_require_admin(client: TestClient):
    autores = client.get("/autores?page=1&size=1")
    assert autores.status_code == 200, autores.text
    first_author = autores.json()["items"][0]
    assert "contactos" not in first_author

    detalle = client.get(f"/autores/{first_author['id']}")
    assert detalle.status_code == 200, detalle.text
    assert "contactos" not in detalle.json()

    assert client.get("/contactos").status_code == 401

    admin_token = _login(client, "admin@admin.com", "admin")
    contactos = client.get(
        "/contactos",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert contactos.status_code == 200, contactos.text


def test_register_rejects_short_password(client: TestClient):
    resp = client.post(
        "/register",
        json={
            "nombre": "Short",
            "apellido": "Password",
            "correo": f"it_short_{int(time.time() * 1000)}@example.com",
            "contrasenia_hasheada": "1234",
            "rol": "votante",
        },
    )
    assert resp.status_code == 422, resp.text


def test_deleted_user_cannot_login(client: TestClient):
    admin_token = _login(client, "admin@admin.com", "admin")
    email = f"it_deleted_{int(time.time() * 1000)}@example.com"
    created = client.post(
        "/usuarios",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "nombre": "Deleted",
            "apellido": "User",
            "correo": email,
            "contrasenia_hasheada": "deleted123",
            "rol": "votante",
        },
    )
    assert created.status_code == 200, created.text
    user_id = created.json()["user"]["id"]

    assert _login(client, email, "deleted123")

    deleted = client.delete(
        f"/usuarios/{user_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert deleted.status_code == 200, deleted.text

    login = client.post(
        "/login",
        json={"correo": email, "contrasenia_hasheada": "deleted123"},
    )
    assert login.status_code == 401, login.text

from types import SimpleNamespace

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.security import dependencies


def build_client(*, identity=None, connection=None):
    app = FastAPI()

    @app.middleware("http")
    async def inject_trusted_test_context(request, call_next):
        if identity is not None:
            request.state.verified_identity = identity
        if connection is not None:
            request.state.db_connection = connection
        return await call_next(request)

    @app.get("/sites/{site_id}")
    def protected(site_id: str, identity=Depends(dependencies.require_permission("dashboard.read"))):
        return {"subject": identity.subject, "site_id": site_id}

    return TestClient(app)


IDENTITY = dependencies.VerifiedIdentity(
    subject="issuer|subject-1",
    issuer="https://identity.example.test",
    audience="orbita-pharma",
    claims={"sub": "issuer|subject-1"},
)
CONNECTION = object()


def test_missing_identity_is_401():
    response = build_client(connection=CONNECTION).get("/sites/site-a")
    assert response.status_code == 401
    assert response.json()["detail"]["code"] == "AUTHENTICATION_REQUIRED"


def test_missing_database_is_503():
    response = build_client(identity=IDENTITY).get("/sites/site-a")
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "AUTHORIZATION_STORE_UNAVAILABLE"


def test_denied_permission_is_403(monkeypatch):
    monkeypatch.setattr(dependencies, "load_authorization_snapshot", lambda *args: None)
    response = build_client(identity=IDENTITY, connection=CONNECTION).get("/sites/site-a")
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "PERMISSION_DENIED"


def test_authorized_request_reaches_route(monkeypatch):
    monkeypatch.setattr(
        dependencies,
        "load_authorization_snapshot",
        lambda *args: SimpleNamespace(verified=True),
    )
    monkeypatch.setattr(dependencies, "is_authorized", lambda *args, **kwargs: True)
    response = build_client(identity=IDENTITY, connection=CONNECTION).get("/sites/site-a")
    assert response.status_code == 200
    assert response.json() == {"subject": IDENTITY.subject, "site_id": "site-a"}


def test_database_failure_fails_closed_with_503(monkeypatch):
    def fail(*args):
        raise RuntimeError("database credentials or SQL details must not leak")

    monkeypatch.setattr(dependencies, "load_authorization_snapshot", fail)
    response = build_client(identity=IDENTITY, connection=CONNECTION).get("/sites/site-a")
    assert response.status_code == 503
    assert response.json()["detail"]["code"] == "AUTHORIZATION_CHECK_FAILED"


def test_factory_rejects_empty_permission():
    with pytest.raises(ValueError):
        dependencies.require_permission("   ")

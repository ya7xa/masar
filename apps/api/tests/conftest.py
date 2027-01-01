"""Test setup: a real PostgreSQL database, migrated with Alembic and seeded once per run.

Set MASAR_TEST_DATABASE_URL to point at an empty database. Never SQLite.
"""

import os
import subprocess
import sys
import time
import uuid
from pathlib import Path

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

ISSUER = "https://id.test.invalid/realms/masar"
os.environ["MASAR_ENVIRONMENT"] = "test"
os.environ["MASAR_DATABASE_URL"] = os.environ.get(
    "MASAR_TEST_DATABASE_URL", "postgresql+asyncpg://masar:masar@localhost:5432/masar_test"
)
os.environ["MASAR_OIDC_ISSUER"] = ISSUER
os.environ["MASAR_OIDC_AUDIENCE"] = "masar-api"

import httpx  # noqa: E402

from app.core.db import get_sessionmaker  # noqa: E402
from app.core.security import jwks_cache  # noqa: E402
from app.main import create_app  # noqa: E402

API_DIR = Path(__file__).resolve().parents[1]
_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
_KID = "test-key"


def _jwks() -> dict:
    jwk = jwt.algorithms.RSAAlgorithm.to_jwk(_KEY.public_key(), as_dict=True)
    jwk.update({"kid": _KID, "use": "sig", "alg": "RS256"})
    return {"keys": [jwk]}


def make_token(
    sub: str | None = None,
    roles: tuple[str, ...] = ("user",),
    mfa: bool = False,
    audience: str = "masar-api",
    issuer: str = ISSUER,
    expires_in: int = 300,
    email: str | None = None,
) -> str:
    now = int(time.time())
    claims = {
        "sub": sub or f"user-{uuid.uuid4()}",
        "iss": issuer,
        "aud": audience,
        "iat": now,
        "exp": now + expires_in,
        "email": email or "person@example.com",
        "realm_access": {"roles": list(roles)},
    }
    if mfa:
        claims["amr"] = ["pwd", "otp"]
    return jwt.encode(claims, _KEY, algorithm="RS256", headers={"kid": _KID})


def auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _run(*args: str) -> None:
    subprocess.run([sys.executable, *args], cwd=API_DIR, check=True, env=os.environ.copy())


@pytest.fixture(scope="session", autouse=True)
def database() -> None:
    _run("-m", "alembic", "downgrade", "base")
    _run("-m", "alembic", "upgrade", "head")
    _run("-m", "seed.load", "--demo")
    jwks_cache.set_static(_jwks())


@pytest.fixture(scope="session")
def app(database: None):  # noqa: ANN201
    return create_app()


@pytest.fixture
async def client(app) -> httpx.AsyncClient:  # noqa: ANN001
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
async def session():  # noqa: ANN201
    async with get_sessionmaker()() as s:
        yield s

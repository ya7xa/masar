"""Bearer-token verification against the OIDC provider's JWKS (Keycloak in this stack).

The browser never holds tokens: the web app's server side keeps them in an HttpOnly session
and forwards the access token to this API. See docs/adr/0004-auth-keycloak-bff.md.
"""

import time
from dataclasses import dataclass, field
from typing import Any, Literal

import httpx
import jwt
from fastapi import Depends, Request

from app.core.config import get_settings
from app.core.errors import AppError

Role = Literal["user", "editor", "reviewer", "admin"]
STAFF_ROLES: frozenset[str] = frozenset({"editor", "reviewer", "admin"})


@dataclass(frozen=True)
class Principal:
    sub: str
    email: str | None
    roles: frozenset[str] = field(default_factory=frozenset)
    mfa: bool = False

    def has(self, role: str) -> bool:
        return role in self.roles or "admin" in self.roles


class JwksCache:
    def __init__(self) -> None:
        self._keys: dict[str, Any] = {}
        self._fetched_at = 0.0
        self._static = False

    def set_static(self, jwks: dict[str, Any]) -> None:
        """Used by tests to install a known key set."""
        self._keys = {k["kid"]: jwt.PyJWK(k).key for k in jwks["keys"]}
        self._static = True

    def clear(self) -> None:
        self._keys = {}
        self._fetched_at = 0.0
        self._static = False

    async def key_for(self, kid: str) -> Any:
        s = get_settings()
        stale = time.monotonic() - self._fetched_at > s.oidc_jwks_cache_seconds
        if not self._static and (kid not in self._keys or stale):
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(s.jwks_url)
                resp.raise_for_status()
                data = resp.json()
            self._keys = {
                k["kid"]: jwt.PyJWK(k).key for k in data.get("keys", []) if k.get("use") != "enc"
            }
            self._fetched_at = time.monotonic()
        if kid not in self._keys:
            raise AppError(401, "unauthenticated")
        return self._keys[kid]


jwks_cache = JwksCache()


async def decode_token(token: str) -> Principal:
    s = get_settings()
    if not s.oidc_issuer:
        raise AppError(401, "unauthenticated")
    try:
        header = jwt.get_unverified_header(token)
        key = await jwks_cache.key_for(header.get("kid", ""))
        claims = jwt.decode(
            token,
            key=key,
            algorithms=["RS256", "ES256"],
            audience=s.oidc_audience,
            issuer=s.oidc_issuer,
            options={"require": ["exp", "iat", "sub", "iss"]},
            leeway=30,
        )
    except AppError:
        raise
    except (jwt.PyJWTError, httpx.HTTPError, KeyError, ValueError) as exc:
        raise AppError(401, "unauthenticated") from exc

    roles = set(claims.get("realm_access", {}).get("roles", []))
    amr = claims.get("amr") or []
    acr = str(claims.get("acr", ""))
    mfa = "otp" in amr or "mfa" in amr or acr in {"2", "mfa"}
    return Principal(
        sub=claims["sub"],
        email=claims.get("email"),
        roles=frozenset(r for r in roles if r in {"user", *STAFF_ROLES}),
        mfa=mfa,
    )


async def optional_principal(request: Request) -> Principal | None:
    auth = request.headers.get("authorization", "")
    if not auth.lower().startswith("bearer "):
        return None
    return await decode_token(auth[7:].strip())


async def require_principal(
    principal: Principal | None = Depends(optional_principal),
) -> Principal:
    if principal is None:
        raise AppError(401, "unauthenticated")
    return principal


def require_role(role: Role):  # noqa: ANN201 - FastAPI dependency factory
    async def _dep(principal: Principal = Depends(require_principal)) -> Principal:
        if not principal.has(role):
            raise AppError(403, "forbidden")
        # Every staff role must have signed in with a second factor.
        if role in STAFF_ROLES and not principal.mfa:
            raise AppError(403, "forbidden", {"reason": "mfa_required"})
        return principal

    return _dep

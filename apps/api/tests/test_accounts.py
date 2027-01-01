from datetime import date, timedelta

import pytest
from sqlalchemy import select, text, update
from sqlalchemy.exc import DBAPIError

from app.modules.audit.models import AuditEvent
from app.modules.content.models import Step
from app.modules.identity.models import AppUser
from app.modules.reminders.models import Notification
from app.modules.reminders.service import enqueue_due, send_pending
from tests.conftest import auth, make_token

PROFILE = {"stage": "idea", "owner_status": "omani", "has_cr": False}


async def test_authenticated_endpoints_need_a_token(client):
    for method, path in [
        ("get", "/api/v1/me"),
        ("get", "/api/v1/plans"),
        ("post", "/api/v1/plans"),
        ("get", "/api/v1/reminders"),
        ("get", "/api/v1/admin/stale"),
    ]:
        r = await getattr(client, method)(path, **({"json": PROFILE} if method == "post" else {}))
        assert r.status_code == 401, path
        assert r.json()["code"] == "unauthenticated"


@pytest.mark.parametrize(
    "token",
    [
        "not-a-jwt",
        make_token(audience="another-app"),
        make_token(issuer="https://evil.invalid/realms/masar"),
        make_token(expires_in=-120),
    ],
)
async def test_bad_tokens_rejected(client, token):
    r = await client.get("/api/v1/me", headers=auth(token))
    assert r.status_code == 401


async def test_token_signed_by_unknown_key_rejected(client):
    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa

    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    forged = jwt.encode(
        {
            "sub": "x",
            "iss": "https://id.test.invalid/realms/masar",
            "aud": "masar-api",
            "iat": 1,
            "exp": 9999999999,
        },
        other,
        algorithm="RS256",
        headers={"kid": "test-key"},
    )
    assert (await client.get("/api/v1/me", headers=auth(forged))).status_code == 401


async def test_save_plan_and_tick_off_a_step(client):
    h = auth(make_token())
    r = await client.post("/api/v1/plans?locale=en", json=PROFILE, headers=h)
    assert r.status_code == 201
    plan = r.json()
    assert plan["outdated"] is False
    r = await client.patch(
        f"/api/v1/plans/{plan['id']}/items/theqa-digital-id", json={"done": True}, headers=h
    )
    assert r.status_code == 200
    step = next(s for s in r.json()["steps"] if s["slug"] == "theqa-digital-id")
    assert step["done"] is True
    assert (
        await client.patch(f"/api/v1/plans/{plan['id']}/items/nope", json={"done": True}, headers=h)
    ).status_code == 404
    assert plan["id"] in (await client.get("/api/v1/plans", headers=h)).json()


async def test_plans_are_private(client):
    owner, other = auth(make_token()), auth(make_token())
    plan = (await client.post("/api/v1/plans", json=PROFILE, headers=owner)).json()
    assert (await client.get(f"/api/v1/plans/{plan['id']}", headers=other)).status_code == 404
    assert (await client.delete(f"/api/v1/plans/{plan['id']}", headers=other)).status_code == 404
    assert (
        await client.patch(
            f"/api/v1/plans/{plan['id']}/items/theqa-digital-id", json={"done": True}, headers=other
        )
    ).status_code == 404
    assert (await client.get(f"/api/v1/plans/{plan['id']}", headers=owner)).status_code == 200
    assert (await client.delete(f"/api/v1/plans/{plan['id']}", headers=owner)).status_code == 204
    assert (await client.get(f"/api/v1/plans/{plan['id']}", headers=owner)).status_code == 404


async def test_idempotency_key_replays_and_detects_misuse(client):
    h = {**auth(make_token()), "Idempotency-Key": "abc-123"}
    first = await client.post("/api/v1/plans", json=PROFILE, headers=h)
    again = await client.post("/api/v1/plans", json=PROFILE, headers=h)
    assert first.status_code == again.status_code == 201
    assert first.json()["id"] == again.json()["id"]
    clash = await client.post("/api/v1/plans", json={"stage": "growing"}, headers=h)
    assert clash.status_code == 409
    assert clash.json()["code"] == "idempotency_mismatch"
    long_key = {**h, "Idempotency-Key": "x" * 200}
    assert (await client.post("/api/v1/plans", json=PROFILE, headers=long_key)).status_code == 422


async def test_saved_plan_flags_content_changes(client, session):
    h = auth(make_token())
    plan = (await client.post("/api/v1/plans", json=PROFILE, headers=h)).json()
    await session.execute(
        update(Step).where(Step.slug == "sanad-help").values(version=Step.version + 1)
    )
    await session.commit()
    try:
        again = (await client.get(f"/api/v1/plans/{plan['id']}", headers=h)).json()
        assert again["outdated"] is True
        assert "sanad-help" in again["changed_steps"]
    finally:
        await session.execute(
            update(Step).where(Step.slug == "sanad-help").values(version=Step.version - 1)
        )
        await session.commit()


async def test_me_profile_export_and_delete(client, session):
    sub = "person-to-delete"
    h = auth(make_token(sub=sub, email="delete.me@example.com"))
    r = await client.patch("/api/v1/me", json={"locale": "en", "profile": PROFILE}, headers=h)
    assert r.json()["locale"] == "en"
    assert r.json()["profile"]["stage"] == "idea"
    r = await client.patch("/api/v1/me", json={"profile": {"stage": "growing"}}, headers=h)
    assert r.json()["profile"]["stage"] == "growing"
    await client.post("/api/v1/plans", json=PROFILE, headers=h)
    await client.post(
        "/api/v1/reminders", json={"title": "Renew CR", "due_on": "2027-06-01"}, headers=h
    )
    await client.post(
        "/api/v1/me/consents", json={"purpose": "reminder_emails", "granted": True}, headers=h
    )
    export = (await client.get("/api/v1/me/export", headers=h)).json()
    assert export["account"]["email"] == "delete.me@example.com"
    assert len(export["plans"]) == 1 and len(export["reminders"]) == 1
    assert export["consents"][0]["granted"] is True

    assert (await client.delete("/api/v1/me", headers=h)).status_code == 204
    assert await session.scalar(select(AppUser).where(AppUser.sub == sub)) is None
    events = list(await session.scalars(select(AuditEvent).where(AuditEvent.actor_sub == sub)))
    actions = {e.action for e in events}
    assert {"me.export", "me.delete", "plan.create", "consent.change"} <= actions
    assert all("delete.me@example.com" not in str(e.details) for e in events)


async def test_reminders_crud_and_ownership(client):
    h, other = auth(make_token()), auth(make_token())
    r = await client.post(
        "/api/v1/reminders",
        json={"title": "Licence renewal", "due_on": "2027-03-01", "remind_days_before": 30},
        headers=h,
    )
    assert r.status_code == 201
    rid = r.json()["id"]
    assert (
        await client.put(
            f"/api/v1/reminders/{rid}",
            json={"title": "x" * 3, "due_on": "2027-03-02"},
            headers=other,
        )
    ).status_code == 404
    r = await client.put(
        f"/api/v1/reminders/{rid}",
        json={"title": "Licence renewal 2", "due_on": "2027-03-02", "remind_days_before": 10},
        headers=h,
    )
    assert r.json()["remind_days_before"] == 10
    assert len((await client.get("/api/v1/reminders", headers=h)).json()) == 1
    assert (await client.delete(f"/api/v1/reminders/{rid}", headers=other)).status_code == 404
    assert (await client.delete(f"/api/v1/reminders/{rid}", headers=h)).status_code == 204
    bad = await client.post(
        "/api/v1/reminders",
        json={"title": "x", "due_on": "2027-01-01", "remind_days_before": 400},
        headers=h,
    )
    assert bad.status_code == 422


class FakeMailer:
    def __init__(self, fail: bool = False) -> None:
        self.sent: list[tuple[str, str]] = []
        self.fail = fail

    def send(self, to: str, subject: str, body: str) -> None:
        if self.fail:
            raise OSError("smtp down")
        self.sent.append((to, subject))


async def test_reminder_emails_respect_consent_and_send_once(client, session):
    today = date(2027, 2, 1)
    due = (today + timedelta(days=5)).isoformat()
    yes = auth(make_token(email="yes@example.com"))
    no = auth(make_token(email="no@example.com"))
    await client.patch("/api/v1/me", json={"locale": "ar"}, headers=yes)
    for h in (yes, no):
        await client.post(
            "/api/v1/reminders",
            json={"title": "تجديد السجل", "due_on": due, "remind_days_before": 7},
            headers=h,
        )
    await client.post(
        "/api/v1/me/consents", json={"purpose": "reminder_emails", "granted": True}, headers=yes
    )
    assert await enqueue_due(session, today) == 1
    assert await enqueue_due(session, today) == 0  # not twice
    failing = FakeMailer(fail=True)
    assert await send_pending(session, failing) == 0
    mailer = FakeMailer()
    assert await send_pending(session, mailer) == 1
    assert mailer.sent[0][0] == "yes@example.com"
    assert "تذكير" in mailer.sent[0][1]
    n = await session.scalar(select(Notification).order_by(Notification.created_at.desc()))
    assert n.status == "sent" and n.attempts == 2


async def test_audit_log_is_append_only(session):
    with pytest.raises(DBAPIError):
        await session.execute(text("UPDATE audit_event SET action = 'x'"))
    await session.rollback()
    with pytest.raises(DBAPIError):
        await session.execute(text("DELETE FROM content_revision"))
    await session.rollback()

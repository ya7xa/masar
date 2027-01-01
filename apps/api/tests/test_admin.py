import copy
import uuid

from sqlalchemy import select

from app.modules.content.models import ContentRevision, Programme
from tests.conftest import auth, make_token

EDITOR = auth(make_token(sub="editor-1", roles=("editor",), mfa=True))
EDITOR2 = auth(make_token(sub="editor-2", roles=("editor",), mfa=True))
REVIEWER = auth(make_token(sub="reviewer-1", roles=("reviewer",), mfa=True))
REVIEWER_AS_AUTHOR = auth(make_token(sub="reviewer-2", roles=("editor", "reviewer"), mfa=True))
ADMIN = auth(make_token(sub="admin-1", roles=("admin",), mfa=True))
NO_MFA = auth(make_token(sub="editor-nomfa", roles=("editor",), mfa=False))
USER = auth(make_token(roles=("user",)))


def payload(slug: str) -> dict:
    return {
        "slug": slug,
        "organisation_slug": "riyada",
        "kind": "grant",
        "max_amount_baisa": 5_000_000,
        "purposes": ["start"],
        "stages": ["idea"],
        "rules": {
            "all": [
                {"field": "owner_status", "op": "eq", "value": "omani", "explain": "omani_owner"}
            ]
        },
        "translations": {
            "ar": {"name": "منحة تجريبية للاختبار", "summary": "ملخص عربي كافٍ للاختبار."},
            "en": {"name": "Test grant", "summary": "An English summary for tests."},
        },
        "sources": [
            {
                "url": f"https://example.org/{slug}",
                "publisher": "Example",
                "title": "Example source",
                "accessed_on": "2027-01-01",
            }
        ],
        "last_verified_at": "2027-01-01",
    }


def new_slug() -> str:
    return f"test-grant-{uuid.uuid4().hex[:8]}"


async def test_roles_and_mfa_enforced(client):
    body = payload(new_slug())
    assert (
        await client.post("/api/v1/admin/programmes", json=body, headers=USER)
    ).status_code == 403
    r = await client.post("/api/v1/admin/programmes", json=body, headers=NO_MFA)
    assert r.status_code == 403 and r.json()["reason"] == "mfa_required"
    assert (await client.get("/api/v1/admin/stale", headers=EDITOR)).status_code == 200


async def test_full_workflow(client, session):
    slug = new_slug()
    r = await client.post("/api/v1/admin/programmes", json=payload(slug), headers=EDITOR)
    assert r.status_code == 201 and r.json()["status"] == "draft"
    # drafts are not public
    assert (await client.get(f"/api/v1/programmes/{slug}")).status_code == 404
    # cannot publish before review
    assert (
        await client.post(f"/api/v1/admin/programmes/{slug}/publish", headers=REVIEWER)
    ).status_code == 409
    assert (await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=EDITOR)).json()[
        "status"
    ] == "in_review"
    assert (
        await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=EDITOR)
    ).status_code == 409
    # reject and resubmit
    assert (await client.post(f"/api/v1/admin/programmes/{slug}/reject", headers=REVIEWER)).json()[
        "status"
    ] == "draft"
    assert (
        await client.post(f"/api/v1/admin/programmes/{slug}/reject", headers=REVIEWER)
    ).status_code == 409
    await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=EDITOR)
    r = await client.post(f"/api/v1/admin/programmes/{slug}/publish", headers=REVIEWER)
    assert r.status_code == 200, r.json()
    assert r.json()["status"] == "published" and r.json()["version"] == 1
    assert r.json()["reviewer_sub"] == "reviewer-1"

    public = await client.get(f"/api/v1/programmes/{slug}?locale=en")
    assert public.json()["name"] == "Test grant"
    hits = (await client.get("/api/v1/search", params={"q": "Test grant", "locale": "en"})).json()
    assert any(h["slug"] == slug for h in hits)
    p = await session.scalar(select(Programme).where(Programme.slug == slug))
    rev = await session.scalar(select(ContentRevision).where(ContentRevision.entity_id == p.id))
    assert rev.version == 1 and rev.snapshot["translations"]["en"]["name"] == "Test grant"

    # edit a published programme: live page is unchanged until the edit is published
    edited = copy.deepcopy(payload(slug))
    edited["translations"]["en"]["name"] = "Test grant (renamed)"
    assert (
        await client.put(f"/api/v1/admin/programmes/{slug}", json=edited, headers=EDITOR2)
    ).status_code == 200
    public = await client.get(f"/api/v1/programmes/{slug}?locale=en")
    assert public.json()["name"] == "Test grant"
    await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=EDITOR2)
    r = await client.post(f"/api/v1/admin/programmes/{slug}/publish", headers=REVIEWER)
    assert r.json()["version"] == 2
    public = await client.get(f"/api/v1/programmes/{slug}?locale=en")
    assert public.json()["name"] == "Test grant (renamed)"

    listing = (await client.get("/api/v1/admin/programmes", headers=EDITOR)).json()
    assert any(x["slug"] == slug for x in listing)

    # archive hides it from the public and from search
    assert (
        await client.post(f"/api/v1/admin/programmes/{slug}/archive", headers=EDITOR)
    ).status_code == 403
    assert (await client.post(f"/api/v1/admin/programmes/{slug}/archive", headers=ADMIN)).json()[
        "status"
    ] == "archived"
    assert (await client.get(f"/api/v1/programmes/{slug}")).status_code == 404


async def test_author_cannot_review_own_work(client):
    slug = new_slug()
    await client.post("/api/v1/admin/programmes", json=payload(slug), headers=REVIEWER_AS_AUTHOR)
    await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=REVIEWER_AS_AUTHOR)
    r = await client.post(f"/api/v1/admin/programmes/{slug}/publish", headers=REVIEWER_AS_AUTHOR)
    assert r.status_code == 409 and r.json()["code"] == "reviewer_must_differ"


async def test_publish_requires_both_languages_and_a_source(client):
    slug = new_slug()
    body = payload(slug)
    del body["translations"]["ar"]
    await client.post("/api/v1/admin/programmes", json=body, headers=EDITOR)
    await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=EDITOR)
    r = await client.post(f"/api/v1/admin/programmes/{slug}/publish", headers=REVIEWER)
    assert r.json()["code"] == "translation_incomplete"

    slug = new_slug()
    body = payload(slug)
    body["sources"] = []
    await client.post("/api/v1/admin/programmes", json=body, headers=EDITOR)
    await client.post(f"/api/v1/admin/programmes/{slug}/submit", headers=EDITOR)
    r = await client.post(f"/api/v1/admin/programmes/{slug}/publish", headers=REVIEWER)
    assert r.json()["code"] == "source_required"


async def test_invalid_payloads(client):
    slug = new_slug()
    bad_rules = payload(slug)
    bad_rules["rules"] = {
        "all": [{"field": "civil_id", "op": "eq", "value": 1, "explain": "omani_owner"}]
    }
    r = await client.post("/api/v1/admin/programmes", json=bad_rules, headers=EDITOR)
    assert r.status_code == 422 and r.json()["reason"] == "invalid_rules"

    bad_org = payload(new_slug())
    bad_org["organisation_slug"] = "nobody"
    r = await client.post("/api/v1/admin/programmes", json=bad_org, headers=EDITOR)
    assert r.json()["reason"] == "unknown_organisation"

    bad_range = payload(new_slug())
    bad_range["min_amount_baisa"] = 10_000_000
    r = await client.post("/api/v1/admin/programmes", json=bad_range, headers=EDITOR)
    assert r.json()["reason"] == "amount_range"

    dup = payload("development-bank-micro-loans")
    r = await client.post("/api/v1/admin/programmes", json=dup, headers=EDITOR)
    assert r.status_code == 409

    ok = payload(slug)
    await client.post("/api/v1/admin/programmes", json=ok, headers=EDITOR)
    renamed = payload("another-slug")
    r = await client.put(f"/api/v1/admin/programmes/{slug}", json=renamed, headers=EDITOR)
    assert r.json()["reason"] == "slug_immutable"
    assert (
        await client.put(
            "/api/v1/admin/programmes/missing", json=payload("missing"), headers=EDITOR
        )
    ).status_code == 404


async def test_stale_queue_lists_unverified_items(client, session):
    from datetime import date

    from app.modules.admin.service import stale

    items = await stale(session, date(2027, 6, 1), 90)
    assert any(i.slug == "development-bank-micro-loans" for i in items)
    assert all(i.days_since_verified is None or i.days_since_verified > 90 for i in items)
    fresh = await stale(session, date(2027, 1, 2), 90)
    assert not any(i.slug == "development-bank-micro-loans" for i in fresh)

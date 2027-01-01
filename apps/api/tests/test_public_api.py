import uuid

import pytest
from sqlalchemy import text

from app.core.arabic import normalize
from app.core.ids import uuid7
from app.modules.content.models import Step
from app.modules.plans.schemas import Profile
from app.modules.plans.service import select_steps

OMR = 1000


async def test_health(client):
    assert (await client.get("/healthz")).json() == {"status": "ok"}
    assert (await client.get("/readyz")).json() == {"status": "ready"}


async def test_security_headers(client):
    r = await client.get("/api/v1/sectors")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert "x-request-id" in r.headers


async def test_reference_data_in_both_languages(client):
    ar = (await client.get("/api/v1/governorates", headers={"Accept-Language": "ar"})).json()
    en = (await client.get("/api/v1/governorates?locale=en")).json()
    assert len(ar) == 11
    assert ar[0]["name"] == "مسقط"
    assert en[0]["name"] == "Muscat"
    sectors = (await client.get("/api/v1/sectors?locale=en")).json()
    assert any(s["code"] == "crafts_creative" for s in sectors)


async def test_problem_details_are_translated(client):
    r = await client.get("/api/v1/programmes/nope", headers={"Accept-Language": "ar"})
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/problem+json")
    body = r.json()
    assert body["code"] == "not_found"
    assert body["title"] == "لم نعثر على ما تبحث عنه."
    r = await client.get("/api/v1/programmes/nope?locale=en")
    assert r.json()["title"] == "We could not find that."


async def test_validation_error_shape(client):
    r = await client.post("/api/v1/assessments", json={"stage": "bogus"})
    assert r.status_code == 422
    assert r.json()["code"] == "validation_error"
    assert r.json()["errors"]


async def test_unknown_profile_fields_rejected(client):
    r = await client.post("/api/v1/assessments", json={"civil_id": "12345678"})
    assert r.status_code == 422


async def test_payload_too_large(client):
    r = await client.post(
        "/api/v1/assessments",
        content=b"{" + b" " * 70_000 + b"}",
        headers={"content-type": "application/json"},
    )
    assert r.status_code == 413


async def test_every_published_programme_has_sources_and_both_languages(client):
    for loc in ("ar", "en"):
        items = (await client.get(f"/api/v1/programmes?locale={loc}")).json()["items"]
        assert len(items) >= 5
        for p in items:
            assert p["sources"], p["slug"]
            assert p["name"] and p["summary"]
            assert p["last_verified_at"]


async def test_programme_detail(client):
    r = await client.get("/api/v1/programmes/development-bank-micro-loans?locale=en")
    assert r.status_code == 200
    p = r.json()
    assert p["max_amount_baisa"] == 20_000 * OMR
    assert p["organisation"]["slug"] == "development-bank"


async def test_programme_list_filters(client):
    loans = (await client.get("/api/v1/programmes?kind=loan")).json()["items"]
    assert loans and all(p["kind"] == "loan" for p in loans)
    islamic = (await client.get("/api/v1/programmes?islamic_only=true")).json()["items"]
    assert [p["slug"] for p in islamic] == ["riyada-bank-cooperation-programme"]


# ---------- guided start -> plan ----------


def slugs(plan):
    return [s["slug"] for s in plan["steps"]]


async def test_plan_for_omani_founder_without_cr(client):
    r = await client.post(
        "/api/v1/assessments?locale=en",
        json={
            "stage": "idea",
            "owner_status": "omani",
            "has_cr": False,
            "has_riyada_card": False,
            "funding_purpose": "start",
            "funding_need_baisa": 10_000 * OMR,
        },
    )
    assert r.status_code == 200
    plan = r.json()
    order = slugs(plan)
    for s in (
        "theqa-digital-id",
        "choose-activity-and-name",
        "commercial-registration",
        "activity-licences",
        "riyada-card",
        "explore-funding",
    ):
        assert s in order
    assert "foreign-investor-account" not in order
    assert "data-protection-basics" not in order  # idea stage
    assert "tender-readiness" not in order
    # dependencies first
    assert order.index("theqa-digital-id") < order.index("choose-activity-and-name")
    assert order.index("choose-activity-and-name") < order.index("commercial-registration")
    assert order.index("commercial-registration") < order.index("activity-licences")
    assert order.index("commercial-registration") < order.index("riyada-card")
    # positions are 1..n and every step carries sources
    assert [s["position"] for s in plan["steps"]] == list(range(1, len(order) + 1))
    assert all(s["sources"] for s in plan["steps"])
    assert plan["funding"]
    assert all(f["outcome"] != "unlikely" for f in plan["funding"])


async def test_plan_for_foreign_investor(client):
    plan = (
        await client.post(
            "/api/v1/assessments", json={"owner_status": "foreign_investor", "has_cr": False}
        )
    ).json()
    order = slugs(plan)
    assert "foreign-investor-account" in order
    assert "theqa-digital-id" not in order
    assert "riyada-card" not in order
    assert order.index("foreign-investor-account") < order.index("choose-activity-and-name")


async def test_plan_for_existing_business(client):
    plan = (
        await client.post(
            "/api/v1/assessments",
            json={
                "stage": "operating",
                "owner_status": "omani",
                "has_cr": True,
                "has_riyada_card": True,
                "funding_purpose": "contract",
            },
        )
    ).json()
    order = slugs(plan)
    assert "commercial-registration" not in order
    assert "choose-activity-and-name" not in order
    assert "riyada-card" not in order
    assert "data-protection-basics" in order
    assert "tender-readiness" in order
    # a dependency that is not in the plan does not block its dependants
    assert "activity-licences" in order


async def test_skipping_every_question_still_gives_a_plan(client):
    plan = (await client.post("/api/v1/assessments", json={})).json()
    assert len(plan["steps"]) >= 8
    assert plan["profile"]["stage"] is None


async def test_plan_is_arabic_by_default(client):
    plan = (await client.post("/api/v1/assessments", json={"owner_status": "omani"})).json()
    assert plan["locale"] == "ar"
    theqa = next(s for s in plan["steps"] if s["slug"] == "theqa-digital-id")
    assert "ثقة" in theqa["title"]


def _step(slug, sort, deps=()):
    s = Step(id=uuid7(), slug=slug, sort_order=sort, applies_if={}, version=1)
    s.depends_on = list(deps)
    return s


def test_select_steps_orders_by_dependency_then_sort_order():
    a = _step("a", 50)
    b = _step("b", 10, [a])
    c = _step("c", 5)
    assert [s.slug for s in select_steps([b, a, c], Profile())] == ["c", "a", "b"]


def test_select_steps_detects_cycles():
    from app.core.errors import AppError

    a = _step("a", 1)
    b = _step("b", 2, [a])
    a.depends_on = [b]
    with pytest.raises(AppError):
        select_steps([a, b], Profile())


# ---------- funding finder ----------


async def match(client, profile=None, filters=None, locale="en"):
    r = await client.post(
        f"/api/v1/funding/matches?locale={locale}",
        json={"profile": profile or {}, "filters": filters or {}},
    )
    assert r.status_code == 200
    return {m["programme"]["slug"]: m for m in r.json()}


async def test_amount_above_limit_is_unlikely_with_reason(client):
    m = await match(client, {"funding_need_baisa": 30_000 * OMR})
    micro = m["development-bank-micro-loans"]
    assert micro["outcome"] == "unlikely"
    assert micro["failed"][0]["field"] == "funding_need_baisa"
    assert "upper limit" in micro["failed"][0]["explanation"]
    assert m["development-bank-sme-loans"]["outcome"] == "possible"


async def test_missing_amount_is_listed_as_missing(client):
    m = await match(client, {})
    assert any(
        c["field"] == "funding_need_baisa" for c in m["development-bank-micro-loans"]["missing"]
    )


async def test_card_requirement(client):
    no_card = await match(client, {"has_riyada_card": False})
    assert no_card["riyada-plus-electricity-support"]["outcome"] == "unlikely"
    card = await match(client, {"has_riyada_card": True})
    plus = card["riyada-plus-electricity-support"]
    assert plus["outcome"] == "possible"  # criteria not fully verified, so never "likely"
    assert plus["notes"]
    assert plus["decided_by"]


async def test_never_says_likely_for_unverified_criteria(client):
    m = await match(
        client,
        {
            "stage": "growing",
            "funding_need_baisa": 1000 * OMR,
            "has_riyada_card": True,
            "completed_riyada_readiness": True,
        },
    )
    assert all(x["outcome"] != "likely" for x in m.values())


async def test_filters(client):
    m = await match(client, filters={"islamic_only": True})
    assert list(m) == ["riyada-bank-cooperation-programme"]
    m = await match(client, filters={"kinds": ["equity"]})
    assert list(m) == ["future-fund-oman"]
    m = await match(client, filters={"purpose": "contract"})
    assert "riyada-tender-financing" in m and "licensed-crowdfunding" not in m
    m = await match(client, {"has_riyada_card": False}, filters={"include_unlikely": False})
    assert "riyada-plus-electricity-support" not in m


async def test_results_sorted_likely_possible_unlikely(client):
    r = await client.post(
        "/api/v1/funding/matches", json={"profile": {"funding_need_baisa": 300_000 * OMR}}
    )
    order = {"likely": 0, "possible": 1, "unlikely": 2}
    outcomes = [order[m["outcome"]] for m in r.json()]
    assert outcomes == sorted(outcomes)


async def test_explanations_in_arabic(client):
    m = await match(client, {"has_riyada_card": False}, locale="ar")
    assert "بطاقة ريادة" in m["riyada-plus-electricity-support"]["failed"][0]["explanation"]


# ---------- guide, directory, search ----------


async def test_articles(client):
    items = (await client.get("/api/v1/articles?locale=en")).json()["items"]
    assert {a["category"] for a in items} == {"plan", "launch", "manage", "grow"}
    grow = (await client.get("/api/v1/articles?category=grow")).json()["items"]
    assert all(a["category"] == "grow" for a in grow)
    a = (await client.get("/api/v1/articles/riyada-entrepreneurship-card?locale=ar")).json()
    assert a["body_md"].startswith("## الجواب المختصر")
    assert a["sources"]
    assert (await client.get("/api/v1/articles/missing")).status_code == 404


async def test_organisations(client):
    orgs = (await client.get("/api/v1/organisations?locale=en")).json()
    riyada = next(o for o in orgs if o["slug"] == "riyada")
    assert riyada["website_url"] is None
    assert riyada["needs_verification"]


async def test_centres_demo_rows_are_labelled(client):
    rows = (await client.get("/api/v1/centres?governorate=muscat&locale=en")).json()
    assert rows and all(r["is_demo"] for r in rows)
    assert "example" in rows[0]["name"].lower()
    assert (await client.get("/api/v1/centres?kind=incubator")).json()[0]["kind"] == "incubator"


async def test_centres_hide_demo_rows_in_production(client, monkeypatch):
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "environment", "production")
    assert (await client.get("/api/v1/centres")).json() == []


@pytest.mark.parametrize(
    "q",
    ["بطاقة ريادة", "بطاقه رياده", "رياده", "تمويل", "قروض", "السجل التجاري", "ثقه", "تمو"],
)
async def test_arabic_search_tolerates_spelling(client, q):
    hits = (await client.get("/api/v1/search", params={"q": q, "locale": "ar"})).json()
    assert hits, q


@pytest.mark.parametrize("q", ["Riyada card", "loan", "commercial registration", "crowdfund"])
async def test_english_search(client, q):
    hits = (await client.get("/api/v1/search", params={"q": q, "locale": "en"})).json()
    assert hits, q


async def test_search_ranks_title_match_first(client):
    hits = (await client.get("/api/v1/search", params={"q": "بطاقة ريادة", "locale": "ar"})).json()
    assert hits[0]["slug"] in {"riyada-card", "riyada-entrepreneurship-card"}


async def test_search_ignores_operators_and_short_queries(client):
    assert (await client.get("/api/v1/search", params={"q": "a"})).json() == []
    r = await client.get("/api/v1/search", params={"q": "loan & | ! :* ( )", "locale": "en"})
    assert r.status_code == 200


@pytest.mark.parametrize(
    "raw",
    [
        "إِنْشَاءُ مؤسّسة",
        "مدرسة",
        "الأمير",
        "آمنة ٢٠٢٦",
        "مستشفى",
        "كـــتاب",
        "ﻻ",
        "  a  B ",
        "سؤال",
        "شاطئ",
    ],
)
async def test_python_and_sql_normalisation_agree(session, raw):
    sql = (await session.execute(text("SELECT masar_normalize(:t)"), {"t": raw})).scalar_one()
    assert sql == normalize(raw)


def test_uuid7_is_time_ordered_and_versioned():
    ids = [uuid7() for _ in range(50)]
    assert all(i.version == 7 for i in ids)
    assert ids == sorted(ids, key=lambda u: u.int >> 80)
    assert isinstance(ids[0], uuid.UUID)


async def test_metrics_use_route_templates_not_raw_ids(client):
    await client.get("/api/v1/programmes/development-bank-micro-loans")
    body = (await client.get("/metrics")).text
    assert '/programmes/{slug}"' in body
    assert "development-bank-micro-loans" not in body

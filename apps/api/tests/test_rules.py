import pytest
from pydantic import ValidationError

from app.modules.funding.rules import (
    AllGroup,
    AnyGroup,
    Condition,
    evaluate,
    outcome_for,
    parse_rules,
)


def cond(field: str, op: str, value=None, required: bool = True, explain: str = "needs_cr"):
    return {"field": field, "op": op, "value": value, "required": required, "explain": explain}


@pytest.mark.parametrize(
    ("op", "actual", "value", "expected"),
    [
        ("eq", "omani", "omani", "passed"),
        ("eq", "resident", "omani", "failed"),
        ("ne", "resident", "omani", "passed"),
        ("ne", "omani", "omani", "failed"),
        ("in", "idea", ["idea", "starting"], "passed"),
        ("in", "growing", ["idea"], "failed"),
        ("not_in", "growing", ["idea"], "passed"),
        ("not_in", "idea", ["idea"], "failed"),
        ("gte", 10, 10, "passed"),
        ("gte", 9, 10, "failed"),
        ("lte", 10, 10, "passed"),
        ("lte", 11, 10, "failed"),
        ("gt", 11, 10, "passed"),
        ("gt", 10, 10, "failed"),
        ("lt", 9, 10, "passed"),
        ("lt", 10, 10, "failed"),
        ("is_true", True, None, "passed"),
        ("is_true", False, None, "failed"),
        ("is_false", False, None, "passed"),
        ("is_false", True, None, "failed"),
        ("exists", "x", None, "passed"),
    ],
)
def test_operators(op, actual, value, expected):
    field = (
        "funding_need_baisa"
        if isinstance(actual, int) and not isinstance(actual, bool)
        else ("has_cr" if isinstance(actual, bool) else "stage")
    )
    ev = evaluate({"all": [cond(field, op, value)]}, {field: actual})
    assert ev.status == expected
    assert ev.checks[0].status == expected


def test_missing_answer_is_unknown_not_failed():
    ev = evaluate({"all": [cond("has_cr", "is_true")]}, {})
    assert ev.status == "unknown"


def test_exists_on_missing_fails():
    ev = evaluate({"all": [cond("has_cr", "exists")]}, {})
    assert ev.status == "failed"


def test_type_mismatch_is_unknown():
    ev = evaluate({"all": [cond("funding_need_baisa", "gte", 5)]}, {"funding_need_baisa": "abc"})
    assert ev.status == "unknown"


def test_not_required_failure_never_excludes():
    ev = evaluate({"all": [cond("stage", "eq", "growing", required=False)]}, {"stage": "idea"})
    assert ev.status == "unknown"


def test_empty_rules_pass():
    assert evaluate({}, {}).status == "passed"
    assert evaluate(None, {}).status == "passed"


def test_all_group_failed_beats_unknown():
    rules = {"all": [cond("has_cr", "is_true"), cond("stage", "eq", "idea")]}
    assert evaluate(rules, {"stage": "growing"}).status == "failed"
    assert evaluate(rules, {"stage": "idea"}).status == "unknown"
    assert evaluate(rules, {"stage": "idea", "has_cr": True}).status == "passed"


def test_any_group():
    rules = {"any": [cond("has_cr", "is_true"), cond("stage", "eq", "idea")]}
    assert evaluate(rules, {"stage": "idea"}).status == "passed"
    assert evaluate(rules, {"stage": "growing", "has_cr": False}).status == "failed"
    assert evaluate(rules, {"stage": "growing"}).status == "unknown"


def test_nested_groups():
    rules = {
        "all": [
            {"any": [cond("has_cr", "is_true"), cond("stage", "eq", "idea")]},
            cond("owner_status", "eq", "omani", explain="omani_owner"),
        ]
    }
    ev = evaluate(rules, {"stage": "idea", "owner_status": "omani"})
    assert ev.status == "passed"
    assert len(ev.checks) == 3


def test_parse_accepts_single_condition_and_model_instances():
    node = parse_rules(cond("has_cr", "is_true"))
    assert isinstance(node, Condition)
    assert evaluate(node, {"has_cr": True}).status == "passed"
    assert isinstance(parse_rules({"any": [cond("has_cr", "is_true")]}), AnyGroup)
    assert isinstance(parse_rules({}), AllGroup)


@pytest.mark.parametrize(
    "bad",
    [
        {"all": [cond("civil_id", "eq", "1")]},  # unknown field
        {"all": [cond("has_cr", "regex", "x")]},  # unknown operator
        {"all": [cond("has_cr", "is_true", explain="free text")]},  # untranslated explanation
        {"all": [{**cond("has_cr", "is_true"), "extra": 1}]},  # unexpected key
        {"any": []},  # empty any
        {"__import__": "os"},
    ],
)
def test_rejects_invalid_rules(bad):
    with pytest.raises((ValidationError, ValueError)):
        parse_rules(bad)


def test_rejects_deep_nesting():
    rules: dict = cond("has_cr", "is_true")
    for _ in range(4):
        rules = {"all": [rules]}
    with pytest.raises(ValueError):
        parse_rules(rules)


def test_outcomes():
    passed = evaluate({}, {})
    unknown = evaluate({"all": [cond("has_cr", "is_true")]}, {})
    failed = evaluate({"all": [cond("has_cr", "is_true")]}, {"has_cr": False})
    assert outcome_for(passed, rules_verified=True) == "likely"
    assert outcome_for(passed, rules_verified=False) == "possible"
    assert outcome_for(unknown, rules_verified=True) == "possible"
    assert outcome_for(failed, rules_verified=True) == "unlikely"

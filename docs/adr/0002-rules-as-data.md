# ADR 0002: Eligibility and plan conditions are data, evaluated deterministically

**Decision.** Programme eligibility and plan-step conditions are JSON (`all`/`any` groups of `{field, op, value, required, explain}`), validated by a Pydantic schema with allow-listed fields, operators and explanation keys, and at most 4 levels deep. `app/modules/funding/rules.py` evaluates them to passed / failed / unknown. Stored on the programme row (`rules` JSONB) rather than a normalised `eligibility_rule` table, because rules are always read and published together with their programme and versioned with it.

**Consequences.**
- Editors change rules without a deploy; invalid rules are rejected at save time.
- Unanswered questions give "unknown", never "failed". Non-required conditions cannot exclude.
- Outcome is never "likely" when `rules_verified` is false. We never say "eligible".
- Explanations come from a translated registry, so every reason exists in Arabic and English.
- The engine is pure and has 100% branch coverage (CI gate).

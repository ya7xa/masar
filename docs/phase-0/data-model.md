# Data model

```mermaid
erDiagram
  GOVERNORATE ||--o{ WILAYAT : contains
  GOVERNORATE ||--o{ SUPPORT_CENTRE : locates
  ORGANISATION ||--o{ PROGRAMME : offers
  ORGANISATION ||--o{ STEP : "is responsible for"
  ORGANISATION ||--o{ SUPPORT_CENTRE : runs
  PROGRAMME ||--|{ PROGRAMME_TRANSLATION : "ar + en"
  STEP ||--|{ STEP_TRANSLATION : "ar + en"
  ARTICLE ||--|{ ARTICLE_TRANSLATION : "ar + en"
  ORGANISATION ||--|{ ORGANISATION_TRANSLATION : "ar + en"
  SUPPORT_CENTRE ||--|{ SUPPORT_CENTRE_TRANSLATION : "ar + en"
  SOURCE }o--o{ PROGRAMME : supports
  SOURCE }o--o{ STEP : supports
  SOURCE }o--o{ ARTICLE : supports
  SOURCE }o--o{ ORGANISATION : supports
  STEP }o--o{ STEP : "depends on"
  CONTENT_REVISION }o--|| PROGRAMME : "snapshots (immutable)"
  APP_USER ||--o| BUSINESS_PROFILE : has
  APP_USER ||--o{ CONSENT_RECORD : gives
  APP_USER ||--o{ PLAN : saves
  PLAN ||--|{ PLAN_ITEM : lists
  PLAN_ITEM }o--|| STEP : "points at (with version)"
  APP_USER ||--o{ REMINDER : sets
  REMINDER ||--o{ NOTIFICATION : produces
  APP_USER ||--o{ IDEMPOTENCY_KEY : uses
  AUDIT_EVENT }o--o| APP_USER : "actor sub (no FK)"
  SEARCH_DOCUMENT }o--|| PROGRAMME : indexes
```

## Rules
- UUIDv7 keys, `timestamptz` in UTC, foreign keys and check constraints in the database.
- Money is integer **baisa** (`BIGINT`); displayed as OMR with three decimals.
- Public text lives in `*_translation` tables keyed by `locale` (`ar`, `en`). Publishing fails unless both exist.
- Every publishable table carries `status`, `version`, `author_sub`, `reviewer_sub` (must differ, enforced by a CHECK), `published_at`, `last_verified_at`, and `needs_verification` notes.
- Published versions are snapshotted in `content_revision`. Plans store `step_version` and the programme versions they were built from, so the person is told when something changed.
- Eligibility and step conditions are JSON validated by a schema (`app/modules/funding/rules.py`): `{field, op, value, required, explain}` inside `all` / `any` groups, at most 4 levels. Never `eval`.
- `audit_event` and `content_revision` are append-only: a trigger blocks UPDATE/DELETE for every role, and the runtime role has no UPDATE/DELETE grant.
- `search_document` holds generated, normalised columns (`masar_normalize`) with GIN full-text and trigram indexes.
- Civil ID numbers and ID copies are never stored.

Wilayat reference data is deliberately empty until loaded from an official list (NEEDS_VERIFICATION).

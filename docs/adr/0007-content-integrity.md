# ADR 0007: Content integrity and editorial workflow

**Decision.**
- Every fact links to `source` rows (URL, publisher, title, date accessed, verifier, official flag) and carries `last_verified_at`. Unknown facts stay empty with a `needs_verification` note, shown to users as "still being verified".
- Workflow: draft → in_review → published (or back to draft), archive by admin only. Edits to a published programme are held in `pending` so the live page never shows unreviewed text.
- Publishing requires both languages, at least one source, and a reviewer who is not the author (API check + DB CHECK constraint).
- Each publish writes an immutable `content_revision` snapshot and reindexes search.
- A stale queue lists anything not verified for 90 days.
- Demo records (`is_demo`) are refused by the loader in production and filtered from responses there.

**Build status.** Workflow API is implemented for programmes. Steps, articles and centres are edited through the seed loader for now; extending the same workflow to them is Phase 3.

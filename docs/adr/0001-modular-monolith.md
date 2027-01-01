# ADR 0001: Modular monolith, one PostgreSQL

**Status:** accepted · **Date:** 2027-01-01

**Decision.** One FastAPI service split into modules (`identity`, `plans`, `funding`, `content`, `directory`, `search`, `reminders`, `admin`, `audit`, `reference`). Each has router, schemas, service and models; routers hold no business logic. One PostgreSQL holds data, search and (later) embeddings.

**Why.** Small team, one server, low traffic at launch. Microservices would add network failure modes, deployments and on-call load with no benefit yet.

**Revisit when** (measured, not guessed):
- Kubernetes: more than 3 app servers, or zero-downtime needs that Compose rollbacks cannot meet.
- A separate service: one module needs a different scaling profile, e.g. the AI assistant exceeds 30% of API CPU.
- Kafka or a broker: more than 50 background jobs per second, or a second consumer of the same events.
- A search engine: search p95 above 200 ms at 95th-percentile load, or more than ~200,000 documents.

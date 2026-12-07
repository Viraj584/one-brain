# One-Brain Software Engineering & Systems Playbook (`SE-*`)

Production-grade engineering standards, decision matrices, checklists, and anti-patterns consulted across every One-Brain wave. Cite rule IDs (`SE-ARCH-01`, `SE-SEC-04`, etc.) directly in Wave-1 specs, Wave-2 worker contracts, and Wave-3 cross-model audit findings.

**Companion references:** [routing-matrix.md](./routing-matrix.md) (tier assignment & failover) · [collective-memory-and-tokens.md](./collective-memory-and-tokens.md) (shared memory & token budgets) · [awesome-dev-resources.md](./awesome-dev-resources.md) (vetted libraries & references) · [plan-schema.md](./plan-schema.md) (DAG contracts).

## Quick Consultation Map by Wave & Tier

| Wave / Activity | Primary Agents | Mandatory Sections to Consult |
| :--- | :--- | :--- |
| **Wave 1 — Architecture, RFCs & Contracts** | `codex`, `tier1` (`gemini`, `qwen`, `kiro`, `copilot`) | `SE-ARCH`, `SE-API`, `SE-DB`, `SE-SEC` |
| **Wave 2 — Backend, Data & Infra Build** | `tier2` (`opencode`, `kilo`, `cline`, `goose`, `aider`), `codex` | `SE-API`, `SE-DB`, `SE-TEST`, `SE-OPS`, `SE-GIT` |
| **Wave 2 — 2D/3D/AI Frontend Build** | `agy` (`ui-forge`), `kimi` (`ui-forge` + `threejs-*`) | `SE-UI`, `SE-API`, `SE-SEC`, `SE-TEST` |
| **Wave 3 — Cross-Model Audit & Security Gate** | `cursor` (`grok`), cross-family `tier1` | `SE-SEC`, `SE-DB`, `SE-ARCH`, `SE-GIT`, `SE-TEST` |
| **Incident / Regression / Perf Triage** | `cursor`, `codex`, `tier1` | `SE-DEBUG`, `SE-DB`, `SE-OPS`, `SE-TEST` |

---

## 1. System Architecture & Distributed Systems (`SE-ARCH`)

### `SE-ARCH-01` — Modular Monolith vs. Microservices Decision Matrix
**Default:** Start with a **Modular Monolith** (single deployable, strict internal module boundaries, shared DB with module-owned schemas/tables). Extract a microservice **only** when >=2 concrete triggers in the right column hold simultaneously.

| Criterion | Choose Modular Monolith | Extract Microservice |
| :--- | :--- | :--- |
| **Team Size & Topology** | 1–30 engineers; shared release cadence | Multiple autonomous teams blocked by shared deploy queue |
| **Scaling Profile** | Uniform CPU/RAM profile across endpoints | Radically skewed bottleneck (e.g., GPU inference, video transcoding, high-fanout ingestion) |
| **Runtime / Language** | Single runtime suffices | Hard requirement for incompatible runtime (e.g., Rust data plane + Python ML worker) |
| **Fault / Security Isolation** | Process-level isolation + rate limits sufficient | Strict PCI/HIPAA blast-radius or untrusted code sandbox boundary |
| **Operational Maturity** | Standard CI/CD, 1–2 data stores | Existing service mesh/tracing, automated canary, on-call SRE coverage |

**Anti-pattern:** Distributed monolith — services sharing mutable database tables, synchronous lockstep deploys, or chained RPC calls >3 hops deep.

### `SE-ARCH-02` — Clean / Hexagonal (Ports & Adapters) Boundaries
Enforce inward-only dependency direction: `Adapters (HTTP, CLI, SQL, Queue) -> Application (Use Cases) -> Domain (Entities, Value Objects, Domain Services)`.
- **Domain core purity:** Zero imports of ORM models, HTTP frameworks, `process.env`, system clocks, or SDK clients inside `domain/`. Inject clock, RNG, repositories, and external gateways through **Port interfaces**.
- **DTO boundary rule:** Never expose persistence entities directly as API responses or accept raw HTTP payloads into domain functions. Map explicitly at the adapter edge.
- **Module encapsulation:** Cross-module calls go through the target module's public facade/port—never query another module's private tables directly.

### `SE-ARCH-03` — Twelve-Factor Production Checklist
- [ ] **Config in env:** All secrets, DSNs, URLs, and feature flags come from environment/secret manager; zero environment-specific branches in code. Validate all required env vars at boot (fail fast).
- [ ] **Stateless processes:** Zero sticky in-memory sessions or local-disk uploads; externalize state to DB, Redis, or object storage (S3/GCS).
- [ ] **Port binding & explicit backing services:** Bind `$PORT` directly; treat DBs/queues/caches as attached resources swapped via connection string only.
- [ ] **Disposability & graceful shutdown:** Fast startup (<10s). On `SIGTERM`/`SIGINT`: mark `/readyz` unhealthy -> stop accepting new connections -> drain in-flight requests/jobs up to a bounded grace timeout (e.g., 25s) -> flush telemetry/DB pools -> exit `0`.
- [ ] **Dev/Prod parity:** Same DB engine & major version locally (Docker Compose/Testcontainers) as production. Never use SQLite to test PostgreSQL-specific SQL/locking.
- [ ] **Logs as event streams:** Write structured JSON to `stdout`/`stderr`; never manage log rotation files inside the app process.

### `SE-ARCH-04` — Distributed Resilience & Consistency Patterns
| Pattern | Rule & Concrete Threshold | Failure Mode Prevented |
| :--- | :--- | :--- |
| **Idempotency Keys** | Require `Idempotency-Key` header on all non-idempotent writes (`POST` payments, orders, webhooks). Store `(key, request_hash, response, status)` with >=24h TTL; return `409 Conflict` if key reused with different payload hash. | Duplicate charges/records on client or network retries. |
| **Timeouts Everywhere** | Set explicit connect + read + total deadlines on every outbound HTTP, DB, RPC, and lock call. Default: connect `2s`, RPC `5s`, DB query `5–10s`. Never use infinite default timeouts. | Thread/connection pool exhaustion during upstream brownouts. |
| **Exponential Backoff + Full Jitter** | `sleep = random(0, min(cap, base * 2^attempt))`, max 3–5 attempts. Retry **only** transient errors (`429`, `502`, `503`, `504`, network reset) on idempotent operations. | Thundering herd / retry storms amplifying outages. |
| **Circuit Breaker** | Trip open after e.g. >=50% failure rate over >=20 calls in 30s; hold open 30s; allow 3 half-open probes before closing. Pair with fallback or fast `503`. | Cascading latency across callers when a dependency is dead. |
| **Bulkheads** | Separate worker pools, connection pools, and queues for critical paths vs. batch/analytics workloads. | Background jobs starving interactive user traffic. |
| **Transactional Outbox** | Write domain mutation + outbox event row in the **same DB transaction**; relay asynchronously to broker with at-least-once delivery + idempotent consumers. | Dual-write drift (DB committed, Kafka/SQS publish failed). |
| **Dead-Letter Queue (DLQ)** | Move poison messages after `N` retries (typically 3–5) to a DLQ with error metadata, alert on DLQ depth >0, and provide a replay script. | Infinite consumer crash loops blocking queue partitions. |
| **Backpressure** | Bound all in-memory queues/channels; reject excess ingress early with `429`/`503` rather than letting heap grow unbounded. | OOM kills under traffic spikes. |

### `SE-ARCH-05` — Caching & Consistency Tradeoffs
- **Cache-Aside (default for read-heavy):** Read cache -> on miss read DB -> populate cache with TTL -> invalidate (delete, don't race-update) on write.
- **Write-Through:** Write to cache + DB synchronously when read-after-write freshness justifies write latency.
- **Stampede protection:** Use single-flight request coalescing (per-key mutex/promise dedupe), randomized TTL jitter (`±10–20%`), or probabilistic early refresh on hot keys.
- **CAP / Consistency rule:** Under network partition, choose **CP** (linearizable/serializable via consensus or primary DB transactions) for money, inventory, auth, and unique constraints; choose **AP** (eventual consistency with conflict resolution/CRDTs or version vectors) for feeds, counters, search indexes, and caches.

### `SE-ARCH-06` — Architecture Decision Record (ADR) Template
Store in `docs/adr/NNNN-short-title.md` for every irreversible or cross-cutting decision:
```markdown
# ADR-NNNN: <Title>
- **Status:** Proposed | Accepted | Superseded by ADR-XXXX
- **Date:** YYYY-MM-DD  |  **Deciders:** <agent/owner>

## Context
Concrete forces, scale/latency/cost constraints, and problem statement.

## Decision
The chosen architecture/technology and exact boundary rules.

## Alternatives Considered
1. Option A — rejected because <measurable tradeoff>.
2. Option B — rejected because <measurable tradeoff>.

## Consequences
Positive outcomes, accepted operational costs, and migration/rollback path.
```

---

## 2. Backend, API & Protocol Engineering (`SE-API`)

### `SE-API-01` — REST Resource & Status Code Contract
- **URLs:** Plural kebab-case nouns representing resources (`/v1/orders/{orderId}/line-items`), never RPC verbs (`/v1/getOrders`, `/v1/createUser`). Use sub-resources or action nouns only when no clean CRUD state transition exists (`POST /v1/orders/{id}/cancellations`).
- **HTTP Method Semantics:** `GET`/`HEAD` (safe, idempotent), `PUT`/`DELETE` (idempotent), `POST` (create/non-idempotent unless `Idempotency-Key` supplied), `PATCH` (partial update; JSON Merge Patch RFC 7396 or JSON Patch RFC 6902).
- **Status Code Matrix:**
  - `200 OK`: Sync read/update with response body.
  - `201 Created`: Resource created; include `Location` header and representation.
  - `204 No Content`: Successful delete or state change with empty body.
  - `400 Bad Request`: Malformed syntax/JSON/type coercion failure.
  - `401 Unauthorized`: Missing, expired, or invalid authentication credentials.
  - `403 Forbidden`: Authenticated identity lacks permission for this resource/action.
  - `404 Not Found`: Resource absent (or intentionally masked `403` to prevent ID enumeration).
  - `409 Conflict`: Unique constraint violation, stale optimistic lock (`ETag`/`If-Match`), or invalid state transition.
  - `422 Unprocessable Content`: Syntactically valid payload failing domain validation rules.
  - `429 Too Many Requests`: Rate limit hit; **must** include `Retry-After`.
  - `500 Internal Server Error`: Unhandled server fault (never leak stack traces/SQL).
  - `503 Service Unavailable`: Overloaded, draining, or upstream circuit open; include `Retry-After` if known.

### `SE-API-02` — RFC 9457 Problem Details Error Envelope
Every `4xx`/`5xx` API response must return `Content-Type: application/problem+json` with a consistent shape and correlation ID:
```json
{
  "type": "https://api.example.com/errors/validation-failed",
  "title": "Validation Failed",
  "status": 422,
  "detail": "One or more fields failed validation.",
  "instance": "/v1/orders",
  "request_id": "req_01JXYZ...",
  "errors": [
    { "field": "items[0].quantity", "code": "min_value", "message": "Must be >= 1" }
  ]
}
```

### `SE-API-03` — Pagination, Versioning, Rate Limits & Contract-First
- **Cursor vs. Offset Pagination:**
  - Default to **opaque cursor (keyset) pagination** (`?limit=50&cursor=<base64>`) ordered by deterministic tie-breaker `(created_at DESC, id DESC)`. Stable under inserts/deletes and $O(\log N)$ via index seek.
  - Allow `offset` **only** on small bounded admin tables (<10k rows) requiring arbitrary page jumps.
  - Always enforce a hard `max_limit` (e.g., `100`) and reject or clamp larger values.
- **Versioning:** Major version in URI path (`/v1/...`) for public REST APIs. Non-breaking changes (additive optional fields, new enum values documented as open, new endpoints) stay in the same major version; breaking changes require `/v2/` + `Deprecation` & `Sunset` headers (RFC 8594).
- **Rate-Limit Headers:** Emit IETF standard `RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset` (delta seconds), and `Retry-After` on `429`. Rate-limit by authenticated principal + IP at the edge/gateway.
- **OpenAPI Contract-First:** Lock `openapi.yaml` (3.1) in Wave 1 before parallel Wave-2 backend/frontend workers start. Generate server validators, TypeScript client types, and contract tests directly from the spec.

### `SE-API-04` — GraphQL, gRPC, SSE & WebSockets
| Protocol | Mandatory Engineering Guardrails |
| :--- | :--- |
| **GraphQL** | Batch every resolver foreign-key lookup with per-request **DataLoader** (zero N+1 queries). Enforce max query depth (e.g., `<=7`), complexity/cost budget, persisted queries in prod, and disable introspection on public endpoints unless documented. |
| **gRPC / Protobuf** | Never reuse or change the type of an existing field tag number; mark removed fields `reserved 4, 5; reserved "old_name";`. Use `buf breaking` in CI. Set explicit per-RPC deadlines (`context.WithTimeout`) and map domain errors to canonical gRPC status codes. |
| **SSE (Server-Sent Events)** | Preferred over WebSockets for unidirectional server->client streams (AI token streaming, live dashboards). Send `id:` on every event, support `Last-Event-ID` resume on reconnect, send `: heartbeat\n\n` every `15–30s` to prevent proxy idle drops, disable reverse-proxy buffering (`X-Accel-Buffering: no`). |
| **WebSockets** | Use only when low-latency bidirectional messaging is required. Authenticate on upgrade (short-lived ticket/cookie, never long-lived JWT in URL query logs), enforce max frame size & per-connection rate limits, run ping/pong heartbeats (`20–30s`), reconnect client-side with exponential backoff + jitter, and clean up subscriptions/timers on `close`. |

---

## 3. Database Design, Indexing & Zero-Downtime Migrations (`SE-DB`)

### `SE-DB-01` — Modeling, Normalization & Deliberate Denormalization
- Start at **3NF** for transactional OLTP schemas: every entity has a clear primary key (`UUIDv7` for time-ordered distributed IDs or `BIGINT GENERATED ALWAYS AS IDENTITY`; avoid random `UUIDv4` as clustered PK on high-write InnoDB/B-tree tables due to page splits).
- Enforce invariants in the database (`NOT NULL`, `UNIQUE`, `FOREIGN KEY`, `CHECK`), not just in application code.
- **Denormalize only with measured evidence:** When a read path needs precomputed aggregates or cross-table snapshots (e.g., `order_total_cents`, `comment_count`), document the exact source of truth and update mechanism (same-transaction trigger/write, materialized view, or outbox worker).
- Store timestamps in **UTC** (`TIMESTAMPTZ`), money in **integer minor units** (`BIGINT` cents + ISO-4217 currency code) or exact `NUMERIC(19,4)`—never IEEE-754 `FLOAT`/`DOUBLE`.

### `SE-DB-02` — Indexing, Query Plans & N+1 Elimination
- **Composite B-Tree Column Order (ESR Rule):** **E**quality predicates first -> **S**ort (`ORDER BY`) columns -> **R**ange (`>`, `<`, `BETWEEN`) predicates last. Example: `WHERE tenant_id = $1 AND status = $2 AND created_at > $3 ORDER BY created_at DESC` -> index `(tenant_id, status, created_at DESC)`.
- **Covering & Partial Indexes:** Use `INCLUDE (col1, col2)` (Postgres) for index-only scans on hot queries; use partial indexes (`WHERE deleted_at IS NULL` or `WHERE status = 'pending'`) to shrink index size by 10–100x.
- **Prevent Index Invalidation:** Never wrap indexed columns in functions (`WHERE LOWER(email) = ...` -> use functional index `ON (LOWER(email))` or `CITEXT`; never `WHERE created_at + interval '1 day' < now()` -> rewrite as `WHERE created_at < now() - interval '1 day'`).
- **Mandatory `EXPLAIN (ANALYZE, BUFFERS)` Gate:** Run on realistic row volumes (>=100k rows) for every new/modified hot query. Flag: unexpected `Seq Scan` on large tables, `Rows Removed by Filter` >> returned rows, external disk sorts (`Sort Method: external merge`), or high shared buffer reads.
- **Zero N+1 Queries:** Never run queries inside a `for`/`map` loop. Eager-load via `JOIN`, `WHERE id = ANY($1)` batch fetch, or DataLoader. Enable query-count assertions in integration tests.

### `SE-DB-03` — Transactions, Isolation Levels & Lock Hygiene
| Isolation Level | Guarantees | Use For |
| :--- | :--- | :--- |
| `READ COMMITTED` *(Postgres default)* | No dirty reads; each statement sees latest committed snapshot. | Standard CRUD, idempotent writes without cross-row invariants. |
| `REPEATABLE READ` *(MySQL default)* | Snapshot isolation across transaction; prevents non-repeatable reads (Postgres also prevents phantom reads). | Multi-query consistent reports, balance checks paired with `FOR UPDATE`. |
| `SERIALIZABLE` | Full serializability; aborts conflicting transactions with `40001` (`serialization_failure`). | Double-spend/ledger invariants, booking/quota allocation. **Must wrap caller in bounded retry loop on SQLSTATE `40001`.** |

- **Optimistic vs. Pessimistic Locking:**
  - **Optimistic** (default for low/medium contention): `UPDATE items SET qty = $1, version = version + 1 WHERE id = $2 AND version = $3` -> check `rowCount === 1`, else return `409 Conflict` or retry.
  - **Pessimistic** (high contention on single hot row, e.g., ledger account): `SELECT ... FOR UPDATE` (or `FOR UPDATE SKIP LOCKED` for job queues).
- **Transaction & Deadlock Rules:**
  - Keep transactions short (<100ms). **Never** make external HTTP/LLM/SMTP calls inside an open DB transaction.
  - Acquire locks in a **strict deterministic order** (e.g., sort account IDs ascending before `SELECT ... FOR UPDATE`) to eliminate AB-BA deadlocks.

### `SE-DB-04` — Expand-and-Contract Zero-Downtime Migration Protocol
Every production schema change must remain backward-compatible with the currently running `N-1` application version during rolling deploys.

1. **Phase 1 — Expand (Additive Only):** Add new nullable columns, new tables, or `CREATE INDEX CONCURRENTLY` (Postgres) / `ALGORITHM=INPLACE, LOCK=NONE` (MySQL). Never drop or rename in use.
2. **Phase 2 — Dual-Write & Batched Backfill:** Deploy app writing to both old and new columns. Backfill historical rows in throttled batches (e.g., 1,000–5,000 rows per transaction with short sleep) so replication lag and WAL/vacuum stay healthy.
3. **Phase 3 — Validate & Switch Reads:** Add `NOT NULL` safely (`ALTER TABLE ... ADD CONSTRAINT ... CHECK (col IS NOT NULL) NOT VALID`, then `VALIDATE CONSTRAINT` — takes `SHARE UPDATE EXCLUSIVE`, non-blocking in Postgres). Deploy app reading from new column.
4. **Phase 4 — Contract:** In a subsequent release after `N-1` pods are gone, stop writing old column, then drop old column/table.

**Engine Lock Traps to Block in Review:**
- Always set `SET lock_timeout = '2s'; SET statement_timeout = '30s';` at top of migration scripts so a blocked DDL fails fast instead of queueing every subsequent query behind an `ACCESS EXCLUSIVE` lock.
- Adding `NOT NULL DEFAULT <expr>` is instant metadata-only in Postgres >=11 **only for non-volatile defaults**; volatile defaults (`random()`, `uuid_generate_v4()`) or older MySQL/table-rewriting type changes (`INT -> BIGINT`, `VARCHAR` shrink) lock the entire table.

---

## 4. Application Security & OWASP Top 10 Checklist (`SE-SEC`)

Wave-3 auditors (`cursor` / cross-family `tier1`) treat any violation below as a **`[Blocker]`** before merge.

| ID | Category | Concrete Engineering Rule |
| :--- | :--- | :--- |
| `SE-SEC-01` | **Broken Access Control (A01)** | Enforce **server-side AuthN + object-level AuthZ (BOLA/IDOR)** on every single endpoint and resolver. Scope queries by `tenant_id`/`owner_id` derived from verified session/token—never trust client-supplied `userId`, `role`, or `isAdmin`. Deny by default. |
| `SE-SEC-02` | **Injection (A03)** | Use **parameterized queries / prepared statements** exclusively. Zero string interpolation in SQL, NoSQL `$where`, LDAP, GraphQL, or shell commands (`execFile`/`spawn` with arg arrays and `shell: false`, never `exec` with interpolated strings). Allowlist dynamic sort columns/table names against a static map. |
| `SE-SEC-03` | **XSS & CSRF (A03/A01)** | Rely on framework context-aware output encoding; forbid `dangerouslySetInnerHTML`/`v-html`/`innerHTML` unless sanitized with DOMPurify. Ship strict `Content-Security-Policy` (nonce/hash-based `script-src`, no `unsafe-inline`/`unsafe-eval`), `X-Content-Type-Options: nosniff`, `Referrer-Policy`. Set session cookies `HttpOnly; Secure; SameSite=Lax` (or `Strict`) + CSRF synchronizer token for cookie-authenticated mutations. |
| `SE-SEC-04` | **SSRF (A10)** | Never fetch arbitrary user-supplied URLs directly. Enforce `https://` scheme, allowlist target hosts/domains where possible, resolve DNS **once** and block private/reserved IP ranges (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16` including cloud metadata `169.254.169.254`, `::1`, `fc00::/7`, `fe80::/10`), and disable or re-validate HTTP redirects. |
| `SE-SEC-05` | **Cryptographic Hygiene (A02)** | Passwords: **Argon2id** (preferred, e.g. `m=19MiB, t=2, p=1` OWASP min) or `scrypt`/`bcrypt` (cost >=12)—never MD5/SHA-1/plain SHA-256. Symmetric encryption: **AES-256-GCM** or ChaCha20-Poly1305 with unique CSPRNG nonces. Random tokens/session IDs: >=128 bits from CSPRNG (`crypto.randomBytes` / `secrets.token_urlsafe`), never `Math.random()`. Compare MACs/tokens/API keys with **constant-time comparison** (`crypto.timingSafeEqual` / `hmac.compare_digest`). |
| `SE-SEC-06` | **Auth & Session Hardening (A07)** | Rate-limit login, MFA, and password-reset endpoints; return uniform timing/messages to avoid account enumeration. Rotate session IDs on login/privilege escalation. JWTs: pin allowed `alg` explicitly (reject `none` and RS256->HS256 confusion), short access TTL (`5–15m`), revocable refresh token rotation. |
| `SE-SEC-07` | **Secrets Hygiene** | Zero hardcoded API keys, private keys, or credentials in code, tests, Docker layers, or git history. `.env*` (except `.env.example`) must be `.gitignore`d. Run pre-commit/CI secret scanning (`gitleaks`/`trufflehog`). Support zero-downtime key rotation (accept current + previous key ID `kid`). |
| `SE-SEC-08` | **Input Validation at Trust Boundaries** | Validate and coerce **all** external inputs (HTTP params/body/headers, webhooks, queue payloads, env vars, uploaded files) at the boundary with strict schemas (**Zod**, **Pydantic v2**, **TypeBox**, **JSON Schema**) rejecting unknown fields where appropriate. Bound payload byte size, upload MIME/magic-bytes, and decompressed archive size (zip-bomb guard). |
| `SE-SEC-09` | **Supply-Chain & Dependencies (A06/A08)** | Commit lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `uv.lock`, `Cargo.lock`) and install with `--frozen-lockfile`/`npm ci`. Audit CVEs in CI (`npm audit`, `pip-audit`, `govulncheck`, `trivy`). Verify webhook HMAC signatures on raw request body before JSON parsing. |

---

## 5. Testing Pyramid & Quality Engineering (`SE-TEST`)

### `SE-TEST-01` — Layer Responsibilities & Budgets
| Layer | Share | Scope & Rules | Target Speed |
| :--- | :--- | :--- | :--- |
| **Unit** | ~70% | Pure domain logic, validators, parsers, state machines, edge cases. **Zero** network, filesystem, or real DB; mock only at Port boundaries. | `< 10 ms` / test |
| **Integration** | ~20% | Real DB & broker via Docker/Testcontainers, migrations, SQL queries, HTTP middleware, auth guards, serialization. Test actual SQL—not mocked ORM calls. | `50–500 ms` / test |
| **Contract** | ~5% | OpenAPI schema validation (`schemathesis`/`dredd`), Pact consumer-driven contracts, protobuf compatibility. Catches Wave-2 parallel drift between services/clients. | `< 2 s` / suite |
| **E2E** | ~5% | Top 5–10 critical user journeys only (auth, core creation flow, checkout) via **Playwright**. Wait on deterministic locators/network/state—**zero `page.waitForTimeout()` / `sleep()`**. | `5–30 s` / journey |
| **Property / Fuzz** | Targeted | Parsers, money math, codecs, permissions, state transitions (`fast-check`, `hypothesis`, `go test -fuzz`). Verify invariants (round-trip, idempotency, monotonicity). | Bounded CI seed |

### `SE-TEST-02` — Flake Elimination Rules (Zero Tolerance)
A flaky test is a broken test—quarantine or fix immediately; never paper over with blind retries.
- **State isolation:** Each test runs in its own transaction rollback, unique DB schema/tenant prefix, or clean temp dir. Zero shared mutable globals or test-execution-order dependencies.
- **Deterministic time & randomness:** Inject fake/frozen clock (`vi.useFakeTimers`, `freezegun`) and seeded PRNG; never assert `Date.now()` tolerances or wall-clock `setTimeout` races.
- **Dynamic ports & network:** Bind ephemeral port `0` for test servers; block accidental outbound internet requests in unit/integration harnesses.
- **Assert behavior, not implementation:** Assert outputs, persisted state, and observable side effects—avoid brittle assertions on private helper call counts.

### `SE-TEST-03` — Mandatory TDD Bugfix Rule
For every bugfix task (Wave 2 or hotfix):
1. Write a **failing automated regression test** that deterministically reproduces the bug.
2. Confirm the test fails for the exact reported reason.
3. Implement the minimal root-cause fix.
4. Confirm the new test + full affected test suite pass.

---

## 6. Root-Cause Debugging & Performance Profiling (`SE-DEBUG`)

### `SE-DEBUG-01` — Scientific Debugging Loop
Never guess-and-patch symptoms (e.g., adding random `try/catch`, `setTimeout`, or null checks without knowing why a value is null). Follow this 6-step loop:
1. **Reproduce deterministically:** Capture exact inputs, env, seed, request payload, or sequence of actions.
2. **Isolate minimal failing case:** Strip unrelated modules/data until the smallest repro still triggers the fault.
3. **Inspect primary evidence:** Read full stack trace (including suppressed/caused-by errors), structured logs by `trace_id`, HTTP wire capture, DB `EXPLAIN ANALYZE`, or run `git bisect run <repro-cmd>` for regressions.
4. **Form a falsifiable hypothesis:** State *"If X is the cause, then inspecting/changing Y will produce Z."* Verify before editing production code.
5. **Fix the root cause:** Address the invariant violation, race condition, or resource lifecycle bug—not downstream symptoms.
6. **Lock in a regression test (`SE-TEST-03`):** Verify the bug cannot silently recur.

### `SE-DEBUG-02` — Performance Profiling & Optimization Rules
**Golden Rule:** Never optimize on intuition. Establish a baseline measurement, optimize the top bottleneck, and prove improvement with an after-measurement.

- **Profiling Toolkit:**
  - **CPU:** Flamegraphs (`0x` / Node `--cpu-prof`, `py-spy`, `pprof`, `perf`) -> target self-time hot frames first.
  - **Memory:** Heap snapshots (3-snapshot diff technique: baseline -> action -> GC -> action -> GC -> diff retained objects).
  - **Database:** `EXPLAIN (ANALYZE, BUFFERS)`, `pg_stat_statements` (top by `total_exec_time` and `mean_exec_time`).
  - **Frontend / Web Vitals:** Core Web Vitals budgets: **LCP <= 2.5s**, **INP <= 200ms**, **CLS <= 0.1**, initial JS bundle trimmed via route-level code splitting.
- **High-Leverage Fixes (in priority order):**
  1. **Algorithmic complexity:** Eliminate hidden $O(N^2)$ loops (nested `.find()`/`.includes()` -> build a `Map`/`Set` for $O(N)$ lookup; unbounded re-sorts -> $O(N \log N)$ or heap).
  2. **I/O round-trips:** Batch DB queries/inserts, pipeline Redis commands, parallelize independent awaits with `Promise.all` (with bounded concurrency `p-limit`), enable HTTP keep-alive & connection pooling.
  3. **Payload & serialization:** Project only required columns (`SELECT id, name`, never `SELECT *` on wide/JSONB tables), stream large exports/uploads instead of buffering full blobs in RAM, enable `br`/`gzip` compression.
  4. **Memory leak audit:** Verify every `addEventListener`, WebSocket, `setInterval`, DB cursor, file stream, and AbortController has a paired cleanup; every in-memory cache **must** have an explicit `maxSize` (LRU/LFU) and TTL.

---

## 7. DevOps, Containers, CI/CD & SRE Observability (`SE-OPS`)

### `SE-OPS-01` — Production Container Hardening (Dockerfile Checklist)
- [ ] **Multi-stage build:** Compile/bundle in a builder stage; copy only runtime artifacts into a minimal runtime image (`distroless`, `alpine`, or `debian-slim`).
- [ ] **Pinned immutable base images:** Pin major.minor + SHA-256 digest (`FROM node:22.14-alpine@sha256:...`), never `:latest`.
- [ ] **Non-root execution:** Create and switch to a dedicated unprivileged user (`USER appuser` / UID `10001`); drop all Linux capabilities and mount root FS read-only in orchestrator where feasible.
- [ ] **Layer caching & `.dockerignore`:** Copy lockfiles + install deps before copying app source; exclude `.git`, `node_modules`, `.env*`, tests, and build artifacts in `.dockerignore`.
- [ ] **Healthchecks & signals:** Expose `/healthz` (liveness: process alive, zero external DB calls) and `/readyz` (readiness: DB/pool reachable and not draining). Run app as PID 1 via `exec` form (`CMD ["node", "dist/server.js"]`) or `tini` so `SIGTERM` reaches the process.

### `SE-OPS-02` — CI/CD Pipeline Gates & Safe Releases
Enforce a linear, fail-fast gate sequence on every PR and main branch build:
```text
1. Lint & Format  ->  2. Typecheck  ->  3. Unit + Integration Tests  ->  4. SAST + Secret + Dep Scan
   ->  5. Immutable Artifact Build (SBOM/tag by git SHA)  ->  6. Staging/Preview + E2E Smoke
   ->  7. Canary / Rolling Prod Deploy (5% -> 25% -> 100%)  ->  8. Automated Rollback on SLO breach
```
- **Automated rollback trigger:** Abort and roll back automatically if canary 5xx rate exceeds baseline by `>1%`, p99 latency doubles, or crash-loop restarts occur within the bake window (5–15 min).
- **Safe Feature Flags:** Decouple deploy from release for risky features. Wrap behind server-evaluated flags with default-safe fallback, owner, and expiry date (remove stale flags within 30 days of 100% rollout).

### `SE-OPS-03` — SRE Observability Pillars (Logs, Metrics, Traces, SLOs)
- **Structured JSON Logs:** Emit `timestamp` (ISO-8601 UTC), `level`, `service`, `env`, `trace_id`, `span_id`, `request_id`, `msg`, and typed fields. **Zero PII or secrets** (passwords, tokens, SSNs, full cards, Authorization headers, raw cookies)—apply central redaction middleware.
- **RED Metrics (for every request-driven service):**
  - **R**ate (requests/sec by route, method, status class)
  - **E**rrors (5xx and business-failure rate)
  - **D**uration (histograms yielding **p50 / p95 / p99**; never rely on averages alone).
  - *Avoid high-cardinality metric labels* (never put `user_id`, `request_id`, or raw URLs with IDs in Prometheus labels—use route templates `/v1/orders/:id`).
- **OpenTelemetry Tracing:** Propagate W3C `traceparent` across HTTP, gRPC, and async queue message headers so a single `trace_id` connects frontend -> API -> DB -> background worker.
- **SLIs, SLOs & Error Budgets:** Define measurable SLIs (e.g., *99.9% of `/v1/checkout` requests succeed with `<500ms` p99 over rolling 30 days* = `43.2 min` error budget). Alert on **symptom burn rate** (multi-window SLO burn alerts), not noisy CPU spikes; freeze non-reliability feature launches if error budget hits 0%.

---

## 8. Code Review, Refactoring & Git Discipline (`SE-GIT`)

### `SE-GIT-01` — Cross-Model Code Review Standards (Google Engineering Practices)
Wave-3 reviewers (`cursor` or cross-family `tier1`) evaluate every diff against 7 dimensions and tag every comment with an explicit severity:

1. **Design:** Are boundaries (`SE-ARCH-02`), data models, and API contracts sound and idiomatic to this codebase?
2. **Functionality & Edge Cases:** Does it handle empty sets, nulls, concurrency, partial failures, timezones, and auth boundaries?
3. **Complexity:** Can any function/abstraction be simplified? Reject premature generalization and speculative YAGNI hooks.
4. **Tests:** Are new behaviors and edge cases verified with deterministic, non-flaky tests (`SE-TEST`)?
5. **Security & Performance:** Any `SE-SEC` violation, N+1 query, missing index, or unbounded memory growth?
6. **Naming & Clarity:** Do identifiers clearly convey domain intent and units (`timeoutMs`, `amountCents`)?
7. **Comments:** Comments explain **why** (invariants, non-obvious tradeoffs, external quirks, RFC links), never **what** the code already states.

**Mandatory Severity Tags:**
- `[Blocker]` — Security flaw, data loss/corruption risk, broken contract, race condition, or failing test. **Must fix before merge.**
- `[High]` — Missing error handling, performance cliff (N+1/full-table scan), missing test for critical path, or brittle architecture. **Fix before merge unless explicitly waived with follow-up ticket.**
- `[Medium]` — Maintainability/clarity issue, minor duplication, suboptimal naming or logging.
- `[Nit]` — Optional polish; never blocks approval.

### `SE-GIT-02` — Safe Refactoring & Git Hygiene
- **Separate refactoring from behavior changes:** Never mix mechanical renames/file moves with logic changes in the same commit—reviewers cannot verify diffs safely.
- **Small, atomic commits & PRs:** Keep PRs focused (target `<400` lines of non-generated diff). Use **Conventional Commits** (`feat(api): ...`, `fix(db): ...`, `refactor(auth): ...`, `perf(query): ...`, `test(orders): ...`, `chore(ci): ...`).
- **Trunk-based / short-lived branches:** Merge branches within 1–3 days; keep `main` always green and deployable.
- **Parallel Multi-Agent Discipline:** In One-Brain Wave 2, every concurrent write worker operates in its own isolated git worktree with strictly **disjoint `file_scope` globs** (see [plan-schema.md](./plan-schema.md) and [routing-matrix.md](./routing-matrix.md)). Lock shared types/schemas/contracts in Wave 1 to prevent merge conflicts.
- **History safety:** **Never** `git push --force` to shared `main`/`release` branches, never bypass pre-commit/CI hooks (`--no-verify`), and never amend commits already pushed to a shared branch.

---

## 9. Frontend, Design Systems & 3D/WebGL Cross-Link (`SE-UI`)

One-Brain delegates all UI craft, design systems, motion, and 3D/WebGL engineering to specialized skills rather than generic frontend heuristics:

- **`SE-UI-01` — Mandatory `ui-forge` Skill (`~/.agents/skills/ui-forge/SKILL.md`):**
  - Required for **all** 2D, 3D, and AI-native UI builds, redesigns, and design audits (routed to `agy` with `ui_forge: true`, or `kimi` for 3D/WebGL).
  - Applies: Sanzo Wada color combinations (`SW-001..348`), 24 micro-craft rules (`CR-01..24`) & copy unslop passes (`PC-01..16`), 20 AI-native UX patterns (`AI-01..20`), 4 signature design schools (`DS-01..04`), 36 visual/WebGL effects (`FX-01..36`), 34 motion recipes (`MD-01..34`), 32 kinetic text animations (`TA-01..32`), and automated quality gate **`anti-slop-preflight.mjs`**.
- **`SE-UI-02` — Mandatory `threejs-*` Skills (`~/.agents/skills/threejs-*/SKILL.md`):**
  - Required alongside `ui-forge` for any Three.js / React Three Fiber / WebGL / WebGPU / GLSL / TSL scene (primary agent: `kimi` on Kimi 3.1 Pro; see [routing-matrix.md](./routing-matrix.md)).
  - Covers `threejs-fundamentals`, `threejs-geometry`, `threejs-materials`, `threejs-lighting`, `threejs-textures`, `threejs-shaders`, `threejs-animation`, `threejs-interaction`, `threejs-loaders`, `threejs-asset-pipeline`, `threejs-postprocessing`, `threejs-performance`, and `threejs-react-three-fiber`.
- **`SE-UI-03` — Frontend Engineering Cross-Checks:**
  - Even when `ui-forge` governs visual/UX craft, still enforce `SE-SEC-03` (XSS/CSP), `SE-DEBUG-02` (Web Vitals LCP/INP/CLS & listener/RAF/GPU resource disposal), `SE-API-02/03` (typed OpenAPI client + RFC 9457 error handling), and `SE-TEST-01` (Playwright E2E on critical journeys without sleeps).

# Awesome Dev Resources — Tier-Mapped Engineering Directory

Curated canonical directory of open-source repositories, formal specifications, security scanners, and engineering handbooks mapped to One-Brain's **3-Tier Hierarchy** (`Tier 0 / Tier 1 / Tier 2`) and `plan.json` task `kind` values.

Related references:
- [Routing Matrix & 3-Tier Guidelines](./routing-matrix.md)
- [Software Engineering Playbook](./software-engineering-playbook.md)
- [Collective Memory & Token Optimization](./collective-memory-and-tokens.md)
- [`plan.json` DAG Schema](./plan-schema.md)

---

## Consultation Protocol (Zero-Waste Token Discipline)

1. **Distill Once in Wave 1 (`Tier 1` / `Tier 0`):** Research agents (`gemini`, `qwen`, `kiro`, `copilot`, `codex`) consult formal specs and bake exact constraints (RFC schemas, index keys, error codes, SLO targets, OWASP controls) into Wave 1 contracts (`openapi.yaml`, `schema.sql`, `ADR-NNN.md`, `types.ts`).
2. **Execute Offline in Wave 2 (`Tier 2`):** Distributed workers (`opencode`, `kilo`, `cline`, `goose`, `aider`) implement against the locked Wave 1 contracts and local CLI toolkits (`vitest`, `pytest`, `playwright`, `alembic`)—never burn tokens re-fetching general tutorials.
3. **Verify Mechanically in Wave 3 (`Tier 0` / `Tier 1`):** Auditors (`cursor`, cross-model `tier1`) combine deterministic scanners (`semgrep`, `gitleaks`, `trivy`, `k6`) with formal review checklists (OWASP Top 10, Google Engineering Practices, RFC 9457) before merge.

---

## Wave-to-Resource Quick Lookup Table

| Execution Wave | Primary Tier & Agents | Typical `kind` Values | Mandatory Resources to Consult | Concrete Wave Output |
| :--- | :--- | :--- | :--- | :--- |
| **Wave 1 — Research & Architecture** | **Tier 1** (`gemini`, `qwen`, `kiro`, `copilot`, `vibe`) → **Tier 0** (`codex`) | `research`, `deep_think`, `planning`, `rfc`, `spec`, `architecture`, `system_design`, `schema_design` | System Design Primer, Twelve-Factor App, Martin Fowler Architecture, ADR, DDIA (`dataintensive.net`), CNCF Landscape, OpenAPI 3.1, RFC 9457, GraphQL / gRPC specs, PostgreSQL Docs, Use The Index Luke, Redis Docs, OWASP Cheat Sheets | Locked `ADR-NNN.md`, `openapi.yaml` / `.proto` / `schema.graphql`, `schema.sql` with index plan, disjoint `file_scope` DAG |
| **Wave 2 — Parallel Implementation** | **Tier 2** (`opencode`, `kilo`, `cline`, `goose`, `aider`) + **Tier 0** (`codex` for `backend_core`) | `implement`, `feature`, `crud`, `backend_core`, `migration`, `tests`, `scaffold`, `docs`, `lint_fix`, `chore` | Prisma / Drizzle / SQLAlchemy / Alembic Docs, Vitest, pytest, Playwright, Pact, Hypothesis / fast-check, Refactoring Guru, MDN Web Docs, Conventional Commits, SemVer, Keep a Changelog | Disjoint worktree commits implementing endpoints, migrations, unit/contract/property tests, and changelogs |
| **Wave 2 — Frontend, UI/UX & 3D WebGL** | **Tier 0** (`agy` + `ui-forge`) & **Tier 1** (`kimi` + `ui-forge` + `threejs-*`) | `frontend`, `ui`, `ux`, `design`, `3d_web`, `webgl`, `shaders`, `threejs`, `procedural_3d`, `creative_ui` | `ui-forge`, `threejs-*` local skills, `three.js`, `react-three-fiber`, `awesome-ai-tools-for-ui`, WCAG 2.2, Laws of UX, MDN Web Docs, Web.dev Core Web Vitals | Production 2D/3D UI passing WCAG 2.2 AA, Core Web Vitals budgets, and `ui-forge` anti-slop checks |
| **Wave 3 — Audit, Security & DevOps Gate** | **Tier 0** (`cursor` / `grok`) or cross-model **Tier 1** + **Tier 2** (`goose`, `cline` for CI chores) | `audit`, `security`, `review`, `pr_review`, `verification`, `debug`, `repo_analysis`, `chore` | OWASP Top 10, OWASP API Security Top 10, Semgrep Rules, Gitleaks, Trivy, Google Code Review Guide, Google SRE Books, OpenTelemetry, Docker Best Practices, GitHub Actions, Prometheus & Grafana, k6 | Signed audit report, zero High/Critical CVEs or leaked secrets, passing load/SLO & CI/CD gates |

---

## 1. System Design, Architecture & Distributed Systems

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application & Engineering Thresholds |
| :--- | :--- | :--- | :--- | :--- |
| **The System Design Primer** | `https://github.com/donnemartin/system-design-primer` | **Tier 1** (`gemini`, `qwen`, `kiro`) · **Tier 0** (`codex`) | `system_design`, `architecture`, `deep_think`, `planning` | Back-of-the-envelope capacity math (QPS, storage/day, egress bandwidth), caching topologies (cache-aside vs. write-through), sharding, load-balancing, and CAP/PACELC tradeoffs. |
| **The Twelve-Factor App** | `https://12factor.net/` | **Tier 0** (`codex`) · **Tier 1** (`kiro`, `copilot`) | `architecture`, `spec`, `backend_core` | Enforce strict config-via-env (Factor III), stateless processes (VI), port binding (VII), graceful `SIGTERM` disposability (IX), dev/prod parity (X), and stdout structured logs (XI). |
| **Martin Fowler — Architecture & Refactoring** | `https://martinfowler.com/architecture/` | **Tier 0** (`codex`) · **Tier 1** (`gemini`, `qwen`) | `architecture`, `complex_refactor`, `design_review` | Strangler Fig incremental migrations, Outbox & Event-Carried State Transfer patterns, bounded contexts, and evolutionary architecture fitness functions. |
| **Refactoring Guru — Patterns & Refactoring** | `https://refactoring.guru/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `aider`) | `complex_refactor`, `refactor_simple`, `implement` | Apply canonical GoF structural/behavioral patterns (Strategy, Adapter, Command, Circuit/Proxy) and eliminate code smells (Long Method, Shotgun Surgery, Feature Envy) cleanly. |
| **Architecture Decision Records (ADR)** | `https://adr.github.io/` | **Tier 1** (`kiro`, `gemini`, `copilot`) · **Tier 0** (`codex`) | `rfc`, `spec`, `architecture`, `planning` | Record every irreversible technical choice in `docs/adr/ADR-NNN-*.md` using MADR format (`Context`, `Decision Drivers`, `Considered Options`, `Decision Outcome`, `Consequences`). |
| **Awesome System Design Resources** | `https://github.com/ashishps1/awesome-system-design-resources` | **Tier 1** (`gemini`, `qwen`, `vibe`) | `research`, `system_design`, `explore` | Fast lookup for distributed primitives: rate limiters (token bucket/sliding window), distributed ID generators (Snowflake/ULID), consistent hashing, consensus (Raft), and queues. |
| **DDIA & ByteByteGo Architecture References** | `https://dataintensive.net/` | **Tier 0** (`codex`) · **Tier 1** (`qwen`, `gemini`) | `system_design`, `schema_design`, `algorithmic_debug` | Ground storage & replication choices: LSM-tree vs. B-tree write/read amplification, isolation levels (Read Committed, Snapshot, Serializable), idempotency keys, and visual system architecture flows. |
| **CNCF Cloud Native Landscape** | `https://landscape.cncf.io/` | **Tier 1** (`gemini`, `copilot`, `vibe`) | `research`, `strategy`, `planning` | Select CNCF **Graduated** projects over Sandbox/Incubating for production infra (service mesh, ingress, observability, policy engines, container runtimes). |

---

## 2. Backend, APIs & Databases

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application & Engineering Thresholds |
| :--- | :--- | :--- | :--- | :--- |
| **OpenAPI Specification (OAS)** | `https://spec.openapis.org/oas/latest.html` | **Tier 0** (`codex`) · **Tier 1** (`kiro`) · **Tier 2** (`opencode`, `kilo`) | `schema_design`, `spec`, `crud`, `implement` | Contract-first REST schemas (`openapi.yaml`, OAS 3.1 / JSON Schema 2020-12): explicit `operationId`, cursor pagination, `Idempotency-Key` headers, and typed request/response components. |
| **RFC 9457 — Problem Details for HTTP APIs** | `https://www.rfc-editor.org/rfc/rfc9457` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `kilo`, `cline`) | `backend_core`, `crud`, `implement`, `review` | Standardize all non-2xx API errors using `Content-Type: application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, plus domain extension fields (never leak stack traces). |
| **GraphQL Specification** | `https://spec.graphql.org/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `kilo`) | `schema_design`, `backend_core`, `implement` | Enforce Relay cursor connections, DataLoader batching to eliminate N+1 queries, persisted queries, and max query depth/complexity limits. |
| **gRPC Documentation** | `https://grpc.io/docs/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `goose`) | `backend_core`, `schema_design`, `implement` | Define backward-compatible Protobuf v3 contracts (never reuse field numbers), mandatory per-RPC deadlines/timeouts, retry policies with jitter, and health-check services. |
| **Use The Index, Luke! (SQL Indexing)** | `https://use-the-index-luke.com/` | **Tier 0** (`codex`) · **Tier 1** (`qwen`) · **Tier 2** (`goose`) | `schema_design`, `migration`, `algorithmic_debug` | Design composite B-tree indexes respecting leftmost-prefix & equality-before-range order, index-only covering scans, keyset pagination (avoid `OFFSET` on large tables), and sargable predicates. |
| **PostgreSQL Official Docs** | `https://www.postgresql.org/docs/current/` | **Tier 0** (`codex`) · **Tier 2** (`goose`, `opencode`) | `schema_design`, `migration`, `backend_core` | Verify plans with `EXPLAIN (ANALYZE, BUFFERS)`, use `CREATE INDEX CONCURRENTLY` for zero-downtime DDL, `SKIP LOCKED` for job queues, `pg_stat_statements`, and safe lock timeouts. |
| **Redis Engineering Docs** | `https://redis.io/docs/latest/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `cline`) | `backend_core`, `system_design`, `implement` | Select exact data structures (Streams, Sorted Sets, Hashes, HyperLogLog), enforce TTLs + eviction policies (`allkeys-lru`/`volatile-lru`), atomic Lua scripts, and stampede protection. |
| **Prisma Docs** | `https://www.prisma.io/docs` | **Tier 2** (`opencode`, `kilo`, `goose`) | `migration`, `crud`, `implement` | Use `prisma migrate deploy` in CI/prod (never `db push`), explicit `select`/`include` to avoid over-fetching, and connection-pool sizing for serverless runtimes. |
| **Drizzle ORM Docs** | `https://orm.drizzle.team/docs/overview` | **Tier 2** (`opencode`, `kilo`, `cline`) | `migration`, `crud`, `implement`, `schema_design` | Type-safe SQL-first queries, versioned `drizzle-kit generate` SQL migrations reviewed in PRs, and prepared statements for hot paths. |
| **SQLAlchemy Docs** | `https://docs.sqlalchemy.org/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `goose`) | `backend_core`, `crud`, `implement` | Use SQLAlchemy 2.0 `select()` style, explicit eager loading (`selectinload`/`joinedload`) to prevent N+1 lazy loads in async sessions, and scoped session lifecycles. |
| **Alembic Migration Docs** | `https://alembic.sqlalchemy.org/` | **Tier 2** (`goose`, `opencode`, `cline`) | `migration`, `chore` | Always inspect autogenerated revisions, enforce expand-and-contract zero-downtime migrations (add nullable → backfill → constrain → drop), and test both `upgrade` and `downgrade`. |

---

## 3. Security, AppSec & DevSecOps

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application & Engineering Thresholds |
| :--- | :--- | :--- | :--- | :--- |
| **OWASP Top 10** | `https://owasp.org/www-project-top-ten/` | **Tier 0** (`cursor`, `codex`) · **Tier 1** (`gemini`, `kiro`) | `security`, `audit`, `review`, `pr_review` | Baseline threat checklist on every Wave 3 gate: A01 Broken Access Control (default-deny RBAC/ABAC), A02 Cryptographic Failures, A03 Injection (parameterized queries only), A10 SSRF. |
| **OWASP Cheat Sheet Series** | `https://cheatsheetseries.owasp.org/` | **Tier 0** (`codex`, `cursor`) · **Tier 2** (`opencode`, `cline`) | `security`, `backend_core`, `implement`, `audit` | Exact implementation specs: Argon2id/scrypt password hashing, HttpOnly/Secure/SameSite cookies, CSRF tokens, strict CSP headers, JWT validation (`alg` pinning, short `exp`), and input validation. |
| **OWASP API Security Top 10** | `https://owasp.org/API-Security/` | **Tier 0** (`cursor`, `codex`) | `security`, `audit`, `backend_core` | Audit every route for API1 BOLA (object-level ownership check), API3 BOPLA (mass-assignment allowlists), API4 Unrestricted Resource Consumption (rate limits + payload size caps), and API5 BFLA. |
| **Semgrep Rules Registry** | `https://github.com/semgrep/semgrep-rules` | **Tier 0** (`cursor`) · **Tier 2** (`goose`, `cline`) | `security`, `audit`, `verification`, `chore` | Run language-aware SAST in Wave 3 and CI (`semgrep scan --config p/default --config p/owasp-top-ten --error`); write custom project rules for internal auth/tenancy invariants. |
| **Gitleaks** | `https://github.com/gitleaks/gitleaks` | **Tier 0** (`cursor`) · **Tier 2** (`goose`, `cline`) | `security`, `audit`, `verification`, `chore` | Pre-commit and Wave 3 secret scanning (`gitleaks detect --source . --redact --exit-code 1`) covering API keys, private keys, JWT secrets, and git history. Zero tolerance for committed secrets. |
| **Trivy** | `https://github.com/aquasecurity/trivy` | **Tier 0** (`cursor`) · **Tier 2** (`goose`) | `security`, `audit`, `verification`, `chore` | Scan lockfiles, container images, and IaC manifests (`trivy fs --severity HIGH,CRITICAL --exit-code 1 .`, `trivy image ...`) plus CycloneDX/SPDX SBOM generation before release. |

---

## 4. Testing, Verification & Debugging

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application & Engineering Thresholds |
| :--- | :--- | :--- | :--- | :--- |
| **Playwright** | `https://github.com/microsoft/playwright` | **Tier 0** (`agy`, `cursor`) · **Tier 2** (`opencode`, `cline`) | `tests`, `verification`, `frontend`, `debug` | Deterministic E2E and visual regression tests using role/label locators (`getByRole`), auto-waiting (zero arbitrary `sleep`), trace-on-retry (`trace: 'on-first-retry'`), and HAR network stubbing. |
| **Vitest** | `https://github.com/vitest-dev/vitest` | **Tier 2** (`opencode`, `cline`, `kilo`, `aider`) | `tests`, `implement`, `lint_fix` | Fast TS/JS unit & component test runner: isolate mocks with `vi.restoreAllMocks()`, enforce coverage thresholds on core business logic, and run `--run` non-interactive in worker loops. |
| **pytest** | `https://github.com/pytest-dev/pytest` | **Tier 2** (`opencode`, `cline`, `goose`, `aider`) | `tests`, `implement`, `debug` | Modular fixtures, `@pytest.mark.parametrize` edge-case matrices, isolated DB transaction rollbacks per test, and `pytest -q --tb=short` for token-efficient worker diagnostics. |
| **Pact Contract Testing** | `https://docs.pact.io/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `goose`) | `tests`, `verification`, `architecture` | Consumer-driven contract tests between microservices/frontends and API providers; catch breaking payload or status-code drift in CI without brittle full-environment E2E suites. |
| **Hypothesis (Python PBT)** | `https://github.com/HypothesisWorks/hypothesis` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `cline`) | `tests`, `algorithmic_debug`, `verification` | Property-based testing for parsers, serializers, financial math, and state machines: assert invariants (round-trip `decode(encode(x)) == x`, idempotency, monotonicity) with automatic minimal shrinking. |
| **fast-check (TS/JS PBT)** | `https://github.com/dubzzz/fast-check` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `cline`) | `tests`, `algorithmic_debug`, `verification` | Property-based & model-based fuzzing for TypeScript/JavaScript reducers, validators, and async race conditions with deterministic replay seeds (`{ seed, path }`). |
| **k6 Load Testing** | `https://github.com/grafana/k6` | **Tier 0** (`cursor`, `codex`) · **Tier 2** (`goose`) | `verification`, `tests`, `audit` | Scriptable load, soak, and spike tests with hard pass/fail CI thresholds (e.g., `http_req_failed: ['rate<0.01']`, `http_req_duration: ['p(95)<250']`) before production launch. |

---

## 5. DevOps, CI/CD, Containers & SRE Observability

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application & Engineering Thresholds |
| :--- | :--- | :--- | :--- | :--- |
| **Google SRE Book & Workbook** | `https://sre.google/books/` | **Tier 0** (`codex`, `cursor`) · **Tier 1** (`kiro`, `gemini`) | `architecture`, `strategy`, `audit`, `planning` | Define SLIs, SLOs, and Error Budgets (e.g., 99.9% = 43.8m/mo budget), golden signals (Latency, Traffic, Errors, Saturation), progressive canary rollouts, and blameless postmortems. |
| **OpenTelemetry Docs** | `https://opentelemetry.io/docs/` | **Tier 0** (`codex`) · **Tier 2** (`opencode`, `goose`) | `backend_core`, `implement`, `audit` | Vendor-neutral distributed tracing, metrics, and structured log correlation via W3C `traceparent` propagation, semantic conventions, and OTLP exporters. |
| **Docker Best Practices** | `https://docs.docker.com/build/building/best-practices/` | **Tier 2** (`goose`, `cline`, `kilo`) · **Tier 0** (`cursor`) | `chore`, `scaffold`, `audit`, `security` | Multi-stage builds, pinned base digests/tags, minimal distroless/alpine runtime images, non-root `USER`, `.dockerignore`, BuildKit cache mounts, and `HEALTHCHECK` directives. |
| **GitHub Actions Docs** | `https://docs.github.com/en/actions` | **Tier 2** (`goose`, `kilo`, `cline`) · **Tier 1** (`copilot`) | `chore`, `scaffold`, `verification`, `review` | Least-privilege `permissions:` blocks, SHA-pinned third-party actions, `concurrency` cancel-in-progress, dependency caching, and OIDC keyless cloud deploys (no static cloud keys). |
| **Prometheus Docs** | `https://prometheus.io/docs/` | **Tier 0** (`codex`) · **Tier 2** (`goose`) | `implement`, `chore`, `audit` | Instrument RED/USE metrics (Counter, Gauge, Histogram), bound label cardinality strictly (never put user IDs or raw URLs in labels), and write multi-window burn-rate alerting rules. |
| **Grafana Docs** | `https://grafana.com/docs/` | **Tier 2** (`goose`, `kilo`) · **Tier 1** (`copilot`) | `chore`, `docs`, `verification` | Provision dashboards and alert rules as version-controlled JSON/YAML code (`provisioning/`) mapped directly to service SLOs and golden signals. |
| **Roadmap.sh** | `https://roadmap.sh/` | **Tier 1** (`gemini`, `vibe`, `copilot`) | `research`, `planning`, `explore` | Structured dependency maps for Backend, DevOps, Kubernetes, PostgreSQL, Security, and System Design stack gap-checks during Wave 1 discovery. |

---

## 6. Code Quality, Engineering Practices & Git

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application & Engineering Thresholds |
| :--- | :--- | :--- | :--- | :--- |
| **Google Engineering Practices (Code Review)** | `https://google.github.io/eng-practices/` | **Tier 0** (`cursor`, `codex`) · **Tier 1** (`copilot`) | `review`, `pr_review`, `audit`, `design_review` | Enforce Wave 3 review rubric: correctness, design cohesion, edge-case tests, naming clarity, small focused CLs/PRs, and actionable severity labels (`blocker`, `suggestion`, `nit`). |
| **Conventional Commits** | `https://www.conventionalcommits.org/` | **Tier 2** (`aider`, `kilo`, `goose`, `opencode`) | `chore`, `docs`, `implement`, `refactor_simple` | Format all worktree commits as `<type>(<scope>): <summary>` (`feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`; `!` or `BREAKING CHANGE:` for major bumps). |
| **Semantic Versioning 2.0** | `https://semver.org/` | **Tier 0** (`codex`) · **Tier 2** (`kilo`, `goose`) | `spec`, `docs`, `chore`, `review` | Strict `MAJOR.MINOR.PATCH` contract: bump `MAJOR` on any breaking public API/schema/CLI change, `MINOR` on backward-compatible additions, `PATCH` on bug/security fixes. |
| **Keep a Changelog** | `https://keepachangelog.com/` | **Tier 2** (`kilo`, `aider`, `opencode`) | `docs`, `chore` | Maintain human-readable `CHANGELOG.md` grouped under `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security` with ISO-8601 (`YYYY-MM-DD`) dates and compare links. |
| **MDN Web Docs** | `https://developer.mozilla.org/` | **Tier 0** (`agy`) · **Tier 2** (`opencode`, `kilo`) | `frontend`, `ui`, `implement`, `debug` | Authoritative reference for HTTP headers/status codes, Fetch/WebCrypto/Streams APIs, semantic HTML5 landmarks, ARIA attributes, CSS Grid/Container Queries, and browser compatibility. |
| **Web.dev Core Web Vitals** | `https://web.dev/articles/vitals` | **Tier 0** (`agy`, `cursor`) · **Tier 2** (`opencode`) | `frontend`, `ui`, `verification`, `audit` | Enforce p75 production budgets: **LCP ≤ 2.5s**, **INP ≤ 200ms**, **CLS ≤ 0.1** (preload hero media, reserve aspect-ratio boxes, split heavy bundles, avoid main-thread tasks > 50ms). |

---

## 7. Frontend, UI/UX, 3D WebGL & AI-UI Design (Delegated to `ui-forge` & `threejs-*`)

> **MANDATORY ONE-BRAIN ROUTING BRIDGE:**
> - **2D UI/UX, Design Systems, Copy & AI-Native Interfaces** → Route to **`agy`** (Tier 0) with `"ui_forge": true`. Load `~/.agents/skills/ui-forge/SKILL.md` first (10-direction gate, Sanzo Wada palettes, CR-01..CR-24 micro-craft, PC-01..PC-16 copy unslop, AI-01..AI-20 patterns).
> - **3D Scenes, WebGL/WebGPU, R3F & Custom GLSL/TSL Shaders** → Route to **`kimi`** (Tier 1, Kimi 3.1 Pro) with `"ui_forge": true` and inject the matching local **`~/.agents/skills/threejs-*/SKILL.md`** skills (`threejs-fundamentals`, `threejs-react-three-fiber`, `threejs-shaders`, `threejs-materials`, `threejs-lighting`, `threejs-postprocessing`, `threejs-performance`, `threejs-asset-pipeline`).
> - Never downgrade creative UI or 3D architecture tasks to Tier 2 workers.

| Resource | Canonical URL | Tier & Agents | Task `kind` | Delegation Bridge & Concrete Standards |
| :--- | :--- | :--- | :--- | :--- |
| **UI Forge (`ui-forge`)** | `https://github.com/Viraj584/ui-forge` | **Tier 0** (`agy`) · **Tier 1** (`kimi`) | `frontend`, `ui`, `ux`, `design`, `creative_ui` | **Local Skill:** `~/.agents/skills/ui-forge/SKILL.md`. Mandatory design orchestrator: 10-direction proposal gate, `DESIGN.md` tokens, anti-slop audits, motion recipes, and 7-phase live UI review. |
| **Awesome AI Tools for UI** | `https://github.com/maxbogo/awesome-ai-tools-for-ui` | **Tier 0** (`agy`) · **Tier 1** (`gemini`, `kimi`) | `design`, `research`, `ux`, `creative_ui` | Curated catalog of AI-native UI generators, component MCP servers, prototyping tools, and generative design systems bridging into `ui-forge` workflows. |
| **Three.js** | `https://github.com/mrdoob/three.js` | **Tier 1** (`kimi`) · **Tier 0** (`agy`) | `3d_web`, `webgl`, `threejs`, `shaders`, `procedural_3d` | **Local Skills:** `~/.agents/skills/threejs-*/SKILL.md`. Core WebGL/WebGPU engine, TSL node materials, PBR/IBL lighting, instancing/LOD budgets, and explicit geometry/texture disposal (`dispose()`). |
| **React Three Fiber (R3F)** | `https://github.com/pmndrs/react-three-fiber` | **Tier 1** (`kimi`) · **Tier 0** (`agy`) | `3d_web`, `threejs`, `frontend`, `creative_ui` | **Local Skill:** `~/.agents/skills/threejs-react-three-fiber/SKILL.md`. Declarative React scene graph, zero React `setState` inside `useFrame`, `drei` helpers, `frameloop="demand"` where static, and adaptive DPR. |
| **WCAG 2.2 Specification** | `https://www.w3.org/TR/WCAG22/` | **Tier 0** (`agy`, `cursor`) · **Tier 2** (`opencode`) | `ui`, `ux`, `frontend`, `audit`, `verification` | Mandatory AA gate: text contrast ≥ 4.5:1 (≥ 3:1 large/UI components), target size ≥ 24×24 CSS px (SC 2.5.8), visible focus indicators (SC 2.4.11/2.4.13), full keyboard nav, and `prefers-reduced-motion`. |
| **Laws of UX** | `https://lawsofux.com/` | **Tier 0** (`agy`) · **Tier 1** (`kimi`, `copilot`) | `ux`, `design`, `design_review`, `frontend` | Quantitative UX heuristics applied during `ui-forge` layout reviews: Hick's Law (minimize choice overload), Fitts's Law (size/proximity of primary CTAs), Jakob's Law, Miller's Law, and Doherty Threshold (< 400ms feedback). |

---

## 8. Awesome Lists & Curated Indexes

Use exclusively in **Wave 1 (`Tier 1` research)** to discover vetted libraries, public test APIs, or self-hosted alternatives before locking architecture specs.

| Resource | Canonical URL | Tier & Agents | Task `kind` | Concrete Application |
| :--- | :--- | :--- | :--- | :--- |
| **sindresorhus/awesome** | `https://github.com/sindresorhus/awesome` | **Tier 1** (`gemini`, `qwen`, `vibe`) | `research`, `explore`, `planning` | Root meta-index of vetted language, framework, database, and tooling lists; verify library maintenance (recent releases, license, stars/issues) before adopting. |
| **jnv/lists** | `https://github.com/jnv/lists` | **Tier 1** (`gemini`, `vibe`) | `research`, `explore` | Meta-directory of curated technical lists across protocols, datasets, security advisories, and developer utilities. |
| **The Book of Secret Knowledge** | `https://github.com/trimstray/the-book-of-secret-knowledge` | **Tier 1** (`qwen`, `gemini`) · **Tier 0** (`cursor`) | `debug`, `security`, `repo_analysis`, `research` | Dense sysadmin/SRE/AppSec reference of Linux one-liners, networking/TLS diagnostics (`tcpdump`, `ss`, `strace`, `openssl`), and incident debugging checklists. |
| **public-apis/public-apis** | `https://github.com/public-apis/public-apis` | **Tier 1** (`gemini`, `copilot`) · **Tier 2** (`kilo`) | `research`, `scaffold`, `implement` | Rapid discovery of free/public REST APIs (filtered by Auth type, HTTPS, and CORS support) for prototypes, fixtures, and integration demos. |
| **awesome-selfhosted** | `https://github.com/awesome-selfhosted/awesome-selfhosted` | **Tier 1** (`gemini`, `kiro`) · **Tier 0** (`codex`) | `architecture`, `strategy`, `research` | Vetted open-source self-hosted replacements for SaaS dependencies (auth, analytics, object storage, queues, monitoring, CI runners) with license verification. |

---

## Wave 3 Deterministic Verification Snippets

Tier 0 (`cursor`) and Tier 2 (`goose`, `cline`) agents can run these directly against the repo before declaring a run complete:

```bash
# 1. Secret scanning (Gitleaks)
gitleaks detect --source . --redact --exit-code 1

# 2. SAST security rules (Semgrep)
semgrep scan --config p/default --config p/owasp-top-ten --error

# 3. Dependency & IaC CVE gate (Trivy)
trivy fs --severity HIGH,CRITICAL --exit-code 1 .

# 4. Unit / E2E / Load verification
npx vitest run                    # JS/TS unit tests
pytest -q --tb=short              # Python unit/property tests
npx playwright test               # Browser E2E & a11y checks
k6 run tests/load/smoke.js        # p95 latency & error-rate gate
```

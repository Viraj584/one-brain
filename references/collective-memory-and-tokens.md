# Collective Memory, Pre-Assignment, Quota Failover & Token Conservation (v3.0)

This reference defines One-Brain v3.0's runtime state, upfront routing engine, quota-resilience layer, token-conservation budgets, and cross-agent `ui-forge` contract propagation.

For related specifications, see [routing-matrix.md](./routing-matrix.md), [plan-schema.md](./plan-schema.md), [software-engineering-playbook.md](./software-engineering-playbook.md), and [cli-adapters.md](./cli-adapters.md).

---

## 1. Shared Collective Memory Ledger (`memory.json` & `memory.md`)

One-Brain maintains a single shared ledger per orchestration run so every worker sees the mission, the complete team roster, disjoint file boundaries, upstream decisions, failover events, and active UI-Forge tokens without re-scanning the repository.

### 1.1 Storage Paths & Synchronization Lifecycle

| Artifact | Path | Format | Role |
| :--- | :--- | :--- | :--- |
| Run Machine Ledger | `<workspace>/.one-brain/runs/<run_id>/memory.json` | JSON | Canonical structured state mutated by `dispatch.py` under lock. |
| Run Worker Digest | `<workspace>/.one-brain/runs/<run_id>/memory.md` | Markdown | Human- and agent-readable mirror referenced by path inside worker prompts for deep lookup. |
| Project Summary Mirror *(optional)* | `<workspace>/.one-brain/collective-memory.md` | Markdown | Latest-run project-level snapshot for cross-session handoff across CLIs. |

**Update Lifecycle:**
1. **Phase 0 (Pre-Assignment):** Initialize `memory.json` and `memory.md` with `goal`, auto-detected `design_context`, the full upfront `roster`, and initial `token_metrics`.
2. **Pre-Task Dispatch:** Render the bounded `[COLLECTIVE ONE-BRAIN MEMORY]` block from `memory.json` into each worker's prompt.
3. **Post-Task / Post-Failover:** Atomically update `roster[].status`, append compact records to `completed_tasks[]` and `failovers[]`, recompute `token_metrics`, and rewrite `memory.json` + `memory.md`.
4. **Run Finalization:** Sync final `token_metrics` into `summary.json` and `report.md`, and optionally refresh `<workspace>/.one-brain/collective-memory.md`.

### 1.2 Canonical `memory.json` Schema

```json
{
  "run_id": "20261207-130512-a4f9c2",
  "goal": "Build billing workspace with Stripe webhooks, 3D usage globe, and test suite",
  "created_at": "2026-12-07T13:05:12+00:00",
  "updated_at": "2026-12-07T13:18:44+00:00",
  "design_context": {
    "detected": true,
    "design_contract_path": "design-contract.md",
    "design_md_path": "DESIGN.md",
    "palette_id": "SW-184",
    "design_school": "DS-02",
    "tokens": {
      "ground": "#0B0E14",
      "surface": "#141923",
      "ink": "#F3F5F8",
      "accent": "#E3643B"
    },
    "typography": "Instrument Serif + Inter + JetBrains Mono (tnum)",
    "active_budgets": {
      "fx": ["FX-12"],
      "md": ["MD-04", "MD-19"],
      "ta": ["TA-03"],
      "cr": ["CR-01..24"],
      "ai": ["AI-04", "AI-11"]
    },
    "references": ["T-01", "T-05"]
  },
  "roster": [
    {
      "task_id": "arch-contracts",
      "wave": 1,
      "assigned_agent": "codex",
      "tier": 0,
      "role": "Chief Architect & Deep Systems Engineer",
      "mode": "write",
      "file_scope": ["src/contracts/", "prisma/schema.prisma"],
      "depends_on": [],
      "use_ui_forge": false,
      "use_threejs": false,
      "status": "succeeded"
    },
    {
      "task_id": "billing-ui",
      "wave": 2,
      "assigned_agent": "agy",
      "tier": 0,
      "role": "Frontend / UI-Forge Specialist, Multimodal & Master Planner",
      "mode": "write",
      "file_scope": ["src/frontend/billing/"],
      "depends_on": ["arch-contracts"],
      "use_ui_forge": true,
      "use_threejs": false,
      "status": "succeeded"
    },
    {
      "task_id": "usage-globe-3d",
      "wave": 2,
      "assigned_agent": "kimi",
      "tier": 1,
      "role": "Tier-1 3D / WebGL / GLSL Shader Specialist & Creative UI-Forge Co-Builder",
      "mode": "write",
      "file_scope": ["src/frontend/globe/"],
      "depends_on": ["arch-contracts"],
      "use_ui_forge": true,
      "use_threejs": true,
      "status": "succeeded"
    },
    {
      "task_id": "webhook-crud",
      "wave": 2,
      "assigned_agent": "opencode",
      "tier": 2,
      "role": "Tier-2 Parallel Implementation, Testing & Vision-Spec Worker",
      "mode": "write",
      "file_scope": ["src/server/webhooks/"],
      "depends_on": ["arch-contracts"],
      "use_ui_forge": false,
      "use_threejs": false,
      "status": "succeeded"
    },
    {
      "task_id": "billing-tests",
      "wave": 2,
      "assigned_agent": "cline",
      "tier": 2,
      "role": "Tier-2 Structured File Edits, Tests & Verification Worker",
      "mode": "write",
      "file_scope": ["tests/billing/"],
      "depends_on": ["arch-contracts"],
      "use_ui_forge": false,
      "use_threejs": false,
      "status": "running"
    },
    {
      "task_id": "security-audit",
      "wave": 3,
      "assigned_agent": "cursor",
      "tier": 0,
      "role": "Full-Repo Auditor, Root-Cause Debugger & Code Reviewer",
      "mode": "read",
      "file_scope": [],
      "depends_on": ["billing-ui", "usage-globe-3d", "webhook-crud", "billing-tests"],
      "use_ui_forge": false,
      "use_threejs": false,
      "status": "pending"
    }
  ],
  "completed_tasks": [
    {
      "task_id": "arch-contracts",
      "wave": 1,
      "agent": "codex",
      "tier": 0,
      "status": "succeeded",
      "summary": "Locked InvoiceEvent, UsageSnapshot, and WebhookEnvelope TS interfaces + Prisma models.",
      "files_modified": ["src/contracts/billing.ts", "prisma/schema.prisma"],
      "decisions": [
        "Idempotency key stored as unique index on stripe_event_id",
        "Usage globe consumes normalized 0..1 intensity buckets per ISO-3166 region"
      ],
      "verification_notes": "npx tsc --noEmit (0 errors); prisma validate passed"
    }
  ],
  "failovers": [
    {
      "timestamp": "2026-12-07T13:11:02+00:00",
      "task_id": "webhook-crud",
      "from_agent": "kilo",
      "to_agent": "opencode",
      "trigger": "HTTP 429 rate limit",
      "worktree_reset": true,
      "attempt": 2
    }
  ],
  "token_metrics": {
    "total_tasks": 6,
    "tier0_tasks": 3,
    "tier1_tasks": 1,
    "tier2_tasks": 2,
    "offloaded_from_tier0_tasks": 3,
    "offloaded_from_tier0_pct": 50.0,
    "token_conservation_score": 50.0
  }
}
```

#### Field Constraints

| Top-Level Key | Type | Contract |
| :--- | :--- | :--- |
| `run_id` | `string` | Unique `YYYYMMDD-HHMMSS-<6hex>` identifier matching `.one-brain/runs/<run_id>`. |
| `goal` | `string` | Plan-level objective copied from `plan.json`. |
| `created_at` / `updated_at` | `string` (ISO-8601 UTC) | Creation and last atomic flush timestamps. |
| `design_context` | `object` | Auto-detected `design-contract.md` / `DESIGN.md` paths plus parsed palette, school, typography, and `FX-*`/`MD-*`/`TA-*`/`CR-*`/`AI-*` budgets. `detected: false` when absent. |
| `roster` | `array<RosterEntry>` | Complete upfront task table. `status` transitions: `pending` → `running` → `succeeded` \| `failed` \| `timeout` \| `merge_conflict` \| `delegated_to_host` \| `skipped_failed_dependency` \| `dry_run`. |
| `completed_tasks` | `array<CompletedTask>` | Append-only compact records (`summary` bounded `<=1200` chars when injected, `files_modified[]`, `decisions[]`, `verification_notes`). |
| `failovers` | `array<FailoverEvent>` | Audit trail of every quota/auth failover (`from_agent`, `to_agent`, `trigger`, `worktree_reset`, `attempt`). |
| `token_metrics` | `object` | Per-tier counts (`tier0_tasks`, `tier1_tasks`, `tier2_tasks`) and `offloaded_from_tier0_pct` (`(tier1 + tier2) / total * 100`). |

### 1.3 Worker Prompt Injection (`[COLLECTIVE ONE-BRAIN MEMORY]`)

Every worker prompt built by `dispatch.py` injects a compact `[COLLECTIVE ONE-BRAIN MEMORY]` section immediately after `[ONE-BRAIN WORKER CONTRACT]` (and alongside `[MANDATORY UI-FORGE DIRECTIVE]` / `[MANDATORY THREE.JS / 3D SKILL DIRECTIVE]` when enabled):

```markdown
[COLLECTIVE ONE-BRAIN MEMORY]
- Run ID: 20261207-130512-a4f9c2
- Mission: Build billing workspace with Stripe webhooks, 3D usage globe, and test suite
- Full Ledger (deep lookup only): .one-brain/runs/20261207-130512-a4f9c2/memory.md
- Active UI-Forge Contract: design-contract.md (DESIGN.md present) | Palette: SW-184 | School: DS-02 | FX: FX-12 | MD: MD-04, MD-19 | TA: TA-03

### Team Roster (Disjoint Scopes — Do Not Cross Sibling Boundaries)
| Wave | Task ID | Agent (Tier) | Mode | File Scope | Status |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `arch-contracts` | `codex` (T0) | `write` | `src/contracts/, prisma/schema.prisma` | `succeeded` |
| 2 | `billing-ui` | `agy` (T0) | `write` | `src/frontend/billing/` | `running` |
| 2 | `usage-globe-3d` | `kimi` (T1) | `write` | `src/frontend/globe/` | `running` |
| 2 | `webhook-crud` | `opencode` (T2) | `write` | `src/server/webhooks/` | `running` |
| 2 | `billing-tests` | `cline` (T2) | `write` | `tests/billing/` | `running` |
| 3 | `security-audit` | `cursor` (T0) | `read` | `(read-only)` | `pending` |

### Completed Upstream Digest (Bounded <=1200 chars/dep)
- `arch-contracts` (`codex`, T0): Locked InvoiceEvent, UsageSnapshot, and WebhookEnvelope TS interfaces + Prisma models. Files: `src/contracts/billing.ts`, `prisma/schema.prisma`. Checks: `tsc --noEmit` (0 errors).
```

**Design invariants:**
- **Boundary awareness:** Every worker sees every sibling's `file_scope` in one compact table row, preventing duplicate helper creation and merge conflicts.
- **Zero prompt bloat:** Deep transcripts stay on disk in `logs/<task_id>.stdout.log` and `memory.md`; only compact digests enter worker context.
- **UI/3D contract inclusion:** The `Active UI-Forge Contract` line is always populated when `design_context.detected` is true and task has `use_ui_forge` or `use_threejs` (including after failover to a backup agent).

---

## 2. Upfront Task-to-Agent Pre-Assignment (`dispatch.py plan`)

Rather than deciding agents lazily mid-wave, One-Brain v3.0 resolves the entire task roster upfront in **Phase 0** so the team roster is frozen in Collective Memory before Wave 1 starts.

### 2.1 CLI Invocation

```bash
# Preview upfront assignments (human table)
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> plan \
  --plan .one-brain/plan.json

# Emit enriched plan with locked agent/tier/ui_forge/threejs metadata
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> plan \
  --plan .one-brain/plan.json \
  --out .one-brain/assigned-plan.json

# Machine-readable JSON output or ignore active quota cooldowns
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> plan \
  --plan .one-brain/plan.json --ignore-cooldown --json
```

`dispatch.py orchestrate --plan <plan.json>` executes this exact Phase 0 pass automatically before provisioning Wave 1 worktrees. Passing `--out assigned-plan.json` persists the pre-assigned `agent`, `tier`, `use_ui_forge`, `use_threejs`, `wave`, and `routing_reason` fields so the Host Brain or CI pipeline can review/edit the roster before execution.

### 2.2 Deterministic 7-Step Pre-Assignment Algorithm

For each task in topological wave order, `dispatch.py` evaluates installed CLI health (`ok` / `shell_alias`), active cooldown entries in `.one-brain/quota-cooldown.json` (unless `--ignore-cooldown`), and the task's `agent`, `tier`, `kind`, `ui_forge`, and `prompt`:

| Priority | Match Condition | Primary Assignment | Fallback Chain | Mandatory Directives |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Explicit Agent Override** (`agent` is a concrete agent ID, not `"auto"` / `"tier0"` / `"tier1"` / `"tier2"`) | Requested `agent` | If on active cooldown or binary missing (and `allow_fallback=true`), walk that agent's `fallback_agents` | Preserves `ui_forge` / `threejs` flags if UI/3D task |
| **2** | **3D / WebGL / GLSL / Three.js** (`kind` in `3d_web`, `webgl`, `shaders`, `threejs`, `procedural_3d` OR 3D keywords: `three.js`, `threejs`, `webgl`, `webgpu`, `glsl`, `shader`, `r3f`, `gltf`, `glb`, `volumetric`, `raycasting`, `igloo`, `lusion`, `3d scene`, `3d model`) | `kimi` **(Tier 1 — Kimi 3.1 Pro)** | `agy` → `gemini` → `qwen` → `copilot` → `kiro` → `vibe` → `opencode` | `use_ui_forge=true`, `use_threejs=true` |
| **3** | **2D Frontend / UI / UX** (`kind` in `frontend`, `ui`, `ux`, `design`, `creative_ui` OR UI keywords: `ui`, `ux`, `frontend`, `dashboard`, `landing page`, `design system`, `tailwind`, `css`, `layout`, `navbar`, `modal`, `sidebar`, `hero`, `figma`, `stitch`, `ui-forge`) | `agy` **(Tier 0 — Antigravity)** | `kimi` → `gemini` → `qwen` → `copilot` → `kiro` → `vibe` → `opencode` → `codex` → `cursor` | `use_ui_forge=true` |
| **4** | **Architecture & Core Systems** (`kind` in `architecture`, `system_design`, `schema_design`, `backend_core`, `complex_refactor`, `algorithmic_debug`, `long_horizon` OR systems keywords) | `codex` **(Tier 0 — GPT-6.2 Astra Pro)** | Tier 1 (`gemini` → `copilot` → `kiro` → `vibe` → `qwen`) → `agy` → `cursor` → `opencode` | Standard contract |
| **5** | **Full-Repo Audits, Security & Debugging** (`kind` in `audit`, `review`, `security`, `debug`, `verification`, `repo_analysis`, `pr_review` OR audit keywords) | `cursor` **(Tier 0 — `grok` / Grok 4.7)** | Tier 1 (`gemini` → `copilot` → `kiro` → `qwen` → `vibe`) → `agy` → `codex` → `opencode` | Standard contract |
| **6** | **Deep Thinking & Research** (`kind` in `research`, `deep_think`, `planning`, `rfc`, `explore`, `analysis`, `spec`, `strategy`, `brainstorm`, `design_review` OR `--agent tier1` / `tier: 1`) | **Tier-1 Free Cloud Pool (round-robin):** `gemini`, `qwen` *(Nemotron 3 Ultra 550B)*, `kimi`, `copilot`, `kiro`, `vibe` | Remaining healthy Tier-1 → Tier-0 → Tier-2 | Standard contract + token-delegation hint on `read` |
| **7** | **Basic & Distributed Execution** (`kind` in `basic`, `worker`, `implement`, `feature`, `crud`, `tests`, `test`, `docs`, `doc`, `boilerplate`, `lint_fix`, `batch_edit`, `migration`, `scaffold`, `refactor_simple`, `format`, `chore`, `--agent tier2` / `tier: 2`, OR generic default with zero keyword matches) | **Tier-2 Distributed Pool (round-robin):** `opencode`, `kilo`, `cline` *(Muse Ember)*, `goose`, `aider` | Remaining healthy Tier-2 → `qwen` → `gemini` → `agy` | Standard contract |

**Round-Robin & Cooldown Coupling:**
- Tier-1 and Tier-2 pool selectors maintain independent monotonic round-robin cursors (`tier_rr_counters[1]`, `tier_rr_counters[2]`) filtered strictly to **healthy, non-cooldown** agents.
- If a task specifies an explicit `agent` that is currently on cooldown, Phase 0 immediately resolves to the first healthy fallback (recording the pre-assignment failover reason) unless `--no-fallback` or `--ignore-cooldown` is passed.
- See [routing-matrix.md](./routing-matrix.md) for full per-agent keyword tables and fallback chains.

---

## 3. Persistent Quota Cooldown & Runtime Failover

Rate limits and expired OAuth tokens persist across consecutive runs. One-Brain v3.0 replaces volatile run-only exhaustion with a **persistent workspace cooldown ledger** combined with atomic worktree rollback.

### 3.1 Cooldown Store (`quota-cooldown.json`)

- **Path:** `<workspace>/.one-brain/quota-cooldown.json`
- **Default TTL:** `900` seconds (15 minutes) via `quota_cooldown_seconds` in `config/agents.default.json`.
- **Override TTL:** Set `"quota_cooldown_seconds": 1800` (or `300`) in `~/.config/one-brain/agents.json` or `<workspace>/.one-brain/agents.json`.
- **Bypass Cooldown:** Pass `--ignore-cooldown` on `plan`, `route`, `run`, or `orchestrate` (e.g., immediately after re-authenticating a CLI with `kimi login` or refreshing an API key).
- **Automatic Expiry:** On load, any entry with `now_utc >= expires_at` is pruned automatically so recovered CLIs re-enter the pool without manual cleanup.

```json
{
  "version": "3.0.0",
  "updated_at": "2026-12-07T13:11:02+00:00",
  "agents": {
    "kilo": {
      "exhausted_at": "2026-12-07T13:11:02+00:00",
      "expires_at": "2026-12-07T13:26:02+00:00",
      "ttl_seconds": 900,
      "trigger": "status 429",
      "last_task_id": "webhook-crud",
      "run_id": "20261207-130512-a4f9c2"
    }
  }
}
```

### 3.2 Exact Quota / Rate-Limit / Auth Detection Triggers

When any worker exits non-zero, `dispatch.py` scans combined `stderr + stdout` against case-insensitive trigger patterns (`QUOTA_OR_AUTH_PATTERNS`):

| Category | Matched Patterns / Signatures |
| :--- | :--- |
| **HTTP / Rate Limit** | `(status\|http\|error\|code) ... 429`, `rate limit`, `rate-limit`, `rate_limit`, `too many requests` |
| **Usage & Quota Caps** | `usage limit`, `FreeUsageLimitError`, `quota exceeded`, `quota limit`, `quota exhausted`, `exceeded your current quota`, `insufficient_quota` |
| **Credit Exhaustion** | `credit exhausted`, `credits exhausted`, `credits depleted`, `credit limit` |
| **Auth & Credentials** | `not logged in`, `not authenticated`, `authentication required`, `authentication failed`, `missing api key`, `invalid api_key`, `no token`, `invalid credentials`, `unauthorized` |

Non-quota failures (syntax errors, failing unit tests, timeouts) do **not** place the agent on cooldown and do **not** trigger quota failover — they surface directly in `logs/<task_id>.stderr.log` for root-cause debugging.

### 3.3 Safe Runtime Retry Protocol

When a trigger matches and `attempt < max_runtime_failovers` (default **`5`** in v3.0, configurable in `agents.json`; disabled with `--no-fallback`):

1. **Mark Exhausted (Memory + Disk):** Under `exhausted_lock`, add `effective_agent` to the in-memory `exhausted_agents` set AND write a TTL record to `<workspace>/.one-brain/quota-cooldown.json` so sibling threads and subsequent runs skip it immediately.
2. **Clean Worktree Reset (Write Isolation):** If the task runs in `mode: "write"` inside an isolated git worktree (`is_worktree=True`), reset partial or corrupted edits before invoking the backup worker:
   ```bash
   git reset --hard HEAD
   git clean -fd
   ```
   *(Read-only tasks skip git reset because they never mutate the tree.)*
3. **Select Next Healthy Fallback:** Walk `agents[preferred_agent].fallback_agents` excluding `exhausted_agents | local_tried | active_cooldown_agents` and verify binary health (`ok` or `shell_alias`).
4. **Preserve Mandatory UI-Forge & Three.js Directives:** Re-render the worker prompt for the backup agent with **full directive preservation**:
   - If the task originally required `use_ui_forge=true`, keep `[MANDATORY UI-FORGE DIRECTIVE]` and `design_context` in the retry prompt even if the failover target is `gemini`, `qwen`, or `opencode`.
   - If the task originally required `use_threejs=true`, keep `[MANDATORY THREE.JS / 3D SKILL DIRECTIVE]` (`threejs-*` skills + `FX-*` + `T-01`/`T-05`) on the backup agent.
   - Save attempt artifacts with `.retry<N>` suffixes (`prompts/<id>.retry1.md`, `logs/<id>.retry1.stderr.log`) so the original failure remains inspectable.
5. **Log & Re-Execute:** Append the failover entry to `memory.json` (`failovers[]`), record `fallback_note` in the task result, and execute the retry (up to `max_runtime_failovers` retries per task).

---

## 4. Token-Conservation Playbook (60–80% Frontier Token Reduction)

Frontier Tier-0 tokens (`codex`, `agy`, `cursor`) are scarce and expensive. One-Brain cuts Tier-0 token burn by **60–80%** by separating irreversible thinking from parallel implementation and capping injected context.

### 4.1 Five Operational Rules

1. **Think Once in Wave 1 (Tier 0 / Tier 1):**
   - Route repo exploration, RFCs, and option comparison to **Tier 1 free cloud thinkers** (`gemini`, `qwen`, `copilot`, `kiro`, `vibe`) in `mode: "read"`.
   - Use **one** Tier-0 `codex` task (or Tier-1 overflow) to lock canonical contracts (`types.ts`, `schema.prisma`, `openapi.yaml`) and exact disjoint `file_scope` slices.
   - Never ask 5 parallel workers to each rediscover architecture from scratch.
2. **Fan Out Execution Wide in Wave 2 (Tier 2):**
   - Route CRUD handlers, unit/integration tests, migrations, CLI scripts, docs, lint fixes, and scaffolds to `"agent": "tier2"` (`opencode`, `kilo`, `cline`, `goose`, `aider`) in parallel isolated git worktrees.
   - Reserve `agy` strictly for 2D UI/UX (`ui-forge`) and `kimi` (Tier 1) for 3D/WebGL/GLSL (`ui-forge` + `threejs-*`).
3. **Bound Context Slices Strictly:**
   - **Upstream dependency digest:** `<= 1200` chars per `depends_on` entry in `[COLLECTIVE ONE-BRAIN MEMORY]` / `[UPSTREAM DEPENDENCY CONTEXT]`.
   - **Team roster:** Exactly **1 line per task** (task ID, agent/tier, mode, `file_scope`, status).
   - **Deep reference by path, not inline paste:** Point workers to `.one-brain/runs/<run_id>/memory.md`, `design-contract.md`, and exact contract files (`src/contracts/billing.ts`) instead of pasting whole files into every prompt.
   - **Worker result cap:** Truncate stored task summary to `<= 4000` chars; instruct workers to end with concise bulleted `Files Modified`, `Decisions`, and `Verification`.
4. **Prevent Whole-Repo Re-Reads:**
   - Always populate explicit `file_scope` arrays (e.g., `["src/server/webhooks/", "src/contracts/billing.ts"]` read ref) so Tier-2 workers read only their module and locked interfaces instead of running recursive `grep` / full-tree scans.
5. **Single-Pass Cross-Model Audit Gate (Wave 3):**
   - Run one read-only audit on `cursor` (`grok`) — or a Tier-1 model from a different family — scoped to the merged diff + acceptance criteria rather than re-reading unrelated code. See [software-engineering-playbook.md](./software-engineering-playbook.md) for the exact review checklist.

### 4.2 Token Conservation Score (TCS)

Every run computes and persists `token_metrics` in `memory.json`, `summary.json`, and `report.md`:

$$\text{Token Conservation Score (TCS)} = \frac{\text{Tier-1 Tasks} + \text{Tier-2 Tasks}}{\text{Total Tasks}} \times 100\%$$

| TCS Band | Interpretation | Action |
| :---: | :--- | :--- |
| **`< 50%`** | Over-burning Tier-0 frontier quota | Split Wave-2 implementation/tests/docs out of Tier 0 into `"agent": "tier2"` tasks; move Wave-1 exploration to `"agent": "tier1"`. |
| **`60% – 80%`** | **Target operating band** for full-stack feature delivery | Optimal balance: Tier 0 handles architecture, 2D UI-Forge, and final audit; Tier 1 handles research & 3D (`kimi`); Tier 2 builds parallel modules & tests. |
| **`> 80%`** | High-efficiency batch / refactor / test-generation run | Confirm any irreversible schema/security/UI work still received Tier-0/Tier-1 contract review. |

### 4.3 Common Token-Burn Anti-Patterns

| Anti-Pattern | Why It Burns Tokens | Fix |
| :--- | :--- | :--- |
| Monolithic Tier-0 task ("build backend + frontend + tests + docs") | Single Tier-0 agent spends 4× context window writing boilerplate & tests sequentially | Lock interfaces in Wave 1 (`codex`/`tier1`), fan out backend/tests/docs to `tier2`, UI to `agy`, 3D to `kimi` |
| Missing `file_scope` on Tier-2 tasks | Workers scan the entire repo to locate files and risk merge conflicts | Always specify tight disjoint `file_scope` paths in `plan.json` ([plan-schema.md](./plan-schema.md)) |
| Inline pasting full logs or specs into downstream prompts | Multiplies input tokens across every parallel worker | Enforce `<= 1200` chars per dependency digest; reference `memory.md` and contract files by path |
| Retrying a rate-limited CLI across 4 waves | Burns wall-clock time and retries on an exhausted endpoint | Persistent `quota-cooldown.json` (900s TTL) removes the agent across all remaining waves and runs |

---

## 5. Shared UI-Forge Data Integration

UI and 3D work fails when parallel agents invent conflicting palettes, typography, motion curves, or fallback rules. One-Brain v3.0 integrates `ui-forge` directly into Collective Memory so **`agy`**, **`kimi`**, and **any failover UI/3D builder** enforce one visual contract.

### 5.1 Auto-Detection into `memory.json` (`design_context`)

During Phase 0, `dispatch.py` scans the workspace in precedence order:
1. `<workspace>/design-contract.md`
2. `<workspace>/.ui-forge/design-contract.md`
3. `<workspace>/DESIGN.md`

When found, `dispatch.py` records the file path(s) and extracts key tokens (palette `SW-###` / hex roles, Design School `DS-01..04`, typography pairing, `FX-*`/`MD-*`/`TA-*`/`CR-*`/`AI-*` IDs, and reference IDs) into `memory.json -> design_context`, then surfaces them in every UI/3D worker's `[COLLECTIVE ONE-BRAIN MEMORY]` header.

### 5.2 Surfaced `ui-forge` Catalogs & Blueprints

Whenever `use_ui_forge` or `use_threejs` is active (on `agy`, `kimi`, or a failover backup), workers are directed to `~/.agents/skills/ui-forge/SKILL.md` and its exact indexed catalogs:

| Catalog IDs | Source Reference (under `~/.agents/skills/ui-forge/references/`) | Enforced Application |
| :--- | :--- | :--- |
| **`SW-001..348`** | `color-systems.md` & `data/sanzo-wada-348.json` | Verified anti-slop color palettes (ground, surface, ink, accent roles; zero generic purple/neon slop). |
| **`CR-01..24`** | `design-engineering-craft.md` | 24 micro-craft rules: token-only styling, elevation, 9 interactive states, typography scale, `break-ui` resilience (`CR-13`), CLS control (`CR-14`). |
| **`PC-01..16`** | `design-engineering-craft.md` | 16 named polish & audit passes (`/audit`, `/unslop`, `/break-ui`, `/fix-layout-shift`, `/harden-states`, `/learn-taste`, copy unslop `PC-04`, etc.). |
| **`AI-01..20`** | `ai-ux-patterns.md` | 20 AI-native & agentic UX patterns (streaming, stop/recovery controls, human approval gates, provenance, confidence states). |
| **`DS-01..04`** | `design-md-and-schools.md` | 4 signature Design Schools + portable project-root `/DESIGN.md` cross-session memory & `## Learned Taste Rules`. |
| **`FX-01..36`** | `visual-effects.md` | 36 visual, spatial & WebGL effects (max 1 flagship spatial/WebGL effect per viewport + static fallback). |
| **`MD-01..34`** | `motion-design.md` | 34 motion recipes & spring/timing physics with mandatory `prefers-reduced-motion` fallbacks. |
| **`TA-01..32`** | `text-animations.md` | 32 kinetic typography recipes (budget: `<= 1` hero + `<= 2` micro/scroll per viewport; accessible split-text ARIA). |
| **`T-01` Lusion & `T-05` Igloo Inc.** | `ui-inspiration-dataset.md` + `~/.agents/skills/threejs-*/SKILL.md` | Flagship 3D WebGL narrative blueprints for `kimi` (Kimi 3.1 Pro): procedural `<Lightformer>` lighting (no fragile external `.hdr` CDNs), Draco/KTX2 local `.glb` pipelines, GPU disposal, and reduced-motion fallbacks. |

### 5.3 Cross-Agent Consistency & Preflight Gate

- **Single Visual Source of Truth:** Lock `design-contract.md` (and optional `/DESIGN.md`) in Wave 1 before fanning out `agy` (2D shell/screens) and `kimi` (3D/WebGL stage) in Wave 2 on disjoint directories (e.g., `src/frontend/ui/` vs. `src/frontend/scene/`).
- **Mandatory Preflight Command:** Before UI/3D code generation and before Wave-3 merge sign-off, verify the contract exits `0`:
  ```bash
  node ~/.agents/skills/ui-forge/scripts/anti-slop-preflight.mjs <workspace>/design-contract.md
  ```
- **Failover Integrity:** If `agy` hits a quota limit and fails over to `kimi` (or `kimi` fails over to `agy` / `gemini` / `qwen`), `dispatch.py` preserves `design_context`, `[MANDATORY UI-FORGE DIRECTIVE]`, and `[MANDATORY THREE.JS / 3D SKILL DIRECTIVE]` on the backup worker so visual tokens and Three.js disposal/fallback rules remain unbroken across the entire run.

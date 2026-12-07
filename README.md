# One-Brain v3.0 — Multi-Agent Orchestrator Skill

> Portable 3-tier multi-agent orchestrator with **Shared Collective Memory**, **Upfront Task-to-Agent Pre-Assignment**, **Persistent Quota-Cooldown Failover**, **Token Conservation Metrics**, **Failover-Proof `ui-forge` + `threejs-*` Enforcement**, and a bundled **Software Engineering Knowledge Base**.

Whichever coding CLI you start in becomes the **Host Brain**. One-Brain coordinates **14 coding CLIs** across **3 tiers** in isolated git worktrees so frontier thinking tokens are conserved, parallel tasks run concurrently without stepping on each other, and every worker stays aligned through one shared memory ledger.

---

## Architecture at a Glance

| Tier | Agents (14 Total) | Purpose |
| :--- | :--- | :--- |
| **Tier 0 — Flagship Frontier Brains** | `codex` (GPT-6.2 Astra Pro), `agy` (Antigravity + **`ui-forge`**), `cursor` (`grok` / Grok 4.7) | Irreversible system architecture, 2D UI-Forge design/implementation, final cross-model security & diff audits. |
| **Tier 1 — Free Cloud Thinkers & 3D/WebGL** | `gemini`, `qwen` (**NVIDIA Nemotron 3 Ultra 550B**), `kimi` (**Kimi 3.1 Pro** + `ui-forge` + `threejs-*`), `copilot`, `kiro`, `vibe` | Deep thinking, repo research, RFCs, **3D/WebGL/GLSL worlds (`kimi`)**, and automatic Tier-0 overflow. |
| **Tier 2 — Distributed Basic Workers** | `opencode` (Nemotron 3.5 Super VL), `kilo`, `cline` (**Muse Ember**), `goose`, `aider` | Parallel CRUD, APIs, unit/integration tests, docs, migrations, lint/build fixes — round-robined in isolated git worktrees. |

---

## What's New in v3.0

- **Shared Collective Memory (`memory.json`, `memory.md`, `.one-brain/collective-memory.md`)** — Every worker prompt receives `[COLLECTIVE ONE-BRAIN MEMORY]` listing the overall mission, full upfront team roster (`<<< YOU` highlights the current worker's role & file scope), active project UI specs (`design-contract.md` / `DESIGN.md`), and compact teammate findings.
- **Upfront Task-to-Agent Pre-Assignment (`dispatch.py plan`)** — Decides beforehand which agent & tier owns every task based on task kind, prompt signals, UI/3D flags, active cooldowns, and round-robin tier pools.
- **Persistent Quota Cooldown & Auto-Failover (`quota-cooldown.json`)** — Detects quota, 429 rate-limit, credit exhaustion, and auth errors; persists a `900s` cooldown so back-to-back runs skip exhausted CLIs; resets worktrees cleanly and fails over up to 5 times per task.
- **Token Conservation Score** — Tracks `% offloaded from Tier 0` across `plan`, `memory.md`, `summary.json`, and `report.md` while bounding upstream digests so workers never waste tokens re-reading unrelated files.
- **Failover-Proof `ui-forge` v3 + `threejs-*` Bridge** — Every 2D UI and 3D WebGL task injects the full [`ui-forge`](https://github.com/Viraj584/ui-forge) catalog (`SW-001..348`, `CR-01..24`, `PC-01..16`, `AI-01..20`, `DS-01..04`, `FX-01..36`, `MD-01..34`, `TA-01..32`, `T-01` Lusion, `T-05` Igloo Inc., `anti-slop-preflight.mjs`) plus installed `threejs-*` skills — even after quota failover.
- **Bundled Software Engineering Playbook & Curated Dev Resources** — Injects task-matched engineering standards (`SE-ARCH`, `SE-API`, `SE-DB`, `SE-SEC`, `SE-TEST`, `SE-DEBUG`, `SE-OPS`, `SE-GIT`, `SE-UI`) and links canonical open-source/web references for every phase of the SDLC.

---

## Quick Start

### 1. Install / Register Across Your CLIs
```bash
# Clone into ~/.agents/skills/one-brain (or register from your local checkout)
./scripts/install.sh
./scripts/install.sh --status
```

### 2. Run Preflight Health Check
```bash
python3 scripts/dispatch.py --cwd /path/to/repo doctor
```

### 3. Preview Upfront Assignments & Token Savings
```bash
python3 scripts/dispatch.py --cwd /path/to/repo plan \
  --plan examples/fullstack-feature-plan.json \
  --out .one-brain/assigned-plan.json
```

### 4. Dry-Run & Execute a Multi-Wave DAG
```bash
python3 scripts/dispatch.py --cwd /path/to/repo orchestrate \
  --plan .one-brain/plan.json --host agy --dry-run

python3 scripts/dispatch.py --cwd /path/to/repo orchestrate \
  --plan .one-brain/plan.json --host agy
```

### 5. Run the Built-In Verification Suite
```bash
python3 scripts/verify_one_brain.py
```

---

## Directory Layout

```text
one-brain/
├── SKILL.md                                  # Master skill instructions loaded by host CLIs
├── README.md                                 # Overview & quick-start guide
├── config/
│   └── agents.default.json                   # 14-agent 3-tier registry, routing keywords & fallback chains
├── scripts/
│   ├── dispatch.py                           # Zero-dependency Python 3.9+ orchestrator & CLI dispatcher
│   ├── install.sh                            # Cross-CLI symlink installer
│   └── verify_one_brain.py                   # Automated end-to-end verification suite
├── references/
│   ├── collective-memory-and-tokens.md       # Collective Memory schema, upfront plan, cooldown & token guide
│   ├── software-engineering-playbook.md      # Actionable SDLC rules (SE-ARCH..SE-UI) injected into workers
│   ├── awesome-dev-resources.md              # Curated canonical web & open-source SE references
│   ├── routing-matrix.md                     # 3-tier routing rules & fallback chains
│   ├── plan-schema.md                        # plan.json DAG specification & execution semantics
│   └── cli-adapters.md                       # Headless CLI flags, auth setup & Ollama local config
└── examples/
    └── fullstack-feature-plan.json           # End-to-end 3-tier token-conserving sample plan
```

---

## Requirements

- Python 3.9+ (zero external packages — stdlib only)
- Git (recommended for parallel isolated worktrees; non-git directories run write waves sequentially)
- One or more supported coding CLIs (`codex`, `agy`, `grok`, `gemini`, `qwen`, `kimi`, `copilot`, `kiro-cli`, `vibe`, `opencode`, `kilo`, `cline`, `goose`, `aider`)
- Optional: [`ui-forge`](https://github.com/Viraj584/ui-forge) and `threejs-*` skills under `~/.agents/skills/` for frontend & 3D WebGL enforcement.

---
name: one-brain
description: >-
  Hierarchical 3-tier multi-agent orchestrator skill (v3.0) with Shared Collective
  Memory, upfront task-to-agent pre-assignment, persistent quota-cooldown failover,
  token-conservation reporting, full ui-forge + threejs-* UI/3D enforcement, and a
  bundled software-engineering knowledge base. Coordinates 15 coding CLIs across
  Tier 0 (codex, agy + ui-forge, cursor/grok), Tier 1 (gemini, qwen on Nemotron 3
  Ultra 550B, kimi on Kimi 3.1 Pro for 3D/WebGL, hermes on NVIDIA poolside/laguna-xs-2.1,
  copilot, kiro, vibe), and Tier 2 distributed workers (opencode, kilo, cline on
  Muse Ember, goose, aider).
---

# One-Brain v3.0 — Collective Memory & 3-Tier Hierarchical Multi-Agent Orchestrator

Coordinate **15 coding CLIs** across **3 tiers** from **one brain**, regardless of which CLI you start in. Every agent shares a live **Collective Memory** (`memory.json`, `memory.md`, `.one-brain/collective-memory.md`) so every worker knows the full mission, the upfront team roster, its exact role (`<<< YOU`), active `ui-forge` design specs, and compact findings from upstream teammates. Before any worker runs, **Phase 0 Upfront Pre-Assignment** (`dispatch.py plan`) decides which agent and tier owns each task based on the task itself, preserves flagship Tier-0 tokens by routing research to Tier 1 and fanning out basic work across Tier 2 workers in isolated git worktrees, and persists quota/auth cooldowns (`quota-cooldown.json`) for automatic runtime failover.

## Anti-Recursion Guard (Read First)

Check the environment before doing anything:
- If `ONE_BRAIN_DEPTH` is set to `1` or higher (or your prompt begins with `[ONE-BRAIN WORKER CONTRACT]`), **DO NOT** follow this orchestration workflow. Execute only your assigned worker task directly and return your concise summary.

## Core v3.0 Pillars

1. **Shared Collective Memory (`memory.json` & `memory.md`)** — Initialized before Wave 1 and updated after every task. Every worker prompt receives `[COLLECTIVE ONE-BRAIN MEMORY]` with the mission goal, full pre-assigned roster (marking `<<< YOU`), active project UI specs (`design-contract.md` / `DESIGN.md`), and bounded 350-char digests of recent teammate results (saving tokens vs. re-scanning the repo). See [references/collective-memory-and-tokens.md](./references/collective-memory-and-tokens.md).
2. **Upfront Task-to-Agent Pre-Assignment (`dispatch.py plan`)** — Decides beforehand which agent & tier handles each task in `plan.json` (respecting active cooldowns, 3D/UI signals, tier pools, and round-robin distribution) and saves `assigned-plan.json` before execution starts.
3. **Quota Exhaustion Failover + Persistent Cooldown (`quota-cooldown.json`)** — Any worker failing with a quota, rate-limit (429), credit, or auth error is recorded in `.one-brain/quota-cooldown.json` (TTL `900s`), its isolated git worktree is cleanly reset (`git reset --hard HEAD && git clean -fd`), and `dispatch.py` automatically retries on the next healthy fallback agent (up to `max_runtime_failovers: 5`). Subsequent runs skip cooled-down CLIs automatically until TTL expires (override with `--ignore-cooldown`).
4. **Token Conservation Engine & Score** — Keeps Tier-0 flagship brains strictly on irreversible architecture, 2D UI-Forge craft, and final cross-model audits; routes research/3D to Tier 1 and round-robins parallel CRUD, tests, docs, migrations, and chores across Tier 2. Every `plan`, `memory.md`, `summary.json`, and `report.md` prints the **Token Conservation Score (`% offloaded from Tier 0`)**.
5. **Mandatory `ui-forge` v3 + `threejs-*` Enforcement (Failover-Proof)** — Every UI/frontend/3D task automatically injects the full `ui-forge` v3 catalog (`SW-001..348`, `CR-01..24`, `PC-01..16`, `AI-01..20`, `DS-01..04`, `FX-01..36`, `MD-01..34`, `TA-01..32`, `T-01` Lusion, `T-05` Igloo Inc., `anti-slop-preflight.mjs`) — and 3D tasks also inject all installed `threejs-*` skills. Directives stay active even if the task fails over to a backup CLI.
6. **Bundled Software Engineering Knowledge Base** — Every worker prompt receives `[SOFTWARE ENGINEERING STANDARDS]` pointing to applicable rule groups (`SE-ARCH`, `SE-API`, `SE-DB`, `SE-SEC`, `SE-TEST`, `SE-DEBUG`, `SE-OPS`, `SE-GIT`, `SE-UI`) in [references/software-engineering-playbook.md](./references/software-engineering-playbook.md) alongside curated canonical web/repo docs in [references/awesome-dev-resources.md](./references/awesome-dev-resources.md).

## 3-Tier Hierarchical Routing Matrix

### Tier 0 — Flagship Frontier Brains (High-Stakes Architecture, 2D UI-Forge & Final Audits)
| Agent ID | CLI | Primary Role | Route Here For |
| :--- | :--- | :--- | :--- |
| `codex` | `codex` *(GPT-6.2 Astra Pro)* | **Chief Architect & Deep Systems** | Core system architecture, DB/API schemas, concurrency/algorithmic bugs, gnarly multi-file refactors. |
| `agy` | `agy` *(Antigravity + **`ui-forge`**)* | **Frontend / UI-Forge Specialist & Brain** | All 2D frontend/UI/UX/CSS work (**MUST invoke `ui-forge`**), multimodal/browser flows, MCP wiring, synthesis. |
| `cursor` | `grok` *(Cursor CLI / Grok 4.7)* | **Full-Repo Auditor & Cross-Model Reviewer** | Independent PR/diff review, security audits, root-cause debugging, pre-merge verification gate. |

### Tier 1 — Free Cloud Deep Thinking, Research & 3D/WebGL (`--agent tier1`)
| Agent ID | CLI | Active Model / Quota | Route Here For |
| :--- | :--- | :--- | :--- |
| `gemini` | `gemini` *(@google/gemini-cli)* | Gemini Free / Code Assist | Deep thinking, codebase research, RFCs, architectural tradeoffs, planning. |
| `qwen` | `qwen` *(@qwen-code/qwen-code)* | **NVIDIA Nemotron 3 Ultra 550B** | Frontier-scale deep reasoning, codebase mapping, complex algorithms & architecture overflow. |
| `kimi` | `kimi` *(Kimi Code CLI v2.9)* | **Kimi 3.1 Pro** *(+ `ui-forge` + `threejs-*`)* | **3D modeling, Three.js / R3F, custom GLSL shaders, Igloo/Lusion WebGL worlds**, and `agy`'s #1 UI fallback. |
| `hermes` | `hermes` *(Hermes Agent)* | **NVIDIA `poolside/laguna-xs-2.1`** | Deep reasoning, autonomous tool-calling coding, specs, refactors & NVIDIA NIM failover. |
| `copilot` | `copilot` *(@github/copilot)* | GitHub Copilot Free (OAuth) | Research, spec planning, workflow/PR strategy, design review. |
| `kiro` | `kiro-cli` *(AWS Kiro Free)* | 50 credits/mo (Sonnet / open-weight) | Spec-driven architecture, deep requirements, RFC specs. |
| `vibe` | `vibe` *(Mistral Vibe)* | Mistral free tier / BYOK | Research, hypothesis analysis, brainstorming, benchmark analysis. |

### Tier 2 — Fast Open-Source / Local Distributed Workers (`--agent tier2`)
Handed basic & parallel work by Tier-0/Tier-1 models via automatic round-robin distribution across healthy workers in isolated git worktrees:

| Agent ID | CLI | Active Backend | Route Here For |
| :--- | :--- | :--- | :--- |
| `opencode` | `opencode` | Nemotron 3.5 Super VL / Free / Ollama | Parallel features, CRUD/endpoints, unit/integration tests, vision-spec (`--attach`). |
| `kilo` | `kilo` | Kilo Free Router / OpenRouter `:free` / Ollama | Parallel implementation, docs, README/changelog, batch edits, `--attach`. |
| `cline` | `cline` | **Muse Ember** / OpenRouter / Ollama | Structured headless JSON edits, tests, lint/build fix loops, scaffolds. |
| `goose` | `goose` | Ollama / OpenRouter `:free` / Gemini / Groq | Autonomous scripts, migrations, CI/Makefile chores, test loops. |
| `aider` | `aider` | Ollama / OpenRouter `:free` / Groq | Fast git-native simple refactors, boilerplate, formatting, tests. |

For full routing precedence, token-saving patterns, and fallback chains, see [references/routing-matrix.md](./references/routing-matrix.md) and [references/collective-memory-and-tokens.md](./references/collective-memory-and-tokens.md).

## Orchestration Workflow

### Step 1 — Preflight Health & Cooldown Check
Run `doctor` to inspect all 15 CLIs, active `[COOL]` quota cooldowns, git repo state, `ollama`, and `ui-forge`:
```bash
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> doctor
```

### Step 2 — Upfront Pre-Assignment (`plan`) Before Running Anything
Write `.one-brain/plan.json` (see [references/plan-schema.md](./references/plan-schema.md) and [examples/fullstack-feature-plan.json](./examples/fullstack-feature-plan.json)), then preview & lock upfront task assignments and Token Conservation Score:
```bash
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> plan \
  --plan .one-brain/plan.json --out .one-brain/assigned-plan.json
```
- **Wave 1 (Think & Research):** Assign research/specs to `tier1` and architecture/contracts to `codex` (`mode: "read"` or contract-only `file_scope`).
- **Wave 2 (Distributed Parallel Build):** Hand off CRUD, tests, docs, migrations, and chores to `"agent": "tier2"` with disjoint `file_scope` paths (round-robined across `opencode`, `kilo`, `cline`, `goose`, `aider`). Route 2D UI to `agy` (`ui_forge: true`) and 3D/WebGL/GLSL to `kimi` (`kind: "3d_web"`).
- **Wave 3 (Cross-Model Audit Gate):** Finish with a read-only audit on `cursor` (or a Tier-1 reviewer from a different model family).

### Step 3 — Dry-Run & Execute with Collective Memory
```bash
# 1. Validate DAG, Collective Memory layout, and exact commands without running workers
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> orchestrate \
  --plan .one-brain/plan.json --host <your_cli_id> --dry-run

# 2. Execute waves in parallel isolated git worktrees
python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> orchestrate \
  --plan .one-brain/plan.json --host <your_cli_id>
```
- Pass `--skip-host-tasks` if you (the Host Brain) prefer to execute tasks assigned to your own CLI natively.
- Pass `--ignore-cooldown` only if you want to retry an agent whose quota cooldown TTL has not expired yet.
- Quick single-task delegation still works via `dispatch.py route` and `dispatch.py run --agent tier1|tier2|auto`.

### Step 4 — Inspect Collective Memory, Verify & Clean Up
1. Inspect `.one-brain/runs/<run_id>/memory.md`, `report.md`, and `summary.json` (or run `dispatch.py --cwd <workspace> status`).
2. Run project build/test/lint checks (plus `node ~/.agents/skills/ui-forge/scripts/anti-slop-preflight.mjs` on UI builds).
3. Clean up temporary worktrees/branches if needed:
   ```bash
   python3 <skill_dir>/scripts/dispatch.py --cwd <workspace> cleanup
   ```

## Reference Modules & Verification

| File | Purpose |
| :--- | :--- |
| [references/collective-memory-and-tokens.md](./references/collective-memory-and-tokens.md) | `memory.json`/`memory.md` schema, upfront `plan` precedence, `quota-cooldown.json`, Token Conservation Playbook, shared `ui-forge` bridge. |
| [references/software-engineering-playbook.md](./references/software-engineering-playbook.md) | Concise SDLC engineering rules (`SE-ARCH`, `SE-API`, `SE-DB`, `SE-SEC`, `SE-TEST`, `SE-DEBUG`, `SE-OPS`, `SE-GIT`, `SE-UI`) injected into workers. |
| [references/awesome-dev-resources.md](./references/awesome-dev-resources.md) | Curated canonical open-source & web software engineering references mapped by tier and task kind. |
| [references/routing-matrix.md](./references/routing-matrix.md) | 3-tier routing table, round-robin rules, and quota fallback chains. |
| [references/plan-schema.md](./references/plan-schema.md) | `plan.json` schema, wave execution semantics, worktree isolation, and upstream handoff. |
| [references/cli-adapters.md](./references/cli-adapters.md) | Headless CLI flags, auth commands, local Ollama setup, and custom `agents.json` overrides. |

Verify skill integrity and runtime behavior any time with:
```bash
python3 <skill_dir>/scripts/verify_one_brain.py
```

Register this skill across installed CLIs with:
```bash
<skill_dir>/scripts/install.sh            # Global install across supported CLIs
<skill_dir>/scripts/install.sh --status   # Verify registrations
```

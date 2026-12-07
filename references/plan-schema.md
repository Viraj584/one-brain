# `plan.json` DAG Schema Reference (v3.0)

Use this schema when writing `.one-brain/plan.json` for `scripts/dispatch.py plan --plan <file>` and `scripts/dispatch.py orchestrate --plan <file>`.

For Collective Memory outputs (`memory.json`, `memory.md`), quota cooldowns, and token-saving guidelines, see [collective-memory-and-tokens.md](./collective-memory-and-tokens.md).

## Top-Level Fields

| Field | Type | Required | Description |
| :--- | :--- | :---: | :--- |
| `goal` | `string` | yes | High-level mission written into Collective Memory (`memory.json`/`memory.md`), every worker prompt, `report.md`, and `summary.json`. |
| `tasks` | `array<Task>` | yes | Ordered list of tasks forming an acyclic dependency graph (DAG). |

## Task Object Fields

| Field | Type | Required | Default | Description |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `string` | yes | — | Unique slug (e.g. `research-spec`, `arch-contract`, `web-ui`, `webgl-hero`, `crud-worker-1`, `final-audit`). |
| `prompt` | `string` | yes | — | Clear, actionable task instructions and acceptance criteria. |
| `agent` | `string` | no | `"auto"` | Any agent ID (`codex`, `cursor`, `agy`, `gemini`, `qwen`, `kimi`, `copilot`, `kiro`, `vibe`, `opencode`, `kilo`, `cline`, `goose`, `aider`), tier pool (`"tier0"`, `"tier1"`, `"tier2"`), or `"auto"`. |
| `tier` | `integer` | no | `null` | Optional explicit tier selector: `0` (Flagship Brains), `1` (Free Cloud Deep Thinkers, Researchers & Kimi 3D/WebGL), `2` (Fast Distributed Basic Workers). |
| `kind` | `string` | no | `null` | Routing hint: Tier 0 (`architecture`, `frontend`, `ui`, `audit`, `security`, `review`), Tier 1 (`research`, `deep_think`, `planning`, `rfc`, `explore`, `analysis`, `spec`, `3d_web`, `webgl`, `shaders`, `threejs`, `procedural_3d`, `creative_ui`), Tier 2 (`basic`, `worker`, `implement`, `crud`, `tests`, `docs`, `boilerplate`, `lint_fix`, `batch_edit`, `migration`, `scaffold`, `refactor_simple`, `chore`). Also selects matching rule groups in [software-engineering-playbook.md](./software-engineering-playbook.md). |
| `mode` | `string` | no | `"write"` | `"read"` (read-only analysis/research/review; no worktree) or `"write"` (edits files; isolated worktree when parallelized in git). |
| `file_scope` | `array<string>` | no | `[]` | Allowed directories/files/globs (e.g. `["src/frontend/", "package.json"]`). Shown in Collective Memory roster so teammates never collide, and checked on merge. |
| `depends_on` | `array<string>` | no | `[]` | Task IDs that must finish before this task starts. Upstream summaries are automatically injected into this task's prompt. |
| `ui_forge` | `boolean` | no | auto | Set `true` to force the mandatory `ui-forge` v3 directive (preserved even on quota failover). Automatically inferred for UI/frontend/3D kinds & keywords. |
| `attachments` | `array<string>` | no | `[]` | File/image paths passed via `--file` (`opencode`), `-f` (`kilo`), or `-i` (`codex`). |
| `model` | `string` | no | config | Optional one-off model override for this task. |
| `timeout_seconds` | `integer` | no | `900` | Per-task execution timeout. |

## Execution Semantics (v3.0)

1. **Phase 0 — Upfront Pre-Assignment & Collective Memory Init**:
   - Before Wave 1 starts, `dispatch.py` loads `.one-brain/quota-cooldown.json`, calls `pre_assign_plan()` to assign every task to its exact agent and tier upfront, writes `.one-brain/runs/<run_id>/assigned-plan.json`, and initializes Collective Memory (`memory.json`, `memory.md`, and `.one-brain/collective-memory.md`).
   - You can preview or freeze assignments beforehand via `dispatch.py plan --plan plan.json --out assigned-plan.json`.
2. **Collective Memory & Standards Injection**:
   - Every worker prompt automatically receives `[ONE-BRAIN WORKER CONTRACT]`, `[COLLECTIVE ONE-BRAIN MEMORY]` (highlighting `<<< YOU` plus active project `design-contract.md`/`DESIGN.md` and compact findings from completed teammates), `[SOFTWARE ENGINEERING STANDARDS]` (pointing to relevant `SE-*` rule groups), and—for UI/3D tasks—`[MANDATORY UI-FORGE DIRECTIVE]` and `[MANDATORY THREE.JS / 3D SKILL DIRECTIVE]`.
3. **Wave Scheduling & Round-Robin Distribution**:
   - Tasks are topologically sorted into waves. Every task in Wave $N$ has all its `depends_on` satisfied in Waves $1 \dots N-1$.
   - Parallel tasks targeting `tier1` or `tier2` are pre-assigned **round-robin** across all healthy, non-cooled-down CLIs in that tier.
4. **Runtime Quota/Auth Auto-Failover & Cooldown Persistence**:
   - If a worker exits non-zero due to a quota limit, rate limit (429), credit exhaustion, or missing auth, `dispatch.py` records it in `.one-brain/quota-cooldown.json` (TTL `900s`), resets its isolated git worktree cleanly (for write tasks), and retries on the next healthy fallback agent (up to `max_runtime_failovers: 5`) while keeping `ui-forge` / `threejs-*` directives intact.
5. **Git Worktree Isolation & Sequential Merges**:
   - When a wave has 2+ `write` tasks inside a git repo, `dispatch.py` creates `.one-brain/runs/<run_id>/worktrees/<task_id>` on branch `one-brain/<run_id>/<task_id>`.
   - After the wave completes, changes from each worktree are committed on its branch and merged sequentially (`git merge --no-ff`) into the base branch, and `changed_files` are recorded into Collective Memory.
   - If a merge conflict occurs, the merge is cleanly aborted, the task branch + worktree are preserved, and dependent downstream tasks are marked `skipped_failed_dependency`.
6. **Token Conservation Reporting**:
   - `memory.json`, `summary.json`, and `report.md` report `token_metrics` (`tier0_tasks`, `tier1_tasks`, `tier2_tasks`, `offloaded_from_tier0_pct`, `failover_events`).

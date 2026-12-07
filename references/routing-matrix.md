# Routing Matrix & 3-Tier Token-Conservation Guidelines (v3.0)

One-Brain v3.0 decides **beforehand** which agent and tier owns every task (`dispatch.py plan`), shares one **Collective Memory** (`memory.json` / `memory.md`) across the entire team, and separates **deep thinking & research** from **basic parallel execution** so premium Tier-0 quotas are conserved and multi-module work completes faster.

For full Collective Memory schemas, quota cooldown TTL mechanics, and token-saving budgets, see [collective-memory-and-tokens.md](./collective-memory-and-tokens.md). For engineering standards injected into every worker prompt, see [software-engineering-playbook.md](./software-engineering-playbook.md).

---

## 1. The 3-Tier Hierarchy (15 Agents)

### Tier 0 — Flagship Frontier Brains
Reserve strictly for irreversible architectural choices, 2D frontend craft (`ui-forge`), and final cross-model security audits:

| Agent ID | CLI | Superpower | Best Kinds | Fallback Chain |
| :--- | :--- | :--- | :--- | :--- |
| `codex` | `codex` (GPT-6.2 Astra Pro) | Frontier systems architecture, concurrency, complex refactors | `architecture`, `system_design`, `schema_design`, `backend_core`, `complex_refactor`, `algorithmic_debug`, `long_horizon` | `gemini -> copilot -> kiro -> vibe -> qwen -> agy -> cursor -> opencode` |
| `agy` | `agy` + **`ui-forge`** | Gemini frontier 2D UI/UX, multimodal/browser QA, MCP wiring | `frontend`, `ui`, `ux`, `design`, `synthesis`, `mcp`, `multimodal` | `kimi -> gemini -> qwen -> copilot -> kiro -> vibe -> opencode -> codex -> cursor` |
| `cursor` | `grok` (Grok 4.7) | Repo-wide cross-model diff audit, security, root-cause debug | `review`, `audit`, `security`, `debug`, `repo_analysis`, `verification`, `pr_review` | `gemini -> copilot -> kiro -> qwen -> vibe -> agy -> codex -> opencode` |

### Tier 1 — Free Cloud Deep Thinking, Research & 3D/WebGL
Use via `--agent tier1`, `"tier": 1`, or kinds `research`, `deep_think`, `planning`, `rfc`, `explore`, `analysis`, `spec`, `strategy`, `brainstorm`, `design_review`, `3d_web`, `webgl`, `shaders`, `threejs`, `procedural_3d`, `creative_ui`. Also serves as the **automatic runtime failover pool** when Tier-0 brains hit usage limits:

| Agent ID | CLI | Active Model / Quota | Best Kinds |
| :--- | :--- | :--- | :--- |
| `gemini` | `gemini` (`@google/gemini-cli`) | Gemini API free tier / Code Assist | `research`, `deep_think`, `planning`, `rfc`, `explore`, `analysis`, `spec` |
| `qwen` | `qwen` (`@qwen-code/qwen-code`) | **NVIDIA Nemotron 3 Ultra 550B** | `research`, `deep_think`, `analysis`, `explore` |
| `kimi` | `kimi` (Kimi Code CLI v2.9) | **Kimi 3.1 Pro** (`+ ui-forge + threejs-*`) | `3d_web`, `webgl`, `shaders`, `threejs`, `procedural_3d`, `creative_ui` |
| `hermes` | `hermes` (Hermes Agent) | **NVIDIA `poolside/laguna-xs-2.1`** | `research`, `deep_think`, `planning`, `analysis`, `spec`, `explore`, `implement`, `feature`, `refactor_simple` |
| `copilot` | `copilot` (`@github/copilot`) | GitHub Copilot Free (OAuth) | `research`, `planning`, `design_review`, `strategy`, `spec` |
| `kiro` | `kiro-cli` (AWS Kiro) | 50 free credits/mo (Sonnet / open-weight) | `deep_think`, `spec`, `rfc`, `strategy`, `research` |
| `vibe` | `vibe` (Mistral Vibe) | Mistral free tier / BYOK | `research`, `analysis`, `explore`, `brainstorm` |

### Tier 2 — Fast Open-Source / Local Distributed Workers
Handed basic work by Tier-0/Tier-1 models via `--agent tier2`, `"tier": 2`, or basic kinds (`basic`, `worker`, `implement`, `feature`, `crud`, `tests`, `test`, `docs`, `boilerplate`, `scaffold`, `lint_fix`, `batch_edit`, `migration`, `refactor_simple`, `format`, `chore`). **Parallel Tier-2 tasks are pre-assigned round-robin across all healthy Tier-2 CLIs in isolated git worktrees:**

| Agent ID | CLI | Free / Local Backend | Best Kinds |
| :--- | :--- | :--- | :--- |
| `opencode` | `opencode` | Nemotron 3.5 Super VL / Free / Ollama | `implement`, `feature`, `crud`, `tests`, `migration`, `lint_fix`, `batch_edit`, `vision_spec`, `scaffold` |
| `kilo` | `kilo` (`@kilocode/cli`) | Kilo Free Router / OpenRouter `:free` / Ollama | `basic`, `worker`, `implement`, `crud`, `docs`, `boilerplate`, `batch_edit` |
| `cline` | `cline` | **Muse Ember** / OpenRouter `:free` / Ollama | `basic`, `worker`, `tests`, `lint_fix`, `scaffold`, `implement` |
| `goose` | `goose` | Ollama / OpenRouter `:free` / Gemini / Groq | `basic`, `worker`, `chore`, `migration`, `lint_fix`, `tests` |
| `aider` | `aider` | Ollama / OpenRouter `:free` / Groq | `basic`, `worker`, `refactor_simple`, `boilerplate`, `format`, `tests`, `docs` |

---

## 2. Upfront Pre-Assignment & Token-Conserving Multi-Wave Pattern

Run `dispatch.py plan --plan .one-brain/plan.json` (or let Phase 0 of `orchestrate` run it automatically) to inspect the team roster and **Token Conservation Score (`% offloaded from Tier 0`)** before spending a single token:

1. **Wave 1 — Research & Architecture (Tier 1 / Tier 0, Read or Contract-Only):**
   - `gemini` / `qwen` (Nemotron 3 Ultra 550B) / `kiro` / `copilot` explores the repo and writes the research brief into Collective Memory.
   - `codex` (or Tier-1 overflow) locks shared contracts (`types.ts`, `schema.sql`, `openapi.yaml`) and disjoint `file_scope` boundaries.
   - Because Tier 0/1 writes crisp contracts once into Collective Memory, Tier 2 workers never burn tokens guessing architecture.
2. **Wave 2 — Parallel Distributed Build (Isolated Git Worktrees):**
   - `agy` (`ui_forge: true`) builds 2D frontend UI in `src/frontend/` using `ui-forge` v3 catalogs (`SW-001..348`, `CR-01..24`, `AI-01..20`, `DS-01..04`).
   - `kimi` (Kimi 3.1 Pro, `kind: "3d_web"`) builds 3D/WebGL/GLSL scenes using `ui-forge` (`FX-01..36`, `T-01`, `T-05`) + installed `threejs-*` skills.
   - 3–5 parallel `"agent": "tier2"` tasks fan out round-robin across `opencode`, `kilo`, `cline` (Muse Ember), `goose`, and `aider` to implement CRUD routes, tests, migrations, and docs simultaneously.
3. **Wave 3 — Cross-Model Verification Gate (Tier 0 / Tier 1, Read-Only):**
   - `cursor` (`grok`) — or a Tier-1 reviewer from a different model family if `cursor` is on cooldown — audits the merged diff against `SE-SEC` / `SE-TEST` rules.
4. **Wave 4 — Targeted Polish (Optional):**
   - Route small lint/test/doc fixes to `tier2`; route architectural bugs to `codex`/`tier1`; route UI fixes to `agy`/`kimi` (`ui-forge`).

---

## 3. Quota-Cooldown Failover & UI-Forge Invariants

- **Persistent Quota Cooldown (`quota-cooldown.json`):** When any worker fails with a quota, rate-limit (429), credit exhaustion, or missing-auth error, `dispatch.py` records it in `.one-brain/quota-cooldown.json` (default TTL `900s`), resets its git worktree cleanly (`git reset --hard HEAD && git clean -fd`), and retries on the next healthy agent in `fallback_agents` (up to `max_runtime_failovers: 5`). Back-to-back `doctor`, `route`, `plan`, `run`, and `orchestrate` calls automatically skip cooled-down CLIs (`[COOL]`) until TTL expires unless `--ignore-cooldown` is passed.
- **Failover-Proof UI-Forge & Three.js Enforcement:** Even if `agy` or `kimi` hits a quota limit and fails over to `gemini`, `qwen`, or another fallback, `dispatch.py` **always** keeps `[MANDATORY UI-FORGE DIRECTIVE]` (and `[MANDATORY THREE.JS / 3D SKILL DIRECTIVE]` on 3D tasks) injected into the fallback worker's prompt so UI quality never degrades.
- **Conflict-Free Parallelism:** Always give parallel `write` tasks disjoint `file_scope` paths and lock shared contracts in Wave 1.

# CLI Adapters, Overrides & Troubleshooting (v2.0)

## 1. Exact Non-Interactive Commands Used by `dispatch.py`

### Tier 0 — Flagship Frontier Brains
| Agent | Binary | Read-Only Mode | Write Mode | Auth Setup |
| :--- | :--- | :--- | :--- | :--- |
| `codex` | `codex` | `codex exec -s read-only --skip-git-repo-check --ephemeral --json -o <last.txt> <prompt>` | `codex exec --approve-for-me --skip-git-repo-check --ephemeral --json -o <last.txt> <prompt>` | `codex login` |
| `cursor` | `grok` *(fallbacks: `cursor-agent`, `agent`)* | `grok -p --mode=plan --trust --approve-mcps --output-format json <prompt>` | `grok -p --trust --force --approve-mcps --output-format json <prompt>` | `grok login` |
| `agy` | `agy` | `agy --mode plan --effort high --output-format json -p <prompt>` | `agy --mode auto --effort high --output-format json -p <prompt>` | `agy auth login` |

### Tier 1 — Free Cloud Quotas (Deep Thinking, Research & 3D/WebGL)
| Agent | Binary | Read-Only Mode | Write Mode | Auth Setup |
| :--- | :--- | :--- | :--- | :--- |
| `gemini` | `gemini` | `gemini --approval-mode plan --skip-trust --output-format json -p <prompt>` | `gemini --approval-mode yolo --skip-trust --output-format json -p <prompt>` | `export GEMINI_API_KEY=...` or `gemini` |
| `qwen` | `qwen` | `qwen --approval-mode plan --output-format json <prompt>` | `qwen --approval-mode yolo --output-format json <prompt>` | Configured on **Nemotron 3 Ultra 550B** |
| `kimi` | `kimi` | `kimi --output-format stream-json -p <prompt>` | `kimi --output-format stream-json -p <prompt>` | `kimi login` or NVIDIA NIM in `~/.kimi-code/config.toml` |
| `hermes` | `hermes` | `hermes chat -Q --no-restore-cwd --format text -q <prompt>` | `hermes chat -Q --no-restore-cwd --yolo --format text -q <prompt>` | `NVIDIA_API_KEY` in `~/.config/nvidia/agent.env` (`chmod 600`) + `~/.hermes/config.yaml` |
| `copilot` | `copilot` | `copilot --plan --silent --output-format json -p <prompt>` | `copilot --allow-all-tools --silent --output-format json -p <prompt>` | `copilot login` |
| `kiro` | `kiro-cli` | `kiro-cli chat --no-interactive --trust-tools=fs_read --effort high <prompt>` | `kiro-cli chat --no-interactive --trust-all-tools --effort high <prompt>` | `kiro-cli login` |
| `vibe` | `vibe` | `vibe --trust --thinking high --output json --prompt-file <prompt_file>` | `vibe --trust --auto-approve --output json --prompt-file <prompt_file>` | `vibe --setup` / `MISTRAL_API_KEY` |

### Tier 2 — Fast Open-Source / Local Distributed Workers
| Agent | Binary | Read-Only Mode | Write Mode | Auth / Local Backend Setup |
| :--- | :--- | :--- | :--- | :--- |
| `opencode` | `opencode` | `opencode run --standalone --archived --format json <prompt>` | `opencode run --standalone --auto --archived --format json <prompt>` | `opencode auth login` / Free / Ollama |
| `kilo` | `kilo` | `kilo run --format json <prompt>` | `kilo run --auto --format json <prompt>` | `kilo auth` / OpenRouter `:free` / Ollama |
| `cline` | `cline` | `cline --plan --json <prompt>` | `cline --yolo --json <prompt>` | Configured on **Muse Ember** (`cline auth`) |
| `goose` | `goose` | `goose run --no-session --output-format json -i <prompt_file>` | `goose run --no-session --output-format json -i <prompt_file>` | `goose configure` (Ollama / OpenRouter / Gemini / Groq) |
| `aider` | `aider` | `aider --no-auto-commits --yes-always --chat-mode ask --message-file <prompt_file>` | `aider --no-auto-commits --yes-always --message-file <prompt_file>` | `OPENROUTER_API_KEY` or `OLLAMA_API_BASE` |

---

## 2. Wiring Tier-2 Workers to Local Ollama (100% Free, Zero Rate Limits)

If `ollama` is installed locally, start it (`ollama serve`), pull a fast coding model (`ollama pull qwen2.5-coder:7b` or `qwen3-coder`), and point Tier-2 workers to it:

```bash
# Goose
GOOSE_PROVIDER=ollama GOOSE_MODEL=qwen2.5-coder:7b

# Aider
export OLLAMA_API_BASE=http://127.0.0.1:11434
export ONE_BRAIN_AIDER_MODEL="ollama_chat/qwen2.5-coder:7b"

# OpenCode / Kilo / Cline
# Configure Ollama provider in each CLI's auth/config command.
```

---

## 3. Shell Alias & Wrapper Resolution (e.g. `grok`)

If any configured CLI is defined as a **shell alias or function** in `~/.bashrc` or `~/.zshrc` rather than a standalone executable on `$PATH`:
1. `dispatch.py` first checks `shutil.which(bin)`.
2. If not found, it probes your interactive login shell (`$SHELL -ic`) for an alias/function.
3. When resolved via shell alias/function, `dispatch.py` safely delivers the prompt via `ONE_BRAIN_PROMPT_FILE` (`"$(cat "$ONE_BRAIN_PROMPT_FILE")"`) so quotes, backticks, and newlines never break shell parsing.

---

## 4. Customizing Binaries, Models, Tiers, or Flags

You never need to edit `dispatch.py`. Override anything via:

### Option A — Environment Variables
Every agent supports `ONE_BRAIN_<AGENT_UPPER>_BIN` and `ONE_BRAIN_<AGENT_UPPER>_MODEL`:
```bash
export ONE_BRAIN_GEMINI_MODEL="gemini-2.5-pro"
export ONE_BRAIN_COPILOT_MODEL="auto"
export ONE_BRAIN_KIRO_MODEL="claude-sonnet-4.5"
export ONE_BRAIN_QWEN_MODEL="qwen3-coder-plus"
export ONE_BRAIN_KILO_MODEL="openrouter/qwen/qwen3-coder:free"
export ONE_BRAIN_AIDER_MODEL="ollama_chat/qwen2.5-coder:7b"
```

### Option B — Override JSON File
Create either:
- Global: `~/.config/one-brain/agents.json`
- Project-local: `<workspace>/.one-brain/agents.json`

Only include the keys you want to override (deep-merged onto `config/agents.default.json`):
```json
{
  "max_runtime_failovers": 4,
  "agents": {
    "gemini": {
      "model": "gemini-2.5-pro"
    },
    "aider": {
      "model": "ollama_chat/qwen2.5-coder:7b"
    }
  }
}
```

---

## 5. Common Troubleshooting

- **A CLI fails with quota/rate-limit/auth errors during `orchestrate`:** `dispatch.py` automatically detects quota, 429, credit-limit, and unauthenticated errors, marks the agent exhausted for the rest of the run, resets its worktree cleanly (for write tasks), and retries on the next healthy fallback agent. Run the `Auth` command shown in `dispatch.py doctor` to unlock additional free cloud quotas.
- **`kilo` / `opencode` fails with read-only config dir inside sandboxes:** Set `XDG_CONFIG_HOME=/tmp XDG_DATA_HOME=/tmp XDG_STATE_HOME=/tmp` if running inside a read-only sandbox, or run `dispatch.py` with host filesystem access.
- **Recursion guard triggered (`ONE_BRAIN_DEPTH=1`):** Expected safety feature when a worker tries to re-invoke `one-brain`. Never bypass unless intentionally testing nested orchestration (`--allow-nested`).

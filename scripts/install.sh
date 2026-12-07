#!/usr/bin/env bash
set -euo pipefail

# One-Brain Cross-CLI Skill Installer / Symlink Helper
# Registers the `one-brain` skill across installed CLIs:
#   - Tier 0: Antigravity CLI (agy), Codex CLI (codex), Cursor CLI (grok / cursor)
#   - Tier 1: Gemini CLI (gemini), Qwen Code (qwen), GitHub Copilot (copilot)
#   - Tier 2: OpenCode CLI (opencode), Kilo Code (kilo)

SKILL_NAME="one-brain"
SCRIPT_PATH="${BASH_SOURCE[0]}"
while [ -L "$SCRIPT_PATH" ]; do
  SCRIPT_DIR="$(cd -P "$(dirname "$SCRIPT_PATH")" && pwd)"
  SCRIPT_PATH="$(readlink "$SCRIPT_PATH")"
  [[ "$SCRIPT_PATH" != /* ]] && SCRIPT_PATH="$SCRIPT_DIR/$SCRIPT_PATH"
done
SCRIPT_DIR="$(cd -P "$(dirname "$SCRIPT_PATH")" && pwd)"
SKILL_DIR="$(cd -P "$SCRIPT_DIR/.." && pwd)"

MODE="global"
PROJECT_DIR=""
ACTION="install"
DRY_RUN=0
FORCE=0
QUIET=0
SELECTED_CLIS="agy,opencode,codex,cursor,gemini,qwen,kimi,hermes"

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Register or unregister the '$SKILL_NAME' skill via symlinks across all 4 CLIs
(Antigravity CLI, OpenCode CLI, Codex CLI, and Cursor/grok CLI).

Options:
  --global               Install into user-global skill directories (default)
  --project <dir>        Install into project-local skill dirs inside <dir>
  --cli <list>           Comma-separated subset: agy,opencode,codex,cursor,gemini,qwen,kimi,hermes
                         (default: agy,opencode,codex,cursor,gemini,qwen,kimi,hermes)
  --status               Show current symlink registration status
  --uninstall            Remove symlinks pointing to this skill
  --force                Replace existing symlinks pointing elsewhere
  --dry-run              Preview actions without making changes
  --quiet                Skip running dispatch.py doctor after install
  -h, --help             Show this help message

Source skill directory:
  $SKILL_DIR
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      MODE="global"
      shift
      ;;
    --project)
      MODE="project"
      if [[ $# -lt 2 ]]; then
        echo "Error: --project requires a directory argument" >&2
        exit 1
      fi
      PROJECT_DIR="$(cd "$2" 2>/dev/null && pwd || echo "$2")"
      shift 2
      ;;
    --cli)
      if [[ $# -lt 2 ]]; then
        echo "Error: --cli requires a comma-separated list" >&2
        exit 1
      fi
      SELECTED_CLIS="$2"
      shift 2
      ;;
    --status)
      ACTION="status"
      shift
      ;;
    --uninstall)
      ACTION="uninstall"
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --quiet)
      QUIET=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: unknown argument '$1'" >&2
      usage >&2
      exit 1
      ;;
  esac
done

has_cli() {
  local needle="$1"
  [[ ",${SELECTED_CLIS}," == *",${needle},"* ]]
}

# Build list of "label|target_path" entries
TARGETS=()
if [[ "$MODE" == "global" ]]; then
  XDG_CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
  if has_cli "agy"; then
    TARGETS+=("agy (Antigravity global)|$HOME/.gemini/config/skills/$SKILL_NAME")
    TARGETS+=("shared (Agent Skills std)|$HOME/.agents/skills/$SKILL_NAME")
  fi
  if has_cli "opencode"; then
    TARGETS+=("opencode (Global)|$XDG_CFG/opencode/skills/$SKILL_NAME")
  fi
  if has_cli "codex"; then
    TARGETS+=("codex (Global)|$HOME/.codex/skills/$SKILL_NAME")
  fi
  if has_cli "cursor"; then
    TARGETS+=("cursor/grok (~/.cursor)|$HOME/.cursor/skills/$SKILL_NAME")
    if [[ "$(uname -s)" == "Darwin" ]]; then
      TARGETS+=("cursor/grok (AppSupport)|$HOME/Library/Application Support/Cursor/User/skills/$SKILL_NAME")
    else
      TARGETS+=("cursor/grok (XDG User)|$XDG_CFG/cursor/User/skills/$SKILL_NAME")
    fi
  fi
  if has_cli "gemini"; then
    TARGETS+=("gemini (~/.gemini/skills)|$HOME/.gemini/skills/$SKILL_NAME")
  fi
  if has_cli "qwen"; then
    TARGETS+=("qwen (~/.qwen/skills)|$HOME/.qwen/skills/$SKILL_NAME")
  fi
  if has_cli "kimi"; then
    TARGETS+=("kimi (~/.kimi-code/skills)|$HOME/.kimi-code/skills/$SKILL_NAME")
  fi
  if has_cli "hermes"; then
    TARGETS+=("hermes (~/.hermes/skills)|$HOME/.hermes/skills/$SKILL_NAME")
  fi
else
  if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "Error: project directory does not exist: $PROJECT_DIR" >&2
    exit 1
  fi
  if has_cli "agy" || has_cli "codex"; then
    TARGETS+=("project (.agents/skills)|$PROJECT_DIR/.agents/skills/$SKILL_NAME")
  fi
  if has_cli "codex"; then
    TARGETS+=("codex (.codex)|$PROJECT_DIR/.codex/skills/$SKILL_NAME")
  fi
  if has_cli "opencode"; then
    TARGETS+=("opencode (.opencode)|$PROJECT_DIR/.opencode/skills/$SKILL_NAME")
  fi
  if has_cli "cursor"; then
    TARGETS+=("cursor/grok (.cursor)|$PROJECT_DIR/.cursor/skills/$SKILL_NAME")
  fi
fi

if [[ ${#TARGETS[@]} -eq 0 ]]; then
  echo "No matching CLIs selected in --cli '$SELECTED_CLIS'." >&2
  exit 1
fi

install_one() {
  local label="$1"
  local target="$2"
  local parent
  parent="$(dirname "$target")"

  if [[ "$target" == "$SKILL_DIR" ]]; then
    printf "[SKIP] %-26s %s (is source directory)\n" "$label" "$target"
    return 0
  fi

  if [[ -L "$target" ]]; then
    local existing
    existing="$(readlink "$target")"
    if [[ "$existing" == "$SKILL_DIR" ]]; then
      printf "[OK]   %-26s %s -> %s (already linked)\n" "$label" "$target" "$SKILL_DIR"
      return 0
    fi
    if [[ "$FORCE" -ne 1 ]]; then
      printf "[WARN] %-26s %s -> %s (points elsewhere; pass --force to replace)\n" "$label" "$target" "$existing"
      return 0
    fi
    if [[ "$DRY_RUN" -eq 1 ]]; then
      printf "[DRY]  %-26s replace symlink %s -> %s\n" "$label" "$target" "$SKILL_DIR"
      return 0
    fi
    rm -f "$target"
  elif [[ -e "$target" ]]; then
    printf "[WARN] %-26s %s exists and is NOT a symlink (refusing to overwrite)\n" "$label" "$target"
    return 0
  fi

  if [[ "$DRY_RUN" -eq 1 ]]; then
    printf "[DRY]  %-26s ln -s %s %s\n" "$label" "$SKILL_DIR" "$target"
    return 0
  fi

  mkdir -p "$parent"
  ln -s "$SKILL_DIR" "$target"
  printf "[LINK] %-26s %s -> %s\n" "$label" "$target" "$SKILL_DIR"
}

uninstall_one() {
  local label="$1"
  local target="$2"
  if [[ -L "$target" ]]; then
    local existing
    existing="$(readlink "$target")"
    if [[ "$existing" == "$SKILL_DIR" || "$FORCE" -eq 1 ]]; then
      if [[ "$DRY_RUN" -eq 1 ]]; then
        printf "[DRY]  %-26s remove symlink %s\n" "$label" "$target"
      else
        rm -f "$target"
        printf "[DEL]  %-26s removed %s\n" "$label" "$target"
      fi
    else
      printf "[SKIP] %-26s %s points to %s (not this skill)\n" "$label" "$target" "$existing"
    fi
  elif [[ -e "$target" ]]; then
    printf "[SKIP] %-26s %s is not a symlink\n" "$label" "$target"
  else
    printf "[NONE] %-26s %s (not installed)\n" "$label" "$target"
  fi
}

status_one() {
  local label="$1"
  local target="$2"
  if [[ "$target" == "$SKILL_DIR" ]]; then
    printf "[SRC]  %-26s %s\n" "$label" "$target"
  elif [[ -L "$target" ]]; then
    local existing
    existing="$(readlink "$target")"
    if [[ "$existing" == "$SKILL_DIR" ]]; then
      printf "[OK]   %-26s %s -> %s\n" "$label" "$target" "$existing"
    else
      printf "[DIFF] %-26s %s -> %s\n" "$label" "$target" "$existing"
    fi
  elif [[ -e "$target" ]]; then
    printf "[DIR]  %-26s %s (non-symlink directory/file)\n" "$label" "$target"
  else
    printf "[MISS] %-26s %s\n" "$label" "$target"
  fi
}

echo "One-Brain Skill Installer ($ACTION | mode=$MODE)"
echo "Source: $SKILL_DIR"
echo "------------------------------------------------------------------------"

for entry in "${TARGETS[@]}"; do
  label="${entry%%|*}"
  target="${entry#*|}"
  case "$ACTION" in
    install)   install_one "$label" "$target" ;;
    uninstall) uninstall_one "$label" "$target" ;;
    status)    status_one "$label" "$target" ;;
  esac
done

echo "------------------------------------------------------------------------"

if [[ "$ACTION" == "install" && "$DRY_RUN" -eq 0 && "$QUIET" -eq 0 ]]; then
  if command -v python3 >/dev/null 2>&1; then
    echo ""
    python3 "$SKILL_DIR/scripts/dispatch.py" doctor || true
  fi
fi

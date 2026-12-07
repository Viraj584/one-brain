#!/usr/bin/env python3
"""
One-Brain Multi-Agent Orchestrator & Dispatcher (v3.0 — Collective Memory + 3-Tier Hierarchical).

Coordinates 14 tiered coding CLIs from one brain with:
  - Shared Collective Memory (`memory.json` / `memory.md`) so every worker knows
    the full mission, team roster, its own role, active UI-Forge contracts, and upstream results
  - Upfront Task-to-Agent Pre-Assignment (`dispatch.py plan` & Phase 0 in `orchestrate`)
  - Persistent Quota Cooldown (`quota-cooldown.json`) + Runtime Auto-Failover
  - Token-Conservation Metrics (% of tasks offloaded from Tier 0 to Tier 1/2)
  - Automatic UI-Forge v3 + Three.js 3D + Software Engineering Playbook directives

  - Tier 0 (Flagship Brains)     : codex, agy (+ ui-forge), cursor (grok)
  - Tier 1 (Free Cloud Thinkers) : gemini, qwen (Nemotron 3 Ultra 550B), kimi (Kimi 3.1 Pro 3D/UI), copilot, kiro, vibe
  - Tier 2 (Distributed Workers) : opencode, kilo, cline (Muse Ember), goose, aider

Zero external Python dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import fnmatch
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = SKILL_DIR / "config" / "agents.default.json"
UI_KEYWORDS = {
    "ui",
    "ux",
    "frontend",
    "front-end",
    "landing page",
    "dashboard",
    "design system",
    "tailwind",
    "css",
    "animation",
    "three.js",
    "webgl",
    "3d",
    "figma",
    "stitch",
    "component library",
    "layout",
    "responsive",
    "navbar",
    "modal",
    "sidebar",
    "hero",
    "page design",
    "redesign",
    "ui-forge",
    "visual design",
}
UI_KINDS = {"frontend", "ui", "ux", "design", "3d_web", "webgl", "shaders", "threejs", "procedural_3d", "creative_ui"}
THREEJS_KINDS = {"3d_web", "webgl", "shaders", "threejs", "procedural_3d"}
THREEJS_KEYWORDS = {
    "three.js",
    "threejs",
    "webgl",
    "webgpu",
    "glsl",
    "shader",
    "shaders",
    "3d",
    "3d model",
    "3d modeling",
    "3d scene",
    "3d website",
    "r3f",
    "react three fiber",
    "gltf",
    "glb",
    "volumetric",
    "particle system",
    "raycasting",
    "igloo",
    "lusion",
}
TIER_SELECTORS = {"tier0": 0, "tier1": 1, "tier2": 2}
QUOTA_OR_AUTH_PATTERNS = [
    re.compile(r"usage\s+limit", re.I),
    re.compile(r"freeusagelimiterror", re.I),
    re.compile(r"rate[\s_-]+limit", re.I),
    re.compile(r"quota\s+(?:exceeded|limit|exhausted)", re.I),
    re.compile(r"exceeded\s+your\s+current\s+quota", re.I),
    re.compile(r"insufficient_quota", re.I),
    re.compile(r"\btoo\s+many\s+requests\b", re.I),
    re.compile(r"(?:status|http|error|code)\D{0,8}429\b", re.I),
    re.compile(r"credits?\s*(?:exhausted|depleted|limit)", re.I),
    re.compile(r"not\s+(?:logged\s+in|authenticated)", re.I),
    re.compile(r"authentication\s+(?:required|failed)", re.I),
    re.compile(r"(?:missing|invalid|no)\s+(?:api[\s_-]?key|token|credentials?)", re.I),
    re.compile(r"need\s+to\s+sign\s+in", re.I),
    re.compile(r"has\s+no\s+credential\s+configured", re.I),
    re.compile(r"no\s+usable\s+credentials", re.I),
    re.compile(r"api\s+error:\s*404\b", re.I),
    re.compile(r"\bunauthorized\b", re.I),
]


def is_quota_or_auth_error(stdout_text: str, stderr_text: str) -> Optional[str]:
    """Detect quota, rate-limit, or unauthenticated CLI failures eligible for auto-failover."""
    combined = f"{stderr_text}\n{stdout_text}"
    for pat in QUOTA_OR_AUTH_PATTERNS:
        m = pat.search(combined)
        if m:
            return m.group(0)
    return None


SE_PLAYBOOK_MAP: Dict[str, List[str]] = {
    "architecture": ["SE-ARCH", "SE-API", "SE-DB"],
    "system_design": ["SE-ARCH", "SE-API", "SE-DB"],
    "schema_design": ["SE-DB", "SE-ARCH"],
    "backend_core": ["SE-ARCH", "SE-API", "SE-DB", "SE-SEC"],
    "complex_refactor": ["SE-ARCH", "SE-TEST", "SE-GIT"],
    "algorithmic_debug": ["SE-DEBUG", "SE-TEST"],
    "review": ["SE-SEC", "SE-GIT", "SE-TEST"],
    "audit": ["SE-SEC", "SE-ARCH", "SE-GIT"],
    "security": ["SE-SEC", "SE-API", "SE-DB"],
    "debug": ["SE-DEBUG", "SE-TEST"],
    "crud": ["SE-API", "SE-DB", "SE-SEC"],
    "implement": ["SE-API", "SE-TEST", "SE-GIT"],
    "feature": ["SE-API", "SE-TEST", "SE-GIT"],
    "tests": ["SE-TEST", "SE-DEBUG"],
    "test": ["SE-TEST", "SE-DEBUG"],
    "migration": ["SE-DB", "SE-OPS"],
    "chore": ["SE-OPS", "SE-GIT"],
    "research": ["SE-ARCH", "SE-API"],
    "planning": ["SE-ARCH", "SE-GIT"],
    "rfc": ["SE-ARCH", "SE-API", "SE-SEC"],
}


def quota_cooldown_path(workspace: Path) -> Path:
    return workspace / ".one-brain" / "quota-cooldown.json"


def load_quota_cooldown(workspace: Path, ignore_cooldown: bool = False) -> Dict[str, Dict[str, Any]]:
    """Return currently active (unexpired) quota-exhausted agents for this workspace."""
    if ignore_cooldown:
        return {}
    path = quota_cooldown_path(workspace)
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    now = time.time()
    active: Dict[str, Dict[str, Any]] = {}
    for aid, info in (data.get("agents") or {}).items():
        if isinstance(info, dict) and float(info.get("expires_at", 0)) > now:
            active[aid] = info
    return active


def record_quota_cooldown(workspace: Path, cfg: Dict[str, Any], agent_id: str, reason: str) -> None:
    """Persist quota/auth exhaustion with TTL so back-to-back runs skip the exhausted CLI."""
    ttl = int(cfg.get("quota_cooldown_seconds", 900))
    if ttl <= 0:
        return
    path = quota_cooldown_path(workspace)
    path.parent.mkdir(parents=True, exist_ok=True)
    now = time.time()
    existing: Dict[str, Any] = {}
    if path.is_file():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            existing = {}
    agents_map = {
        aid: info
        for aid, info in (existing.get("agents") or {}).items()
        if isinstance(info, dict) and float(info.get("expires_at", 0)) > now
    }
    agents_map[agent_id] = {
        "reason": reason,
        "recorded_at": utc_now_iso(),
        "expires_at": now + ttl,
        "ttl_seconds": ttl,
    }
    try:
        path.write_text(json.dumps({"updated_at": utc_now_iso(), "agents": agents_map}, indent=2), encoding="utf-8")
    except OSError:
        pass


def detect_project_design_files(workspace: Path) -> Dict[str, Optional[str]]:
    """Locate project-level design-contract.md and DESIGN.md so all UI/3D workers share one spec."""
    contract = None
    for cand in (
        workspace / "design-contract.md",
        workspace / "docs" / "design-contract.md",
        workspace / ".ui-forge" / "design-contract.md",
    ):
        if cand.is_file():
            contract = str(cand)
            break
    design_md = None
    for cand in (workspace / "DESIGN.md", workspace / ".ui-forge" / "system.md"):
        if cand.is_file():
            design_md = str(cand)
            break
    return {"design_contract": contract, "design_md": design_md}


def compute_token_metrics(entries: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    counts = {0: 0, 1: 0, 2: 0}
    failovers = 0
    for e in entries:
        t = e.get("tier")
        if t in counts:
            counts[t] += 1
        if int(e.get("attempts", 1) or 1) > 1 or e.get("fallback_note"):
            failovers += 1
    total = sum(counts.values())
    offloaded = counts[1] + counts[2]
    pct = round((offloaded / total) * 100, 1) if total else 0.0
    return {
        "total_tasks": total,
        "tier0_tasks": counts[0],
        "tier1_tasks": counts[1],
        "tier2_tasks": counts[2],
        "offloaded_from_tier0_count": offloaded,
        "offloaded_from_tier0_pct": pct,
        "failover_events": failovers,
    }


class CollectiveMemory:
    """Thread-safe shared collective memory ledger read and updated across all waves/agents."""

    def __init__(
        self,
        *,
        run_id: str,
        goal: str,
        workspace: Path,
        run_dir: Path,
        roster: List[Dict[str, Any]],
        design_context: Dict[str, Optional[str]],
        mirror_workspace: bool = True,
    ) -> None:
        self._lock = threading.Lock()
        self.run_id = run_id
        self.goal = goal
        self.workspace = workspace
        self.run_dir = run_dir
        self.mirror_workspace = mirror_workspace
        self.json_path = run_dir / "memory.json"
        self.md_path = run_dir / "memory.md"
        self.workspace_md_path = workspace / ".one-brain" / "collective-memory.md"
        self.data: Dict[str, Any] = {
            "run_id": run_id,
            "goal": goal,
            "workspace": str(workspace),
            "created_at": utc_now_iso(),
            "updated_at": utc_now_iso(),
            "design_context": design_context,
            "roster": [dict(r) for r in roster],
            "completed_tasks": [],
            "failovers": [],
            "token_metrics": compute_token_metrics(roster),
        }
        self._save_locked()

    def _render_markdown_locked(self) -> str:
        d = self.data
        tm = d["token_metrics"]
        lines = [
            f"# One-Brain Collective Memory — `{d['run_id']}`",
            "",
            f"- **Mission / Goal**: {d['goal'] or 'N/A'}",
            f"- **Workspace**: `{d['workspace']}`",
            f"- **Updated**: {d['updated_at']}",
            f"- **Token Conservation**: {tm['offloaded_from_tier0_pct']}% offloaded from Tier 0 "
            f"(T0: {tm['tier0_tasks']} · T1 Free Cloud: {tm['tier1_tasks']} · T2 Distributed Workers: {tm['tier2_tasks']})",
        ]
        dc = d.get("design_context") or {}
        if dc.get("design_contract") or dc.get("design_md"):
            lines.append(
                f"- **Shared UI Specs**: design-contract=`{dc.get('design_contract') or 'none'}` · DESIGN.md=`{dc.get('design_md') or 'none'}`"
            )
        lines.extend([
            "",
            "## Upfront Team Roster & Roles",
            "",
            "| Wave | Task ID | Assigned Agent | Tier | Role | Mode | Scope | Directives | Status |",
            "| ---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |",
        ])
        for r in d["roster"]:
            dirs: List[str] = []
            if r.get("use_ui_forge"):
                dirs.append("ui-forge")
            if r.get("use_threejs"):
                dirs.append("threejs-*")
            dir_str = "+".join(dirs) if dirs else "-"
            scope_str = ", ".join(r.get("file_scope") or []) or "*"
            lines.append(
                f"| {r['wave']} | `{r['task_id']}` | `{r['agent']}` | T{r['tier']} | "
                f"{r.get('role', '-')[:48]} | `{r['mode']}` | `{scope_str}` | {dir_str} | `{r['status']}` |"
            )
        if d["completed_tasks"]:
            lines.extend(["", "## Shared Findings & Completed Work", ""])
            for c in d["completed_tasks"]:
                touched = ", ".join(c.get("changed_files") or [])
                touched_part = f" (files: `{touched}`)" if touched else ""
                lines.append(f"### `{c['task_id']}` — `{c['agent']}` [T{c['tier']}] (`{c['status']}`){touched_part}")
                if c.get("summary"):
                    lines.append(c["summary"][:600].strip())
                lines.append("")
        if d["failovers"]:
            lines.extend(["## Quota / Auth Failovers", ""])
            for f in d["failovers"]:
                lines.append(f"- `{f['task_id']}`: {f['note']}")
            lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    def _save_locked(self) -> None:
        self.data["updated_at"] = utc_now_iso()
        self.data["token_metrics"] = compute_token_metrics(self.data["roster"])
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.json_path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        md = self._render_markdown_locked()
        self.md_path.write_text(md, encoding="utf-8")
        if self.mirror_workspace:
            try:
                self.workspace_md_path.parent.mkdir(parents=True, exist_ok=True)
                self.workspace_md_path.write_text(md, encoding="utf-8")
            except OSError:
                pass

    def record_result(self, rec: Dict[str, Any]) -> None:
        with self._lock:
            tid = rec["task_id"]
            for row in self.data["roster"]:
                if row["task_id"] == tid:
                    row["agent"] = rec.get("agent", row["agent"])
                    if rec.get("tier") is not None:
                        row["tier"] = rec["tier"]
                    row["status"] = rec.get("status", row["status"])
                    row["attempts"] = rec.get("attempts", 1)
                    if rec.get("fallback_note"):
                        row["fallback_note"] = rec["fallback_note"]
                    break
            if rec.get("fallback_note"):
                self.data["failovers"].append({"task_id": tid, "note": rec["fallback_note"]})
            changed = (rec.get("merge") or {}).get("changed_files") or []
            self.data["completed_tasks"].append(
                {
                    "task_id": tid,
                    "agent": rec.get("agent"),
                    "tier": rec.get("tier", 0),
                    "status": rec.get("status"),
                    "changed_files": changed,
                    "summary": (rec.get("summary") or rec.get("error") or "")[:800],
                }
            )
            self._save_locked()

    def render_worker_brief(self, current_task_id: str) -> str:
        """Build a token-compact collective memory slice tailored for one worker."""
        with self._lock:
            d = self.data
            lines = [
                "[COLLECTIVE ONE-BRAIN MEMORY]",
                f"- Overall Mission: {d['goal'] or 'Execute coordinated task plan'}",
                f"- Shared Memory Ledger: `{self.md_path}` (read if deeper cross-task context is needed; avoid re-scanning unchanged repo areas)",
            ]
            dc = d.get("design_context") or {}
            if dc.get("design_contract") or dc.get("design_md"):
                lines.append(
                    f"- Active Project UI Specs: design-contract=`{dc.get('design_contract') or 'none'}` · DESIGN.md=`{dc.get('design_md') or 'none'}`"
                )
            lines.append("- Team Roster & Pre-Assigned Roles (do not edit files outside your own scope):")
            for r in d["roster"]:
                marker = "  <<< YOU" if r["task_id"] == current_task_id else ""
                scope_str = ", ".join(r.get("file_scope") or []) or "*"
                lines.append(
                    f"  - W{r['wave']} `{r['task_id']}` -> `{r['agent']}` [T{r['tier']}] ({r['mode']}, scope: {scope_str}, status: {r['status']}){marker}"
                )
            if d["completed_tasks"]:
                lines.append("- Completed Teammate Findings (compact digest to save tokens):")
                for c in d["completed_tasks"][-6:]:
                    one_line = " ".join((c.get("summary") or "").split())[:350]
                    files_part = f" [files: {', '.join(c['changed_files'][:5])}]" if c.get("changed_files") else ""
                    lines.append(f"  - `{c['task_id']}` ({c['agent']}/T{c['tier']}, {c['status']}){files_part}: {one_line}")
            return "\n".join(lines)


def pre_assign_plan(
    *,
    cfg: Dict[str, Any],
    plan: Dict[str, Any],
    waves: List[List[Dict[str, Any]]],
    exclude_agents: Optional[Set[str]] = None,
    allow_fallback: bool = True,
) -> List[Dict[str, Any]]:
    """Decide beforehand which agent & tier owns every task based on the task itself."""
    excluded = set(exclude_agents or set())
    tier_rr: Dict[int, int] = {0: 0, 1: 0, 2: 0}
    roster: List[Dict[str, Any]] = []

    for wave_idx, wave in enumerate(waves, start=1):
        for task in wave:
            tid = task["id"]
            kind = task.get("kind")
            explicit_ag = task.get("agent")
            explicit_tier = task.get("tier")
            explicit_ui = task.get("ui_forge")
            prompt = task["prompt"]

            preview_tier = explicit_tier
            if explicit_ag and explicit_ag.lower().strip() in TIER_SELECTORS:
                preview_tier = TIER_SELECTORS[explicit_ag.lower().strip()]
            elif preview_tier is None:
                preview_tier = infer_tier_for_kind(cfg, kind)

            rr_idx = 0
            if preview_tier in {1, 2} and (not explicit_ag or explicit_ag in {"auto", "tier1", "tier2"}):
                rr_idx = tier_rr[preview_tier]
                tier_rr[preview_tier] += 1
            elif not explicit_ag or explicit_ag == "auto":
                probe = route_task(
                    cfg,
                    prompt,
                    kind=kind,
                    explicit_agent=explicit_ag,
                    explicit_ui_forge=explicit_ui,
                    explicit_tier=explicit_tier,
                    exclude_agents=excluded,
                    round_robin_index=tier_rr[2],
                )
                if probe.get("tier_pool_routed") and probe.get("tier") in {1, 2}:
                    t_num = int(probe["tier"])
                    rr_idx = tier_rr[t_num]
                    tier_rr[t_num] += 1

            dec = route_task(
                cfg,
                prompt,
                kind=kind,
                explicit_agent=explicit_ag,
                explicit_ui_forge=explicit_ui,
                explicit_tier=explicit_tier,
                exclude_agents=excluded,
                round_robin_index=rr_idx,
            )
            eff_agent, res, fb_note = select_executable_agent(
                cfg=cfg,
                preferred_agent=dec["agent"],
                allow_fallback=allow_fallback,
                exclude_agents=excluded,
            )
            acfg = cfg["agents"][eff_agent]
            ui_flag = is_ui_task(kind, prompt, explicit_ui)
            threejs_flag = is_3d_task(kind, prompt)

            roster.append(
                {
                    "wave": wave_idx,
                    "task_id": tid,
                    "preferred_agent": dec["agent"],
                    "agent": eff_agent,
                    "tier": int(acfg.get("tier", 0)),
                    "role": acfg["role"],
                    "model": acfg["model_label"],
                    "mode": task.get("mode", "write"),
                    "kind": kind,
                    "file_scope": list(task.get("file_scope") or []),
                    "depends_on": list(task.get("depends_on") or []),
                    "use_ui_forge": bool(ui_flag),
                    "use_threejs": bool(threejs_flag),
                    "round_robin_index": rr_idx,
                    "reason": dec["reason"],
                    "fallback_note": fb_note,
                    "binary_status": res.status,
                    "status": "planned",
                }
            )
    return roster


def get_tier_pool(cfg: Dict[str, Any], tier: int) -> List[str]:
    tiers_cfg = cfg.get("tiers", {})
    t_entry = tiers_cfg.get(str(tier), {})
    configured = [a for a in t_entry.get("pool", []) if a in cfg.get("agents", {})]
    if configured:
        return configured
    return [aid for aid, acfg in cfg.get("agents", {}).items() if int(acfg.get("tier", 2)) == tier]


def get_healthy_tier_agents(
    cfg: Dict[str, Any],
    tier: int,
    exclude: Optional[Set[str]] = None,
) -> List[Tuple[str, ResolvedBinary]]:
    excluded = exclude or set()
    healthy: List[Tuple[str, ResolvedBinary]] = []
    for aid in get_tier_pool(cfg, tier):
        if aid in excluded:
            continue
        res = resolve_agent_binary(aid, cfg["agents"][aid])
        if res.status in {"ok", "shell_alias"}:
            healthy.append((aid, res))
    return healthy


def infer_tier_for_kind(cfg: Dict[str, Any], kind: Optional[str]) -> Optional[int]:
    if not kind:
        return None
    k_norm = kind.lower().strip()
    for t_str, kinds in cfg.get("tier_kinds", {}).items():
        if k_norm in kinds:
            try:
                return int(t_str)
            except ValueError:
                pass
    return None


@dataclass
class ResolvedBinary:
    agent_id: str
    command: str
    via_shell: bool
    used_fallback_bin: bool
    status: str  # "ok", "shell_alias", "broken_wrapper", "missing"
    detail: str


def utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def make_run_id() -> str:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    short = uuid.uuid4().hex[:6]
    return f"{stamp}-{short}"


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_config(workspace: Path, explicit_config: Optional[str] = None) -> Dict[str, Any]:
    with DEFAULT_CONFIG_PATH.open("r", encoding="utf-8") as fh:
        cfg = json.load(fh)

    candidates = [
        Path.home() / ".config" / "one-brain" / "agents.json",
        workspace / ".one-brain" / "agents.json",
    ]
    if explicit_config:
        candidates.append(Path(explicit_config).expanduser())

    for path in candidates:
        if path.is_file():
            with path.open("r", encoding="utf-8") as fh:
                user_cfg = json.load(fh)
            cfg = deep_merge(cfg, user_cfg)
    return cfg


def check_wrapper_health(binary_path: str) -> Tuple[bool, str]:
    """Detect common broken shell wrapper scripts (e.g. moved venv targets)."""
    p = Path(binary_path)
    if p.is_symlink() and not p.exists():
        return False, f"broken symlink -> {os.readlink(p)}"
    try:
        raw = p.read_bytes()[:512]
    except OSError as exc:
        return False, f"unreadable binary: {exc}"
    if raw.startswith(b"#!"):
        text = raw.decode("utf-8", errors="ignore")
        for line in text.splitlines()[1:6]:
            stripped = line.strip()
            if stripped.startswith("exec "):
                parts = shlex.split(stripped[5:])
                if parts:
                    target = parts[0].strip('"').strip("'")
                    if target.startswith("/") and not Path(target).exists():
                        return False, f"wrapper points to missing target: {target}"
    return True, binary_path


def probe_shell_command(cmd_name: str) -> Optional[str]:
    """Check if cmd_name exists as an interactive shell alias or function."""
    shell = os.environ.get("SHELL") or "/bin/bash"
    if not Path(shell).exists():
        return None
    shell_name = Path(shell).name
    if shell_name not in {"bash", "zsh"}:
        return None
    try:
        proc = subprocess.run(
            [shell, "-ic", f"type -t {shlex.quote(cmd_name)} 2>/dev/null || whence -w {shlex.quote(cmd_name)} 2>/dev/null"],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
            check=False,
        )
        out = proc.stdout.strip()
        if proc.returncode == 0 and out:
            if any(tok in out for tok in ("alias", "function", "file", "command")):
                return out.splitlines()[-1].strip()
    except Exception:
        return None
    return None


def resolve_agent_binary(agent_id: str, agent_cfg: Dict[str, Any]) -> ResolvedBinary:
    bin_env = agent_cfg.get("bin_env")
    env_bin = os.environ.get(bin_env, "").strip() if bin_env else ""
    primary_bin = env_bin or agent_cfg.get("bin", agent_id)
    fallback_bins: List[str] = list(agent_cfg.get("fallback_bins", []))

    candidates: List[Tuple[str, bool]] = [(primary_bin, False)]
    for fb in fallback_bins:
        if fb != primary_bin:
            candidates.append((fb, True))

    first_problem: Optional[ResolvedBinary] = None

    for candidate, is_fb in candidates:
        found = shutil.which(candidate)
        if found:
            healthy, detail = check_wrapper_health(found)
            if healthy:
                return ResolvedBinary(
                    agent_id=agent_id,
                    command=found,
                    via_shell=False,
                    used_fallback_bin=is_fb,
                    status="ok",
                    detail=detail,
                )
            if first_problem is None:
                first_problem = ResolvedBinary(
                    agent_id=agent_id,
                    command=found,
                    via_shell=False,
                    used_fallback_bin=is_fb,
                    status="broken_wrapper",
                    detail=detail,
                )
            continue

        # Not directly on PATH; check interactive shell alias/function (e.g. `grok`).
        shell_hit = probe_shell_command(candidate)
        if shell_hit:
            return ResolvedBinary(
                agent_id=agent_id,
                command=candidate,
                via_shell=True,
                used_fallback_bin=is_fb,
                status="shell_alias",
                detail=f"resolved via shell ({shell_hit})",
            )

    if first_problem is not None:
        return first_problem

    return ResolvedBinary(
        agent_id=agent_id,
        command=primary_bin,
        via_shell=False,
        used_fallback_bin=False,
        status="missing",
        detail=f"'{primary_bin}' not found on PATH or shell aliases",
    )


def resolve_ui_forge_path(cfg: Dict[str, Any], workspace: Path) -> Optional[Path]:
    candidates = [
        workspace / ".agents" / "skills" / "ui-forge" / "SKILL.md",
        Path(cfg.get("ui_forge_skill_path", "~/.agents/skills/ui-forge/SKILL.md")).expanduser(),
        Path.home() / ".gemini" / "config" / "skills" / "ui-forge" / "SKILL.md",
    ]
    for p in candidates:
        if p.is_file():
            return p
    return None


GENERIC_KINDS = {"implement", "feature", "scaffold", "general", "auto"}


def is_ui_task(kind: Optional[str], prompt: str, explicit_ui_forge: Optional[bool] = None) -> bool:
    if explicit_ui_forge is True:
        return True
    if explicit_ui_forge is False:
        return False
    if kind:
        k_norm = kind.lower().strip()
        if k_norm in UI_KINDS:
            return True
        if k_norm not in GENERIC_KINDS:
            return False
    lower = prompt.lower()
    for kw in UI_KEYWORDS | THREEJS_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}\b", lower):
            return True
    return False


def is_3d_task(kind: Optional[str], prompt: str) -> bool:
    if kind:
        k_norm = kind.lower().strip()
        if k_norm in THREEJS_KINDS:
            return True
        if k_norm not in UI_KINDS and k_norm not in GENERIC_KINDS:
            return False
    lower = prompt.lower()
    for kw in THREEJS_KEYWORDS:
        if re.search(rf"\b{re.escape(kw)}\b", lower):
            return True
    return False


def agent_enforces_ui_forge(agent_id: str, cfg: Dict[str, Any]) -> bool:
    acfg = cfg.get("agents", {}).get(agent_id, {})
    return agent_id == "agy" or bool(acfg.get("enforce_ui_forge_for_kinds"))


def agent_enforces_threejs(agent_id: str, cfg: Dict[str, Any]) -> bool:
    acfg = cfg.get("agents", {}).get(agent_id, {})
    return bool(acfg.get("enforce_threejs_for_kinds"))


def resolve_threejs_skills(cfg: Dict[str, Any], workspace: Path) -> List[Path]:
    roots = [
        workspace / ".agents" / "skills",
        Path(cfg.get("threejs_skills_dir", "~/.agents/skills")).expanduser(),
    ]
    found: Dict[str, Path] = {}
    for root in roots:
        if not root.is_dir():
            continue
        for p in sorted(root.glob("threejs-*/SKILL.md")):
            found.setdefault(p.parent.name, p)
    return list(found.values())


def route_task(
    cfg: Dict[str, Any],
    prompt: str,
    kind: Optional[str] = None,
    explicit_agent: Optional[str] = None,
    explicit_ui_forge: Optional[bool] = None,
    explicit_tier: Optional[int] = None,
    exclude_agents: Optional[Set[str]] = None,
    round_robin_index: int = 0,
) -> Dict[str, Any]:
    agents = cfg["agents"]
    excluded = exclude_agents or set()
    ui_flag = is_ui_task(kind, prompt, explicit_ui_forge)
    threejs_flag = is_3d_task(kind, prompt)

    # 0. Explicit tier selector (`--agent tier0|tier1|tier2` or `"tier": 0|1|2`)
    selected_tier: Optional[int] = explicit_tier
    if explicit_agent and explicit_agent.lower().strip() in TIER_SELECTORS:
        selected_tier = TIER_SELECTORS[explicit_agent.lower().strip()]
        explicit_agent = "auto"

    if explicit_agent and explicit_agent != "auto":
        if explicit_agent not in agents:
            valid = list(agents.keys()) + ["auto", "tier0", "tier1", "tier2"]
            raise ValueError(f"Unknown agent '{explicit_agent}'. Valid: {', '.join(valid)}")
        tier_num = int(agents[explicit_agent].get("tier", 0))
        return {
            "agent": explicit_agent,
            "tier": tier_num,
            "tier_pool_routed": False,
            "reason": f"Explicitly assigned to {explicit_agent} (Tier {tier_num})",
            "use_ui_forge": bool(agent_enforces_ui_forge(explicit_agent, cfg) and ui_flag),
            "use_threejs": bool(agent_enforces_threejs(explicit_agent, cfg) and threejs_flag),
            "scores": {},
        }

    if selected_tier is not None:
        # 3D/WebGL tasks on Tier 1 prefer kimi (Kimi 3.1 Pro + ui-forge + threejs-*)
        if selected_tier == 1 and threejs_flag and "kimi" in agents and "kimi" not in excluded:
            return {
                "agent": "kimi",
                "tier": 1,
                "tier_pool_routed": False,
                "reason": "Tier 1 3D/WebGL task -> kimi (Kimi 3.1 Pro + ui-forge + threejs-*)",
                "use_ui_forge": ui_flag,
                "use_threejs": True,
                "scores": {"kimi": 100},
            }
        # UI tasks routed to tier0 still strongly prefer agy + ui-forge
        if selected_tier == 0 and ui_flag and "agy" in agents and "agy" not in excluded:
            return {
                "agent": "agy",
                "tier": 0,
                "tier_pool_routed": False,
                "reason": "Tier 0 UI task -> agy + mandatory ui-forge",
                "use_ui_forge": True,
                "use_threejs": threejs_flag,
                "scores": {"agy": 100},
            }
        healthy = get_healthy_tier_agents(cfg, selected_tier, exclude=excluded)
        if healthy:
            picked, _ = healthy[round_robin_index % len(healthy)]
        else:
            pool = [a for a in get_tier_pool(cfg, selected_tier) if a not in excluded] or get_tier_pool(cfg, selected_tier)
            picked = pool[round_robin_index % len(pool)] if pool else next(iter(agents.keys()))
        return {
            "agent": picked,
            "tier": int(agents[picked].get("tier", selected_tier)),
            "tier_pool_routed": True,
            "reason": f"Tier {selected_tier} pool distribution -> {picked} ({agents[picked]['role']})",
            "use_ui_forge": bool(agent_enforces_ui_forge(picked, cfg) and ui_flag),
            "use_threejs": bool(agent_enforces_threejs(picked, cfg) and threejs_flag),
            "scores": {picked: 100},
        }

    # 1. Exact kind match (3D/WebGL -> kimi; Tier 1 research & Tier 2 basic -> round-robin pool)
    if kind:
        k_norm = kind.lower().strip()
        if k_norm in THREEJS_KINDS and "kimi" in agents and "kimi" not in excluded:
            return {
                "agent": "kimi",
                "tier": int(agents["kimi"].get("tier", 1)),
                "tier_pool_routed": False,
                "reason": f"Matched 3D/WebGL kind '{k_norm}' -> kimi (Kimi 3.1 Pro + ui-forge + threejs-*)",
                "use_ui_forge": ui_flag,
                "use_threejs": True,
                "scores": {"kimi": 100},
            }
        inferred_tier = infer_tier_for_kind(cfg, k_norm)
        if inferred_tier in {1, 2} and not ui_flag:
            healthy = get_healthy_tier_agents(cfg, inferred_tier, exclude=excluded)
            matching_healthy = [a for a, _ in healthy if k_norm in agents[a].get("best_for", [])]
            pool = matching_healthy or [a for a, _ in healthy] or get_tier_pool(cfg, inferred_tier)
            if pool:
                picked = pool[round_robin_index % len(pool)]
                return {
                    "agent": picked,
                    "tier": inferred_tier,
                    "tier_pool_routed": True,
                    "reason": f"Matched Tier {inferred_tier} kind '{k_norm}' -> {picked} ({agents[picked]['role']})",
                    "use_ui_forge": False,
                    "use_threejs": False,
                    "scores": {picked: 100},
                }
        for aid, acfg in agents.items():
            if aid in excluded:
                continue
            if k_norm in acfg.get("best_for", []):
                t_num = int(acfg.get("tier", 0))
                return {
                    "agent": aid,
                    "tier": t_num,
                    "tier_pool_routed": t_num in {1, 2} and not ui_flag,
                    "reason": f"Matched task kind '{k_norm}' -> {acfg['role']}",
                    "use_ui_forge": bool(agent_enforces_ui_forge(aid, cfg) and ui_flag),
                    "use_threejs": bool(agent_enforces_threejs(aid, cfg) and threejs_flag),
                    "scores": {aid: 100},
                }

    # 2. Keyword scoring across routing_keywords
    lower = prompt.lower()
    scores: Dict[str, int] = {aid: 0 for aid in agents if aid not in excluded}
    if not scores:
        scores = {aid: 0 for aid in agents}
    matched_terms: Dict[str, List[str]] = {aid: [] for aid in scores}
    for aid, keywords in cfg.get("routing_keywords", {}).items():
        if aid not in scores:
            continue
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw.lower())}\b", lower):
                weight = 3 if " " in kw else 2
                scores[aid] += weight
                matched_terms[aid].append(kw)

    # Strong tie-breakers: 3D/WebGL -> kimi (+ ui-forge + threejs-*); 2D UI -> agy (+ ui-forge)
    if threejs_flag and "kimi" in scores:
        scores["kimi"] = scores.get("kimi", 0) + 6
    elif ui_flag and "agy" in scores:
        scores["agy"] = scores.get("agy", 0) + 4

    # Deterministic priority order on tie: Tier-2 workers first for general work, then Tier-1, then Tier-0
    tie_order = [
        "opencode", "kilo", "cline", "goose", "aider",
        "gemini", "qwen", "kimi", "copilot", "kiro", "vibe",
        "agy", "cursor", "codex",
    ]
    best_agent = max(
        scores.keys(),
        key=lambda a: (scores[a], -tie_order.index(a) if a in tie_order else -99),
    )

    if scores[best_agent] == 0:
        # Preserve higher-thinking tokens: default generic work distributes across Tier 2 workers
        healthy_t2 = get_healthy_tier_agents(cfg, 2, exclude=excluded)
        if healthy_t2:
            best_agent = healthy_t2[round_robin_index % len(healthy_t2)][0]
        else:
            best_agent = "opencode" if "opencode" in agents else next(iter(agents.keys()))
        tier_num = int(agents[best_agent].get("tier", 2))
        return {
            "agent": best_agent,
            "tier": tier_num,
            "tier_pool_routed": True,
            "reason": f"Default Tier {tier_num} worker pool (preserves Tier 0/1 thinking tokens)",
            "use_ui_forge": False,
            "use_threejs": False,
            "scores": scores,
        }

    tier_num = int(agents[best_agent].get("tier", 0))
    terms = ", ".join(matched_terms[best_agent][:5]) or ("3D/WebGL detection" if threejs_flag else "UI detection")
    return {
        "agent": best_agent,
        "tier": tier_num,
        "tier_pool_routed": tier_num in {1, 2} and not ui_flag,
        "reason": f"Matched Tier {tier_num} {agents[best_agent]['role']} keywords ({terms})",
        "use_ui_forge": bool(agent_enforces_ui_forge(best_agent, cfg) and ui_flag),
        "use_threejs": bool(agent_enforces_threejs(best_agent, cfg) and threejs_flag),
        "scores": scores,
    }


def build_worker_prompt(
    *,
    task_id: str,
    agent_id: str,
    agent_tier: int,
    mode: str,
    raw_prompt: str,
    file_scope: Sequence[str],
    use_ui_forge: bool,
    ui_forge_path: Optional[Path],
    use_threejs: bool = False,
    threejs_skills: Sequence[Path] = (),
    upstream_context: Optional[str] = None,
    collective_memory_brief: Optional[str] = None,
    kind: Optional[str] = None,
) -> str:
    sections: List[str] = []
    scope_line = ", ".join(file_scope) if file_scope else "Any files strictly necessary for this task"
    mode_rule = (
        "READ-ONLY MODE: Do NOT modify, create, or delete repository files. Return analysis/findings only."
        if mode == "read"
        else "WRITE MODE: Implement the requested changes cleanly, run relevant checks/builds, and report modified files."
    )

    sections.append(
        "\n".join(
            [
                "[ONE-BRAIN WORKER CONTRACT]",
                f"- Task ID: {task_id}",
                f"- Assigned Worker: {agent_id} (Tier {agent_tier})",
                f"- Execution Mode: {mode_rule}",
                f"- Allowed File Scope: {scope_line}",
                "- Anti-Recursion Rule: You are a worker inside a One-Brain orchestration run (ONE_BRAIN_DEPTH=1). "
                "DO NOT invoke the `one-brain` skill or shell out to other top-level CLIs.",
                "- Token Discipline: Stay strictly within your assigned scope and reuse Collective Memory / upstream contracts instead of re-exploring unrelated files.",
                "- Output Requirement: End with a concise summary listing files touched, key decisions for downstream teammates, verification commands run, and any blockers.",
            ]
        )
    )

    if collective_memory_brief:
        sections.append(collective_memory_brief.strip())

    if agent_tier in {0, 1} and mode == "read":
        sections.append(
            "[TOKEN CONSERVATION & DELEGATION HINT]\n"
            "You are operating as a higher-thinking Tier 0/1 planner/researcher. Focus on architecture, "
            "interfaces, edge cases, and crisp disjoint file scopes so downstream Tier 2 workers "
            "(opencode, kilo, cline, goose, aider) can execute basic implementation, tests, "
            "and docs rapidly in parallel without re-deriving architectural decisions."
        )

    se_playbook = SKILL_DIR / "references" / "software-engineering-playbook.md"
    if se_playbook.is_file():
        k_norm = (kind or "").lower().strip()
        se_tags = SE_PLAYBOOK_MAP.get(k_norm, ["SE-ARCH", "SE-SEC", "SE-TEST", "SE-GIT"])
        sections.append(
            f"[SOFTWARE ENGINEERING STANDARDS]\n"
            f"Follow applicable engineering rules ({', '.join(se_tags)}) in `{se_playbook}` "
            f"(OWASP Top 10 security, clean boundaries, zero-downtime DB safety, deterministic tests, concise diffs)."
        )

    if use_ui_forge:
        skill_ref = str(ui_forge_path) if ui_forge_path else "~/.agents/skills/ui-forge/SKILL.md"
        ui_root = str(ui_forge_path.parent) if ui_forge_path else "~/.agents/skills/ui-forge"
        sections.append(
            "\n".join(
                [
                    "[MANDATORY UI-FORGE DIRECTIVE]",
                    f"This is a frontend/UI/3D task assigned to `{agent_id}`. You MUST use the data and rules from `ui-forge` (`{skill_ref}`):",
                    f"- Core catalogs in `{ui_root}/references/`: `color-systems.md` + `data/sanzo-wada-348.json` (`SW-001..348`), `design-engineering-craft.md` (`CR-01..24`, Copy Unslop, `PC-01..16`), `ai-ux-patterns.md` (`AI-01..20`), `design-md-and-schools.md` (`DS-01..04` + portable `DESIGN.md`), `visual-effects.md` (`FX-01..36`), `motion-design.md` (`MD-01..34`), `text-animations.md` (`TA-01..32`), `conversion-and-design-review.md`, and `ui-inspiration-dataset.md` (`T-01` Lusion, `T-05` Igloo Inc.).",
                    f"- Lock/honor `design-contract.md` (and `DESIGN.md` if present), run `node {ui_root}/scripts/anti-slop-preflight.mjs` when applicable, enforce `prefers-reduced-motion`, and verify zero typecheck/build errors.",
                ]
            )
        )

    if use_threejs:
        skill_list = ", ".join(p.parent.name for p in threejs_skills) if threejs_skills else "threejs-fundamentals, threejs-geometry, threejs-materials, threejs-lighting, threejs-shaders, threejs-react-three-fiber, threejs-postprocessing, threejs-performance, threejs-webgl"
        sections.append(
            "\n".join(
                [
                    "[MANDATORY THREE.JS / 3D SKILL DIRECTIVE]",
                    "This task involves 3D modeling, Three.js, React Three Fiber, WebGL/WebGPU, or custom GLSL shaders. Consult the installed `threejs-*` skills under `~/.agents/skills/` before writing 3D code:",
                    f"- Available skills: {skill_list}",
                    "- Also inspect `~/.agents/skills/ui-forge/references/visual-effects.md` (`FX-01`..`FX-36`) and `ui-inspiration-dataset.md` (`T-01` Lusion, `T-05` Igloo Inc.) for WebGL architecture, procedural `<Lightformer>` lighting (no fragile external `.hdr` CDNs), Draco/KTX2 local `.glb` assets, proper disposal, and static `prefers-reduced-motion` fallbacks.",
                ]
            )
        )

    if upstream_context:
        sections.append("[UPSTREAM DEPENDENCY CONTEXT]\n" + upstream_context.strip())

    sections.append("[TASK INSTRUCTIONS]\n" + raw_prompt.strip())
    return "\n\n".join(sections) + "\n"


def select_executable_agent(
    cfg: Dict[str, Any],
    preferred_agent: str,
    allow_fallback: bool,
    exclude_agents: Optional[Set[str]] = None,
) -> Tuple[str, ResolvedBinary, Optional[str]]:
    agents = cfg["agents"]
    excluded = exclude_agents or set()
    primary = resolve_agent_binary(preferred_agent, agents[preferred_agent])
    if preferred_agent not in excluded and primary.status in {"ok", "shell_alias"}:
        return preferred_agent, primary, None

    if not allow_fallback:
        return preferred_agent, primary, None

    reason_prefix = (
        f"Primary agent '{preferred_agent}' exhausted/excluded"
        if preferred_agent in excluded
        else f"Primary agent '{preferred_agent}' unavailable ({primary.detail})"
    )

    for fb_agent in agents[preferred_agent].get("fallback_agents", []):
        if fb_agent not in agents or fb_agent in excluded:
            continue
        res = resolve_agent_binary(fb_agent, agents[fb_agent])
        if res.status in {"ok", "shell_alias"}:
            note = f"{reason_prefix}; fell back to '{fb_agent}' (Tier {agents[fb_agent].get('tier', 0)})"
            return fb_agent, res, note

    return preferred_agent, primary, None


def build_cli_invocation(
    *,
    agent_id: str,
    agent_cfg: Dict[str, Any],
    resolved: ResolvedBinary,
    mode: str,
    prompt_text: str,
    prompt_file: Path,
    last_message_file: Path,
    model_override: Optional[str],
    attachments: Sequence[str],
) -> Tuple[List[str], Dict[str, str]]:
    template = list(agent_cfg["read_args"] if mode == "read" else agent_cfg["write_args"])

    model_env = agent_cfg.get("model_env")
    env_model = os.environ.get(model_env, "").strip() if model_env else ""
    cfg_model = agent_cfg.get("model", "").strip()
    if resolved.used_fallback_bin and not (model_override or env_model or cfg_model):
        cfg_model = agent_cfg.get("fallback_model", "").strip()
    effective_model = model_override or env_model or cfg_model

    args: List[str] = []
    model_flag = agent_cfg.get("model_flag")
    attach_flag = agent_cfg.get("attachment_flag")

    # Insert subcommand first (e.g. `opencode run`, `codex exec`), then optional flags
    subcommand_offset = 1 if template and not template[0].startswith("-") else 0
    if subcommand_offset:
        args.append(template[0])

    if effective_model and model_flag:
        args.extend([model_flag, effective_model])

    if attachments and attach_flag and agent_cfg.get("supports_attachments"):
        for att in attachments:
            args.extend([attach_flag, att])

    for tok in template[subcommand_offset:]:
        if tok == "{prompt}":
            args.append(prompt_text)
        elif tok == "{prompt_file}":
            args.append(str(prompt_file))
        elif tok == "{last_message_file}":
            args.append(str(last_message_file))
        else:
            args.append(tok)

    extra_env: Dict[str, str] = {}
    if not resolved.via_shell:
        return [resolved.command] + args, extra_env

    # Shell alias/function invocation: pass prompt via env-backed file read to avoid escaping bugs.
    shell = os.environ.get("SHELL") or "/bin/bash"
    extra_env["ONE_BRAIN_PROMPT_FILE"] = str(prompt_file)
    quoted_parts: List[str] = [resolved.command]
    for a in args:
        if a == prompt_text:
            quoted_parts.append('"$(cat "$ONE_BRAIN_PROMPT_FILE")"')
        else:
            quoted_parts.append(shlex.quote(a))
    shell_cmd = " ".join(quoted_parts)
    return [shell, "-ic", shell_cmd], extra_env


def parse_agent_output(raw_stdout: str, output_format: str) -> str:
    text = raw_stdout.strip()
    if not text:
        return ""
    if output_format == "json":
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                for key in ("result", "response", "text", "message", "output", "content"):
                    val = data.get(key)
                    if isinstance(val, str) and val.strip():
                        return val.strip()
            return json.dumps(data, indent=2)
        except json.JSONDecodeError:
            # Some CLIs emit NDJSON lines even with --format json
            pass

    if output_format in {"stream-json", "json"}:
        collected: List[str] = []
        last_result: Optional[str] = None
        for line in text.splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            for key in ("result", "final_response", "response"):
                if isinstance(obj.get(key), str) and obj[key].strip():
                    last_result = obj[key].strip()
            if isinstance(obj.get("delta"), str):
                collected.append(obj["delta"])
            elif isinstance(obj.get("text"), str):
                collected.append(obj["text"])
            elif isinstance(obj.get("part"), dict) and isinstance(obj["part"].get("text"), str):
                collected.append(obj["part"]["text"])
            elif isinstance(obj.get("item"), dict) and obj["item"].get("type") == "agent_message" and isinstance(obj["item"].get("text"), str):
                last_result = obj["item"]["text"].strip()
        if last_result:
            return last_result
        if collected:
            return "".join(collected).strip()

    return text


def is_git_repo(path: Path) -> bool:
    try:
        proc = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=str(path),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=False,
        )
        return proc.returncode == 0 and proc.stdout.strip() == "true"
    except FileNotFoundError:
        return False


def git_run(args: List[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=check,
    )


def git_current_branch(cwd: Path) -> str:
    proc = git_run(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd, check=False)
    return proc.stdout.strip() or "HEAD"


def git_changed_files(cwd: Path) -> List[str]:
    proc = git_run(["status", "--porcelain"], cwd=cwd, check=False)
    files: List[str] = []
    for line in proc.stdout.splitlines():
        if len(line) >= 4:
            entry = line[3:].strip()
            if " -> " in entry:
                entry = entry.split(" -> ", 1)[1].strip()
            files.append(entry)
    return files


def check_file_scope(changed: Sequence[str], file_scope: Sequence[str]) -> List[str]:
    if not file_scope:
        return []
    violations: List[str] = []
    for f in changed:
        norm = f.lstrip("./")
        ok = False
        for pattern in file_scope:
            pat = pattern.lstrip("./")
            if pat.endswith("/") and norm.startswith(pat):
                ok = True
                break
            if norm == pat or norm.startswith(pat.rstrip("/") + "/") or fnmatch.fnmatch(norm, pat):
                ok = True
                break
        if not ok:
            violations.append(norm)
    return violations


def create_worktree(repo_root: Path, run_dir: Path, run_id: str, task_id: str) -> Tuple[Path, str]:
    safe_task = re.sub(r"[^a-zA-Z0-9._-]", "-", task_id)
    branch = f"one-brain/{run_id}/{safe_task}"
    wt_path = run_dir / "worktrees" / safe_task
    wt_path.parent.mkdir(parents=True, exist_ok=True)
    git_run(["worktree", "add", "-b", branch, str(wt_path), "HEAD"], cwd=repo_root)
    return wt_path, branch


def commit_and_merge_worktree(
    repo_root: Path,
    wt_path: Path,
    branch: str,
    task_id: str,
    file_scope: Sequence[str],
    keep_worktree: bool,
) -> Dict[str, Any]:
    changed = git_changed_files(wt_path)
    violations = check_file_scope(changed, file_scope)

    # Also inspect any commits the worker may have created on its branch
    diff_proc = git_run(["diff", "--name-only", f"HEAD...{branch}"], cwd=repo_root, check=False)
    committed_files = [ln.strip() for ln in diff_proc.stdout.splitlines() if ln.strip()]

    if changed:
        git_run(["add", "-A"], cwd=wt_path)
        git_run(
            ["commit", "-m", f"one-brain({task_id}): automated task output"],
            cwd=wt_path,
            check=False,
        )
        diff_proc = git_run(["diff", "--name-only", f"HEAD...{branch}"], cwd=repo_root, check=False)
        committed_files = [ln.strip() for ln in diff_proc.stdout.splitlines() if ln.strip()]

    all_touched = sorted(set(changed) | set(committed_files))
    violations = check_file_scope(all_touched, file_scope)

    if not all_touched:
        if not keep_worktree:
            git_run(["worktree", "remove", "--force", str(wt_path)], cwd=repo_root, check=False)
            git_run(["branch", "-D", branch], cwd=repo_root, check=False)
        return {
            "merged": True,
            "changed_files": [],
            "scope_violations": [],
            "conflict": False,
        }

    merge_proc = git_run(
        ["merge", "--no-ff", "-m", f"Merge one-brain task {task_id}", branch],
        cwd=repo_root,
        check=False,
    )
    if merge_proc.returncode != 0:
        conflict_files = git_changed_files(repo_root)
        git_run(["merge", "--abort"], cwd=repo_root, check=False)
        return {
            "merged": False,
            "changed_files": all_touched,
            "scope_violations": violations,
            "conflict": True,
            "conflict_detail": (merge_proc.stderr or merge_proc.stdout).strip(),
            "conflict_files": conflict_files,
            "preserved_branch": branch,
            "preserved_worktree": str(wt_path),
        }

    if not keep_worktree:
        git_run(["worktree", "remove", "--force", str(wt_path)], cwd=repo_root, check=False)
        git_run(["branch", "-d", branch], cwd=repo_root, check=False)

    return {
        "merged": True,
        "changed_files": all_touched,
        "scope_violations": violations,
        "conflict": False,
    }


def execute_single_task(
    *,
    cfg: Dict[str, Any],
    workspace: Path,
    run_dir: Path,
    run_id: str,
    task_id: str,
    prompt: str,
    kind: Optional[str],
    explicit_agent: Optional[str],
    mode: str,
    file_scope: Sequence[str],
    explicit_ui_forge: Optional[bool],
    attachments: Sequence[str],
    model_override: Optional[str],
    timeout_seconds: int,
    allow_fallback: bool,
    dry_run: bool,
    allow_nested: bool,
    upstream_context: Optional[str] = None,
    exec_cwd: Optional[Path] = None,
    explicit_tier: Optional[int] = None,
    round_robin_index: int = 0,
    exhausted_agents: Optional[Set[str]] = None,
    exhausted_lock: Optional[threading.Lock] = None,
    is_worktree: bool = False,
    collective_memory: Optional[CollectiveMemory] = None,
    preassigned_agent: Optional[str] = None,
    persist_cooldown: bool = True,
) -> Dict[str, Any]:
    current_depth = int(os.environ.get("ONE_BRAIN_DEPTH", "0") or "0")
    max_depth = int(cfg.get("max_depth", 1))
    if not allow_nested and not dry_run and current_depth >= max_depth:
        return {
            "task_id": task_id,
            "status": "blocked_recursion",
            "error": f"Recursion guard triggered: ONE_BRAIN_DEPTH={current_depth} >= max_depth={max_depth}. "
            "Workers must not re-enter one-brain orchestration.",
        }

    def snapshot_exhausted() -> Set[str]:
        if exhausted_agents is None:
            return set()
        if exhausted_lock is not None:
            with exhausted_lock:
                return set(exhausted_agents)
        return set(exhausted_agents)

    def mark_exhausted(aid: str, reason: str = "quota/auth") -> None:
        if exhausted_agents is not None:
            if exhausted_lock is not None:
                with exhausted_lock:
                    exhausted_agents.add(aid)
            else:
                exhausted_agents.add(aid)
        if persist_cooldown and not dry_run:
            record_quota_cooldown(workspace, cfg, aid, reason)

    local_tried: Set[str] = set()
    failover_notes: List[str] = []
    max_failovers = int(cfg.get("max_runtime_failovers", 5)) if (allow_fallback and not dry_run) else 0

    if preassigned_agent and preassigned_agent in cfg["agents"]:
        routing = {
            "agent": preassigned_agent,
            "tier": int(cfg["agents"][preassigned_agent].get("tier", 0)),
            "reason": f"Upfront pre-assignment -> {preassigned_agent}",
            "use_ui_forge": bool(is_ui_task(kind, prompt, explicit_ui_forge)),
            "use_threejs": bool(is_3d_task(kind, prompt)),
            "scores": {},
        }
    else:
        routing = route_task(
            cfg=cfg,
            prompt=prompt,
            kind=kind,
            explicit_agent=explicit_agent,
            explicit_ui_forge=explicit_ui_forge,
            explicit_tier=explicit_tier,
            exclude_agents=snapshot_exhausted(),
            round_robin_index=round_robin_index,
        )
    preferred_agent = routing["agent"]
    ui_forge_path = resolve_ui_forge_path(cfg, workspace)
    threejs_skills = resolve_threejs_skills(cfg, workspace)

    prompts_dir = run_dir / "prompts"
    logs_dir = run_dir / "logs"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    safe_id = re.sub(r"[^a-zA-Z0-9._-]", "-", task_id)
    result_file = logs_dir / f"{safe_id}.result.json"

    base_record: Dict[str, Any] = {}
    for attempt in range(max_failovers + 1):
        excluded = snapshot_exhausted() | local_tried
        effective_agent, resolved, sel_fallback = select_executable_agent(
            cfg=cfg,
            preferred_agent=preferred_agent,
            allow_fallback=allow_fallback,
            exclude_agents=excluded,
        )
        if sel_fallback and sel_fallback not in failover_notes:
            failover_notes.append(sel_fallback)

        local_tried.add(effective_agent)
        agent_cfg = cfg["agents"][effective_agent]
        agent_tier = int(agent_cfg.get("tier", 0))
        # Always enforce UI-Forge & Three.js directives for UI/3D tasks, even after quota failover!
        use_ui_forge = bool(is_ui_task(kind, prompt, explicit_ui_forge))
        use_threejs = bool(is_3d_task(kind, prompt))
        mem_brief = collective_memory.render_worker_brief(task_id) if collective_memory is not None else None

        full_prompt = build_worker_prompt(
            task_id=task_id,
            agent_id=effective_agent,
            agent_tier=agent_tier,
            mode=mode,
            raw_prompt=prompt,
            file_scope=file_scope,
            use_ui_forge=use_ui_forge,
            ui_forge_path=ui_forge_path,
            use_threejs=use_threejs,
            threejs_skills=threejs_skills,
            upstream_context=upstream_context,
            collective_memory_brief=mem_brief,
            kind=kind,
        )

        suffix = "" if attempt == 0 else f".retry{attempt}"
        prompt_file = prompts_dir / f"{safe_id}{suffix}.md"
        stdout_file = logs_dir / f"{safe_id}{suffix}.stdout.log"
        stderr_file = logs_dir / f"{safe_id}{suffix}.stderr.log"
        last_message_file = logs_dir / f"{safe_id}{suffix}.last.txt"
        prompt_file.write_text(full_prompt, encoding="utf-8")

        cmd, extra_env = build_cli_invocation(
            agent_id=effective_agent,
            agent_cfg=agent_cfg,
            resolved=resolved,
            mode=mode,
            prompt_text=full_prompt,
            prompt_file=prompt_file,
            last_message_file=last_message_file,
            model_override=model_override if attempt == 0 else None,
            attachments=attachments,
        )

        cmd_preview = [
            f"<prompt:{prompt_file.name}>" if tok == full_prompt else tok
            for tok in cmd
        ]

        base_record = {
            "task_id": task_id,
            "preferred_agent": preferred_agent,
            "agent": effective_agent,
            "tier": agent_tier,
            "agent_display": agent_cfg["display_name"],
            "routing_reason": routing["reason"],
            "fallback_note": " | ".join(failover_notes) if failover_notes else None,
            "attempts": attempt + 1,
            "use_ui_forge": use_ui_forge,
            "use_threejs": use_threejs,
            "ui_forge_skill": str(ui_forge_path) if ui_forge_path else None,
            "mode": mode,
            "file_scope": list(file_scope),
            "cwd": str(exec_cwd or workspace),
            "binary_status": resolved.status,
            "binary_detail": resolved.detail,
            "command_preview": cmd_preview,
            "prompt_file": str(prompt_file),
            "stdout_file": str(stdout_file),
            "stderr_file": str(stderr_file),
            "started_at": utc_now_iso(),
        }

        if dry_run:
            base_record["status"] = "dry_run"
            base_record["summary"] = f"[DRY RUN] Would execute on {effective_agent} (Tier {agent_tier})"
            result_file.write_text(json.dumps(base_record, indent=2), encoding="utf-8")
            return base_record

        if resolved.status not in {"ok", "shell_alias"}:
            base_record["status"] = "unavailable"
            base_record["error"] = f"No available CLI binary for '{preferred_agent}' ({resolved.detail})"
            base_record["finished_at"] = utc_now_iso()
            result_file.write_text(json.dumps(base_record, indent=2), encoding="utf-8")
            return base_record

        env = os.environ.copy()
        for raw_env_file in agent_cfg.get("env_files") or []:
            env_path = Path(str(raw_env_file)).expanduser()
            if not env_path.is_file():
                continue
            try:
                for raw_line in env_path.read_text(encoding="utf-8").splitlines():
                    line = raw_line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    if line.startswith("export "):
                        line = line[len("export "):].strip()
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip()
                    if len(v) >= 2 and v[0] == v[-1] and v[0] in {"'", '"'}:
                        v = v[1:-1]
                    if k and v and "YOUR_API_KEY" not in v and not env.get(k):
                        env[k] = v
            except OSError:
                continue
        env.update(extra_env)
        env["ONE_BRAIN_DEPTH"] = str(current_depth + 1)
        env["ONE_BRAIN_WORKER"] = effective_agent
        env["ONE_BRAIN_TIER"] = str(agent_tier)
        env["ONE_BRAIN_RUN_ID"] = run_id
        env["ONE_BRAIN_TASK_ID"] = task_id

        t0 = time.monotonic()
        quota_hit: Optional[str] = None
        try:
            proc = subprocess.run(
                cmd,
                cwd=str(exec_cwd or workspace),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
            duration = round(time.monotonic() - t0, 2)
            raw_out = proc.stdout or ""
            raw_err = proc.stderr or ""
            stdout_file.write_text(raw_out, encoding="utf-8")
            stderr_file.write_text(raw_err, encoding="utf-8")

            parsed = ""
            if last_message_file.is_file():
                parsed = last_message_file.read_text(encoding="utf-8").strip()
            if not parsed:
                parsed = parse_agent_output(raw_out, agent_cfg.get("output_format", "text"))
            base_record["exit_code"] = proc.returncode
            base_record["duration_seconds"] = duration
            base_record["finished_at"] = utc_now_iso()
            base_record["status"] = "succeeded" if proc.returncode == 0 else "failed"
            base_record["summary"] = parsed[:4000]
            if proc.returncode != 0:
                base_record["error"] = (raw_err or parsed or f"Exited with code {proc.returncode}")[:1500]
                quota_hit = is_quota_or_auth_error(raw_out, raw_err)
        except subprocess.TimeoutExpired as exc:
            duration = round(time.monotonic() - t0, 2)
            stdout_file.write_text((exc.stdout or "") if isinstance(exc.stdout, str) else "", encoding="utf-8")
            stderr_file.write_text((exc.stderr or "") if isinstance(exc.stderr, str) else "", encoding="utf-8")
            base_record["exit_code"] = -1
            base_record["duration_seconds"] = duration
            base_record["finished_at"] = utc_now_iso()
            base_record["status"] = "timeout"
            base_record["error"] = f"Timed out after {timeout_seconds}s"
        except OSError as exc:
            duration = round(time.monotonic() - t0, 2)
            base_record["exit_code"] = -1
            base_record["duration_seconds"] = duration
            base_record["finished_at"] = utc_now_iso()
            base_record["status"] = "failed"
            base_record["error"] = f"OS error launching CLI: {exc}"

        if base_record["status"] == "succeeded":
            break

        if quota_hit and attempt < max_failovers:
            mark_exhausted(effective_agent, reason=quota_hit)
            failover_notes.append(f"'{effective_agent}' hit quota/auth ({quota_hit}); auto-failing over")
            # If retrying a write task in an isolated worktree, restore a clean HEAD before next worker runs
            if is_worktree and exec_cwd and mode == "write":
                git_run(["reset", "--hard", "HEAD"], cwd=exec_cwd, check=False)
                git_run(["clean", "-fd"], cwd=exec_cwd, check=False)
            # Ensure a healthy fallback still exists before looping
            next_agent, next_res, _ = select_executable_agent(
                cfg=cfg,
                preferred_agent=preferred_agent,
                allow_fallback=True,
                exclude_agents=snapshot_exhausted() | local_tried,
            )
            if next_agent not in local_tried and next_res.status in {"ok", "shell_alias"}:
                continue
        break

    result_file.write_text(json.dumps(base_record, indent=2), encoding="utf-8")
    return base_record


def compute_waves(tasks: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    by_id: Dict[str, Dict[str, Any]] = {}
    for t in tasks:
        tid = t.get("id")
        if not tid or not isinstance(tid, str):
            raise ValueError("Every task in plan.json must have a non-empty string 'id'.")
        if tid in by_id:
            raise ValueError(f"Duplicate task id '{tid}' in plan.json.")
        by_id[tid] = t

    indegree: Dict[str, int] = {tid: 0 for tid in by_id}
    children: Dict[str, List[str]] = {tid: [] for tid in by_id}
    for tid, t in by_id.items():
        deps = t.get("depends_on") or []
        for dep in deps:
            if dep not in by_id:
                raise ValueError(f"Task '{tid}' depends on unknown task '{dep}'.")
            indegree[tid] += 1
            children[dep].append(tid)

    waves: List[List[Dict[str, Any]]] = []
    ready = [tid for tid, deg in indegree.items() if deg == 0]
    visited = 0

    while ready:
        wave_ids = list(ready)
        ready = []
        waves.append([by_id[tid] for tid in wave_ids])
        visited += len(wave_ids)
        for tid in wave_ids:
            for ch in children[tid]:
                indegree[ch] -= 1
                if indegree[ch] == 0:
                    ready.append(ch)

    if visited != len(by_id):
        raise ValueError("Dependency cycle detected in plan.json.")
    return waves


def detect_wave_scope_overlaps(wave: Sequence[Dict[str, Any]]) -> List[str]:
    write_tasks = [t for t in wave if t.get("mode", "write") == "write"]
    if len(write_tasks) <= 1:
        return []
    warnings: List[str] = []
    for i in range(len(write_tasks)):
        s1 = set(write_tasks[i].get("file_scope") or [])
        for j in range(i + 1, len(write_tasks)):
            s2 = set(write_tasks[j].get("file_scope") or [])
            if not s1 or not s2:
                warnings.append(
                    f"Parallel write tasks '{write_tasks[i]['id']}' and '{write_tasks[j]['id']}' "
                    "have an unrestricted file_scope; using isolated worktrees to guard merges."
                )
            else:
                overlap = s1 & s2
                if overlap:
                    warnings.append(
                        f"Overlapping file_scope between '{write_tasks[i]['id']}' and '{write_tasks[j]['id']}': {sorted(overlap)}"
                    )
    return warnings


def write_markdown_report(run_dir: Path, summary: Dict[str, Any]) -> Path:
    tm = summary.get("token_metrics") or compute_token_metrics(summary["results"])
    lines = [
        f"# One-Brain Run Report — `{summary['run_id']}`",
        "",
        f"- **Goal**: {summary.get('goal', 'N/A')}",
        f"- **Status**: `{summary['status']}`",
        f"- **Workspace**: `{summary['workspace']}`",
        f"- **Host CLI**: `{summary.get('host') or 'unspecified'}`",
        f"- **Worktree Isolation**: `{summary.get('worktrees_enabled')}`",
        f"- **Collective Memory**: `{summary.get('memory_file') or 'N/A'}`",
        f"- **Token Conservation**: **{tm['offloaded_from_tier0_pct']}% offloaded from Tier 0** "
        f"(T0: {tm['tier0_tasks']} · T1 Free Cloud: {tm['tier1_tasks']} · T2 Distributed Workers: {tm['tier2_tasks']} · Failovers: {tm['failover_events']})",
        f"- **Started**: {summary['started_at']}",
        f"- **Finished**: {summary['finished_at']}",
        "",
        "## Task Results",
        "",
        "| Wave | Task ID | Agent | Tier | Mode | UI-Forge | Status | Duration | Notes |",
        "| ---: | :--- | :--- | :---: | :--- | :---: | :--- | ---: | :--- |",
    ]
    for r in summary["results"]:
        note = r.get("fallback_note") or r.get("error") or ""
        if r.get("merge", {}).get("conflict"):
            note = f"MERGE CONFLICT (branch: {r['merge'].get('preserved_branch')})"
        note = note.replace("\n", " ").replace("|", "/")[:100]
        dur = f"{r.get('duration_seconds', 0)}s" if "duration_seconds" in r else "-"
        tier_str = f"T{r['tier']}" if "tier" in r and r["tier"] is not None else "-"
        lines.append(
            f"| {r.get('wave', '-')} | `{r['task_id']}` | `{r.get('agent', '-')}` | {tier_str} | "
            f"`{r.get('mode', '-')}` | {'yes' if r.get('use_ui_forge') else 'no'} | "
            f"`{r['status']}` | {dur} | {note} |"
        )
    report_path = run_dir / "report.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report_path


def cmd_doctor(args: argparse.Namespace) -> int:
    workspace = Path(args.cwd).resolve()
    cfg = load_config(workspace, args.config)
    ui_forge_path = resolve_ui_forge_path(cfg, workspace)
    git_ok = is_git_repo(workspace)
    ollama_bin = shutil.which("ollama")
    active_cooldown = load_quota_cooldown(workspace, ignore_cooldown=False)

    agent_reports: Dict[str, Any] = {}
    for aid, acfg in cfg["agents"].items():
        res = resolve_agent_binary(aid, acfg)
        cool_info = active_cooldown.get(aid)
        agent_reports[aid] = {
            "tier": int(acfg.get("tier", 0)),
            "display_name": acfg["display_name"],
            "role": acfg["role"],
            "model_label": acfg["model_label"],
            "configured_bin": acfg["bin"],
            "auth_hint": acfg.get("auth_hint", ""),
            "status": res.status,
            "cooldown": cool_info,
            "resolved_command": res.command,
            "via_shell": res.via_shell,
            "used_fallback_bin": res.used_fallback_bin,
            "detail": res.detail,
            "fallback_agents": acfg.get("fallback_agents", []),
        }

    tier_counts: Dict[str, Dict[str, int]] = {}
    for t in (0, 1, 2):
        members = [rep for rep in agent_reports.values() if rep["tier"] == t]
        ok_cnt = sum(1 for m in members if m["status"] in {"ok", "shell_alias"})
        tier_counts[str(t)] = {"ready": ok_cnt, "total": len(members)}

    payload = {
        "version": cfg.get("version", "2.0.0"),
        "workspace": str(workspace),
        "git_repo": git_ok,
        "git_branch": git_current_branch(workspace) if git_ok else None,
        "ui_forge_found": ui_forge_path is not None,
        "ui_forge_path": str(ui_forge_path) if ui_forge_path else None,
        "ollama_installed": ollama_bin is not None,
        "ollama_path": ollama_bin,
        "recursion_depth": int(os.environ.get("ONE_BRAIN_DEPTH", "0") or "0"),
        "tier_counts": tier_counts,
        "agents": agent_reports,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    total_ready = sum(c["ready"] for c in tier_counts.values())
    total_all = sum(c["total"] for c in tier_counts.values())
    print(f"One-Brain Doctor (v{payload['version']} — 3-Tier Hierarchical Orchestrator)")
    print("=" * 74)
    print(f"Workspace : {payload['workspace']}")
    print(f"Git Repo  : {'yes (' + str(payload['git_branch']) + ')' if git_ok else 'no (write waves will run sequentially)'}")
    print(f"UI-Forge  : {'FOUND -> ' + str(ui_forge_path) if ui_forge_path else 'NOT FOUND (~/.agents/skills/ui-forge/SKILL.md)'}")
    print(f"Ollama    : {'INSTALLED -> ' + str(ollama_bin) if ollama_bin else 'not installed (optional local Tier-2 backend)'}")
    print(f"Ready CLIs: {total_ready}/{total_all} (T0: {tier_counts['0']['ready']}/{tier_counts['0']['total']} · T1: {tier_counts['1']['ready']}/{tier_counts['1']['total']} · T2: {tier_counts['2']['ready']}/{tier_counts['2']['total']})")
    print(f"Depth     : ONE_BRAIN_DEPTH={payload['recursion_depth']} (max={cfg.get('max_depth', 1)})")

    tier_meta = cfg.get("tiers", {})
    for t in (0, 1, 2):
        t_info = tier_meta.get(str(t), {})
        t_name = t_info.get("name", f"Tier {t}")
        print("-" * 74)
        print(f" {t_name} ({tier_counts[str(t)]['ready']}/{tier_counts[str(t)]['total']} ready)")
        print("-" * 74)
        for aid, rep in agent_reports.items():
            if rep["tier"] != t:
                continue
            if rep.get("cooldown"):
                icon = "COOL"
            else:
                icon = "OK  " if rep["status"] in {"ok", "shell_alias"} else "MISS"
            print(f"[{icon}] {aid:<9} | {rep['display_name']}")
            print(f"       Role   : {rep['role']}")
            print(f"       Binary : {rep['status']} -> {rep['detail']}")
            if rep.get("cooldown"):
                rem = max(0, int(float(rep["cooldown"].get("expires_at", 0)) - time.time()))
                print(f"       Cool   : quota cooldown ({rep['cooldown'].get('reason')}, ~{rem}s left)")
            if rep.get("auth_hint"):
                print(f"       Auth   : {rep['auth_hint']}")
            print(f"       Backup : {', '.join(rep['fallback_agents'][:5])}")
    print("=" * 74)
    return 0


def cmd_route(args: argparse.Namespace) -> int:
    workspace = Path(args.cwd).resolve()
    cfg = load_config(workspace, args.config)
    explicit_ui = True if args.ui_forge else None
    cooldown_map = load_quota_cooldown(workspace, ignore_cooldown=args.ignore_cooldown)
    excluded = set(cooldown_map.keys())
    decision = route_task(
        cfg,
        args.prompt,
        kind=args.kind,
        explicit_agent=args.agent,
        explicit_ui_forge=explicit_ui,
        explicit_tier=args.tier,
        exclude_agents=excluded,
    )
    effective, res, fb_note = select_executable_agent(
        cfg,
        decision["agent"],
        allow_fallback=not args.no_fallback,
        exclude_agents=excluded,
    )
    eff_tier = int(cfg["agents"][effective].get("tier", 0))
    out = {
        "preferred_agent": decision["agent"],
        "effective_agent": effective,
        "tier": eff_tier,
        "role": cfg["agents"][effective]["role"],
        "model": cfg["agents"][effective]["model_label"],
        "use_ui_forge": bool(is_ui_task(args.kind, args.prompt, explicit_ui)),
        "use_threejs": bool(is_3d_task(args.kind, args.prompt)),
        "reason": decision["reason"],
        "fallback_note": fb_note,
        "active_cooldowns": sorted(excluded),
        "binary_status": res.status,
        "binary_detail": res.detail,
        "scores": decision["scores"],
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"Agent     : {out['effective_agent']} [Tier {out['tier']}] ({out['role']} — {out['model']})")
        print(f"UI-Forge  : {'MANDATORY' if out['use_ui_forge'] else 'no'}")
        if out["use_threejs"]:
            print("Three.js  : MANDATORY (~/.agents/skills/threejs-*/SKILL.md)")
        print(f"Reason    : {out['reason']}")
        if out["fallback_note"]:
            print(f"Fallback  : {out['fallback_note']}")
        print(f"Binary    : {out['binary_status']} ({out['binary_detail']})")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    workspace = Path(args.cwd).resolve()
    cfg = load_config(workspace, args.config)

    prompt = args.prompt
    if args.prompt_file:
        prompt = Path(args.prompt_file).read_text(encoding="utf-8")
    if not prompt:
        raise SystemExit("Error: provide --prompt or --prompt-file")

    run_id = args.run_id or make_run_id()
    run_dir = workspace / ".one-brain" / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    file_scope = [s.strip() for s in (args.file_scope or "").split(",") if s.strip()]
    explicit_ui = True if args.ui_forge else None
    timeout = args.timeout or int(cfg.get("default_timeout_seconds", 900))
    exhausted: Set[str] = set(load_quota_cooldown(workspace, ignore_cooldown=args.ignore_cooldown).keys())

    rec = execute_single_task(
        cfg=cfg,
        workspace=workspace,
        run_dir=run_dir,
        run_id=run_id,
        task_id=args.task_id or "single-task",
        prompt=prompt,
        kind=args.kind,
        explicit_agent=args.agent,
        explicit_tier=args.tier,
        mode=args.mode,
        file_scope=file_scope,
        explicit_ui_forge=explicit_ui,
        attachments=args.attach or [],
        model_override=args.model,
        timeout_seconds=timeout,
        allow_fallback=not args.no_fallback,
        dry_run=args.dry_run,
        allow_nested=args.allow_nested,
        exhausted_agents=exhausted,
    )

    if args.json:
        print(json.dumps(rec, indent=2))
    else:
        print(f"Run ID   : {run_id}")
        print(f"Agent    : {rec.get('agent')} [Tier {rec.get('tier', '-')}] ({rec.get('agent_display')})")
        print(f"UI-Forge : {'yes' if rec.get('use_ui_forge') else 'no'}")
        print(f"Status   : {rec.get('status')}")
        if rec.get("fallback_note"):
            print(f"Fallback : {rec['fallback_note']}")
        print(f"Command  : {' '.join(rec.get('command_preview', []))}")
        if rec.get("error"):
            print(f"Error    : {rec['error']}")
        elif rec.get("summary"):
            print("\n--- Output Summary ---")
            print(rec["summary"])
        print(f"\nLogs     : {run_dir}")

    return 0 if rec["status"] in {"succeeded", "dry_run"} else 1


def cmd_plan(args: argparse.Namespace) -> int:
    """Upfront task-to-agent pre-assignment preview & lock (runs before any agent executes)."""
    workspace = Path(args.cwd).resolve()
    cfg = load_config(workspace, args.config)
    plan_path = Path(args.plan).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    tasks = plan.get("tasks") or []
    if not tasks:
        raise SystemExit("Error: plan.json contains no tasks.")

    waves = compute_waves(tasks)
    cooldown_map = load_quota_cooldown(workspace, ignore_cooldown=args.ignore_cooldown)
    roster = pre_assign_plan(
        cfg=cfg,
        plan=plan,
        waves=waves,
        exclude_agents=set(cooldown_map.keys()),
        allow_fallback=not args.no_fallback,
    )
    token_metrics = compute_token_metrics(roster)
    design_context = detect_project_design_files(workspace)

    assigned_plan = dict(plan)
    by_tid = {r["task_id"]: r for r in roster}
    assigned_tasks: List[Dict[str, Any]] = []
    for t in tasks:
        t_copy = dict(t)
        r = by_tid[t["id"]]
        t_copy["agent"] = r["agent"]
        t_copy["tier"] = r["tier"]
        if r["use_ui_forge"]:
            t_copy["ui_forge"] = True
        assigned_tasks.append(t_copy)
    assigned_plan["tasks"] = assigned_tasks

    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(assigned_plan, indent=2), encoding="utf-8")

    payload = {
        "goal": plan.get("goal", ""),
        "workspace": str(workspace),
        "design_context": design_context,
        "active_cooldowns": list(cooldown_map.keys()),
        "token_metrics": token_metrics,
        "roster": roster,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print("One-Brain Upfront Task Assignment Plan")
    print("=" * 74)
    print(f"Goal        : {payload['goal']}")
    print(f"Token Saving: {token_metrics['offloaded_from_tier0_pct']}% offloaded from Tier 0 "
          f"(T0: {token_metrics['tier0_tasks']} · T1: {token_metrics['tier1_tasks']} · T2: {token_metrics['tier2_tasks']})")
    if cooldown_map:
        print(f"Cooldowns   : skipped {', '.join(sorted(cooldown_map.keys()))}")
    if args.out:
        print(f"Saved Plan  : {Path(args.out).resolve()}")
    print("-" * 74)
    for r in roster:
        ui_tag = " [ui-forge+threejs]" if (r["use_ui_forge"] and r["use_threejs"]) else (" [ui-forge]" if r["use_ui_forge"] else (" [threejs]" if r["use_threejs"] else ""))
        fb_tag = " [fallback]" if r.get("fallback_note") else ""
        print(f"  Wave {r['wave']}: {r['task_id']:<20} -> {r['agent']:<8} [T{r['tier']}] ({r['mode']}){ui_tag}{fb_tag}")
        print(f"          role  : {r['role']}")
        print(f"          why   : {r['reason']}")
    print("=" * 74)
    return 0


def cmd_orchestrate(args: argparse.Namespace) -> int:
    workspace = Path(args.cwd).resolve()
    cfg = load_config(workspace, args.config)
    plan_path = Path(args.plan).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    tasks = plan.get("tasks") or []
    if not tasks:
        raise SystemExit("Error: plan.json contains no tasks.")

    waves = compute_waves(tasks)
    run_id = args.run_id or make_run_id()
    run_dir = workspace / ".one-brain" / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(plan_path, run_dir / "plan.json")

    git_ok = is_git_repo(workspace)
    use_worktrees = bool(git_ok and not args.no_worktrees and not args.dry_run)
    max_workers = args.max_workers or int(cfg.get("max_parallel_workers", 4))
    default_timeout = args.timeout or int(cfg.get("default_timeout_seconds", 900))
    started_at = utc_now_iso()

    # Phase 0: Load quota cooldowns, pre-assign EVERY task upfront, and initialize Shared Collective Memory
    cooldown_map = load_quota_cooldown(workspace, ignore_cooldown=args.ignore_cooldown)
    exhausted_agents: Set[str] = set(cooldown_map.keys())
    exhausted_lock = threading.Lock()
    roster = pre_assign_plan(
        cfg=cfg,
        plan=plan,
        waves=waves,
        exclude_agents=exhausted_agents,
        allow_fallback=not args.no_fallback,
    )
    roster_by_id = {r["task_id"]: r for r in roster}
    (run_dir / "assigned-plan.json").write_text(json.dumps({"goal": plan.get("goal", ""), "roster": roster}, indent=2), encoding="utf-8")

    design_context = detect_project_design_files(workspace)
    collective_memory = CollectiveMemory(
        run_id=run_id,
        goal=plan.get("goal", ""),
        workspace=workspace,
        run_dir=run_dir,
        roster=roster,
        design_context=design_context,
        mirror_workspace=not args.dry_run,
    )

    all_results: List[Dict[str, Any]] = []
    results_by_id: Dict[str, Dict[str, Any]] = {}
    overall_status = "succeeded"
    warnings: List[str] = []
    if cooldown_map:
        warnings.append(f"Active quota cooldowns skipped upfront: {', '.join(sorted(cooldown_map.keys()))}")

    for wave_idx, wave in enumerate(waves, start=1):
        wave_warnings = detect_wave_scope_overlaps(wave)
        warnings.extend(wave_warnings)

        # Skip tasks whose dependencies failed or conflicted
        runnable: List[Dict[str, Any]] = []
        for task in wave:
            tid = task["id"]
            planned = roster_by_id[tid]
            deps = task.get("depends_on") or []
            failed_deps = [
                d for d in deps
                if results_by_id.get(d, {}).get("status") not in {"succeeded", "dry_run", "delegated_to_host"}
            ]
            if failed_deps:
                skipped = {
                    "wave": wave_idx,
                    "task_id": tid,
                    "agent": planned["agent"],
                    "tier": planned["tier"],
                    "mode": task.get("mode", "write"),
                    "use_ui_forge": False,
                    "use_threejs": False,
                    "status": "skipped_failed_dependency",
                    "error": f"Skipped because upstream task(s) did not succeed: {', '.join(failed_deps)}",
                }
                all_results.append(skipped)
                results_by_id[tid] = skipped
                collective_memory.record_result(skipped)
                overall_status = "partial_failure"
                continue

            # If --skip-host-tasks is enabled and task was pre-assigned to host, hand back to host Brain
            if args.skip_host_tasks and args.host and planned["agent"] == args.host:
                host_rec = {
                    "wave": wave_idx,
                    "task_id": tid,
                    "agent": args.host,
                    "tier": planned["tier"],
                    "mode": task.get("mode", "write"),
                    "use_ui_forge": planned["use_ui_forge"],
                    "use_threejs": planned["use_threejs"],
                    "status": "delegated_to_host",
                    "summary": f"Run natively inside host CLI '{args.host}' (Collective Memory: {collective_memory.md_path})",
                }
                all_results.append(host_rec)
                results_by_id[tid] = host_rec
                collective_memory.record_result(host_rec)
                continue

            runnable.append(task)

        if not runnable:
            continue

        # Decide whether write tasks in this wave need isolated worktrees
        write_tasks = [t for t in runnable if t.get("mode", "write") == "write"]
        wave_parallel_writes = len(write_tasks) > 1
        should_isolate_writes = use_worktrees and (wave_parallel_writes or args.always_worktree)
        # If multiple write tasks but not using worktrees (e.g. non-git folder), run sequentially!
        wave_concurrency = 1 if (wave_parallel_writes and not should_isolate_writes and not args.dry_run) else min(max_workers, len(runnable))

        # Provision worktrees before spawning threads
        worktree_map: Dict[str, Tuple[Path, str]] = {}
        if should_isolate_writes:
            for t in write_tasks:
                wt_path, branch = create_worktree(workspace, run_dir, run_id, t["id"])
                worktree_map[t["id"]] = (wt_path, branch)

        def run_one(task: Dict[str, Any]) -> Dict[str, Any]:
            tid = task["id"]
            planned = roster_by_id[tid]
            deps = task.get("depends_on") or []
            upstream_parts: List[str] = []
            for d in deps:
                prev = results_by_id.get(d, {})
                prev_sum = prev.get("summary") or ""
                if prev_sum:
                    upstream_parts.append(f"### From `{d}` ({prev.get('agent', 'unknown')} / T{prev.get('tier', '-')}):\n{prev_sum[:1200]}")
            upstream_ctx = "\n\n".join(upstream_parts) if upstream_parts else None
            exec_cwd = worktree_map[tid][0] if tid in worktree_map else workspace

            rec = execute_single_task(
                cfg=cfg,
                workspace=workspace,
                run_dir=run_dir,
                run_id=run_id,
                task_id=tid,
                prompt=task["prompt"],
                kind=task.get("kind"),
                explicit_agent=task.get("agent"),
                explicit_tier=task.get("tier"),
                mode=task.get("mode", "write"),
                file_scope=task.get("file_scope") or [],
                explicit_ui_forge=task.get("ui_forge"),
                attachments=task.get("attachments") or [],
                model_override=task.get("model"),
                timeout_seconds=int(task.get("timeout_seconds", default_timeout)),
                allow_fallback=not args.no_fallback,
                dry_run=args.dry_run,
                allow_nested=args.allow_nested,
                upstream_context=upstream_ctx,
                exec_cwd=exec_cwd,
                round_robin_index=planned["round_robin_index"],
                exhausted_agents=exhausted_agents,
                exhausted_lock=exhausted_lock,
                is_worktree=tid in worktree_map,
                collective_memory=collective_memory,
                preassigned_agent=planned["agent"],
            )
            rec["wave"] = wave_idx
            return rec

        wave_results: List[Dict[str, Any]] = []
        if wave_concurrency <= 1:
            for t in runnable:
                wave_results.append(run_one(t))
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=wave_concurrency) as pool:
                future_map = {pool.submit(run_one, t): t for t in runnable}
                for fut in concurrent.futures.as_completed(future_map):
                    wave_results.append(fut.result())

        # Preserve plan order within the wave for deterministic sequential merges
        order_index = {t["id"]: idx for idx, t in enumerate(runnable)}
        wave_results.sort(key=lambda r: order_index.get(r["task_id"], 0))

        for rec in wave_results:
            tid = rec["task_id"]
            if tid in worktree_map:
                wt_path, branch = worktree_map[tid]
                if rec["status"] == "succeeded":
                    merge_info = commit_and_merge_worktree(
                        repo_root=workspace,
                        wt_path=wt_path,
                        branch=branch,
                        task_id=tid,
                        file_scope=rec.get("file_scope") or [],
                        keep_worktree=args.keep_worktrees,
                    )
                    rec["merge"] = merge_info
                    if merge_info.get("conflict"):
                        rec["status"] = "merge_conflict"
                        overall_status = "merge_conflict"
                elif not args.keep_worktrees:
                    git_run(["worktree", "remove", "--force", str(wt_path)], cwd=workspace, check=False)
                    git_run(["branch", "-D", branch], cwd=workspace, check=False)

            if rec["status"] not in {"succeeded", "dry_run", "delegated_to_host"}:
                if overall_status == "succeeded":
                    overall_status = "partial_failure"

            all_results.append(rec)
            results_by_id[tid] = rec
            collective_memory.record_result(rec)

    token_metrics = compute_token_metrics(all_results)
    summary = {
        "run_id": run_id,
        "goal": plan.get("goal", ""),
        "status": "dry_run" if args.dry_run else overall_status,
        "workspace": str(workspace),
        "host": args.host,
        "worktrees_enabled": use_worktrees,
        "memory_file": str(collective_memory.md_path),
        "memory_json": str(collective_memory.json_path),
        "token_metrics": token_metrics,
        "warnings": warnings,
        "started_at": started_at,
        "finished_at": utc_now_iso(),
        "results": all_results,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    report_path = write_markdown_report(run_dir, summary)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"One-Brain Orchestration {'(DRY RUN)' if args.dry_run else ''}")
        print("=" * 72)
        print(f"Run ID : {run_id}")
        print(f"Goal   : {summary['goal']}")
        print(f"Status : {summary['status']}")
        print(f"Memory : {collective_memory.md_path}")
        print(f"Tokens : {token_metrics['offloaded_from_tier0_pct']}% offloaded from Tier 0 "
              f"(T0: {token_metrics['tier0_tasks']} · T1: {token_metrics['tier1_tasks']} · T2: {token_metrics['tier2_tasks']})")
        print(f"Report : {report_path}")
        if warnings:
            print("\nWarnings:")
            for w in warnings:
                print(f"  - {w}")
        print("\nWaves:")
        for r in all_results:
            ui_tag = " [ui-forge+threejs]" if (r.get("use_ui_forge") and r.get("use_threejs")) else (" [ui-forge]" if r.get("use_ui_forge") else (" [threejs]" if r.get("use_threejs") else ""))
            fb_tag = " [fallback]" if r.get("fallback_note") else ""
            t_tag = f"T{r['tier']}" if r.get("tier") is not None else "T-"
            print(f"  Wave {r.get('wave')}: {r['task_id']:<20} -> {r.get('agent', '-'):<8} [{t_tag}] ({r.get('mode', '-')}) {r['status']}{ui_tag}{fb_tag}")
            if args.dry_run and r.get("command_preview"):
                print(f"          cmd: {' '.join(r['command_preview'])}")
        print("=" * 72)

    return 0 if summary["status"] in {"succeeded", "dry_run"} else 1


def cmd_status(args: argparse.Namespace) -> int:
    workspace = Path(args.cwd).resolve()
    runs_root = workspace / ".one-brain" / "runs"
    if not runs_root.is_dir():
        print("No one-brain runs found in this workspace.")
        return 0

    if args.run_id:
        run_dir = runs_root / args.run_id
    else:
        dirs = sorted([d for d in runs_root.iterdir() if d.is_dir()], reverse=True)
        if not dirs:
            print("No one-brain runs found in this workspace.")
            return 0
        run_dir = dirs[0]

    summary_file = run_dir / "summary.json"
    if summary_file.is_file():
        data = json.loads(summary_file.read_text(encoding="utf-8"))
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            report = run_dir / "report.md"
            if report.is_file():
                print(report.read_text(encoding="utf-8"))
            else:
                print(json.dumps(data, indent=2))
        return 0

    print(f"Run directory: {run_dir}")
    for res in sorted((run_dir / "logs").glob("*.result.json")):
        rec = json.loads(res.read_text(encoding="utf-8"))
        print(f"- {rec['task_id']}: {rec['status']} ({rec.get('agent')})")
    return 0


def cmd_cleanup(args: argparse.Namespace) -> int:
    workspace = Path(args.cwd).resolve()
    if not is_git_repo(workspace):
        print("Not a git repository; nothing to clean up for worktrees/branches.")
        return 0

    runs_root = workspace / ".one-brain" / "runs"
    target_prefix = f"one-brain/{args.run_id}/" if args.run_id else "one-brain/"

    # Remove worktrees under .one-brain/runs
    if runs_root.is_dir():
        run_dirs = [runs_root / args.run_id] if args.run_id else list(runs_root.iterdir())
        for rd in run_dirs:
            wt_root = rd / "worktrees"
            if wt_root.is_dir():
                for wt in wt_root.iterdir():
                    if wt.is_dir():
                        print(f"Removing worktree: {wt}")
                        git_run(["worktree", "remove", "--force", str(wt)], cwd=workspace, check=False)

    git_run(["worktree", "prune"], cwd=workspace, check=False)

    br_proc = git_run(["branch", "--list", f"{target_prefix}*"], cwd=workspace, check=False)
    for line in br_proc.stdout.splitlines():
        branch = line.strip().lstrip("* ").strip()
        if branch.startswith(target_prefix):
            print(f"Deleting branch: {branch}")
            git_run(["branch", "-D", branch], cwd=workspace, check=False)

    print("Cleanup complete.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="dispatch.py",
        description="One-Brain v3.0 3-Tier Hierarchical Multi-Agent Orchestrator with Shared Collective Memory, Upfront Pre-Assignment, Persistent Quota Cooldown & Token Conservation.",
    )
    p.add_argument("--cwd", default=".", help="Target workspace directory (default: current directory)")
    p.add_argument("--config", default=None, help="Optional path to custom agents.json override")

    sub = p.add_subparsers(dest="command", required=True)

    # doctor
    p_doc = sub.add_parser("doctor", help="Check tiered CLI availability, aliases, ollama, git status, and ui-forge skill")
    p_doc.add_argument("--json", action="store_true", help="Emit JSON output")
    p_doc.set_defaults(func=cmd_doctor)

    # route
    p_rt = sub.add_parser("route", help="Preview best-fit tiered agent routing for a task")
    p_rt.add_argument("--prompt", required=True, help="Task description")
    p_rt.add_argument("--kind", default=None, help="Optional task kind (architecture, research, frontend, review, basic, tests, ...)")
    p_rt.add_argument("--agent", default="auto", help="Explicit agent ID, tier0|tier1|tier2, or 'auto'")
    p_rt.add_argument("--tier", type=int, choices=[0, 1, 2], default=None, help="Force a specific tier (0=Brains, 1=Free Cloud Thinkers, 2=Basic Workers)")
    p_rt.add_argument("--ui-forge", action="store_true", help="Force UI-Forge directive on UI/3D tasks")
    p_rt.add_argument("--no-fallback", action="store_true", help="Disable fallback agent selection")
    p_rt.add_argument("--ignore-cooldown", action="store_true", help="Ignore active quota cooldowns")
    p_rt.add_argument("--json", action="store_true", help="Emit JSON output")
    p_rt.set_defaults(func=cmd_route)

    # plan (upfront pre-assignment)
    p_pl = sub.add_parser("plan", help="Decide beforehand which agent & tier handles every task in plan.json")
    p_pl.add_argument("--plan", required=True, help="Path to plan.json")
    p_pl.add_argument("--out", default=None, help="Optional path to write locked assigned-plan.json")
    p_pl.add_argument("--no-fallback", action="store_true", help="Disable fallback agent selection")
    p_pl.add_argument("--ignore-cooldown", action="store_true", help="Ignore active quota cooldowns")
    p_pl.add_argument("--json", action="store_true", help="Emit JSON output")
    p_pl.set_defaults(func=cmd_plan)

    # run
    p_run = sub.add_parser("run", help="Dispatch a single task to one agent (with automatic quota failover)")
    p_run.add_argument("--task-id", default="single-task", help="Identifier for logs and artifacts")
    p_run.add_argument("--agent", default="auto", help="Any configured agent ID, tier0 | tier1 | tier2, or auto")
    p_run.add_argument("--tier", type=int, choices=[0, 1, 2], default=None, help="Force a specific tier (0, 1, or 2)")
    p_run.add_argument("--kind", default=None, help="Task kind hint")
    p_run.add_argument("--mode", choices=["read", "write"], default="write", help="Read-only or write task")
    p_run.add_argument("--prompt", default=None, help="Inline task prompt")
    p_run.add_argument("--prompt-file", default=None, help="Path to markdown/text prompt file")
    p_run.add_argument("--file-scope", default=None, help="Comma-separated allowed files/folders")
    p_run.add_argument("--ui-forge", action="store_true", help="Mandate ui-forge skill on UI/3D tasks")
    p_run.add_argument("--attach", action="append", default=[], help="Attach file/image (used by OpenCode/Kilo/Codex)")
    p_run.add_argument("--model", default=None, help="Override model for this invocation")
    p_run.add_argument("--timeout", type=int, default=None, help="Timeout in seconds")
    p_run.add_argument("--run-id", default=None, help="Explicit run ID")
    p_run.add_argument("--no-fallback", action="store_true", help="Fail instead of falling back if primary CLI is missing or quota-limited")
    p_run.add_argument("--ignore-cooldown", action="store_true", help="Ignore active quota cooldowns")
    p_run.add_argument("--dry-run", action="store_true", help="Show resolved command without executing")
    p_run.add_argument("--allow-nested", action="store_true", help="Override recursion guard")
    p_run.add_argument("--json", action="store_true", help="Emit JSON output")
    p_run.set_defaults(func=cmd_run)

    # orchestrate
    p_orc = sub.add_parser("orchestrate", help="Pre-assign tasks, build Collective Memory, and execute DAG in parallel waves")
    p_orc.add_argument("--plan", required=True, help="Path to plan.json")
    p_orc.add_argument("--host", default=None, help="Host CLI acting as Brain (e.g. agy, codex, cursor, gemini, opencode)")
    p_orc.add_argument("--skip-host-tasks", action="store_true", help="Mark host-routed tasks for native execution instead of spawning self")
    p_orc.add_argument("--max-workers", type=int, default=None, help="Max concurrent workers per wave")
    p_orc.add_argument("--timeout", type=int, default=None, help="Default task timeout in seconds")
    p_orc.add_argument("--run-id", default=None, help="Explicit run ID")
    p_orc.add_argument("--no-worktrees", action="store_true", help="Disable git worktree isolation (runs parallel writes sequentially)")
    p_orc.add_argument("--always-worktree", action="store_true", help="Use a git worktree even for single write tasks")
    p_orc.add_argument("--keep-worktrees", action="store_true", help="Keep task branches/worktrees after merge")
    p_orc.add_argument("--no-fallback", action="store_true", help="Disable fallback agents")
    p_orc.add_argument("--ignore-cooldown", action="store_true", help="Ignore active quota cooldowns")
    p_orc.add_argument("--dry-run", action="store_true", help="Validate DAG, build Collective Memory, and preview wave commands without executing")
    p_orc.add_argument("--allow-nested", action="store_true", help="Override recursion guard")
    p_orc.add_argument("--json", action="store_true", help="Emit JSON summary")
    p_orc.set_defaults(func=cmd_orchestrate)

    # status
    p_st = sub.add_parser("status", help="Show status of the latest or specified run")
    p_st.add_argument("run_id", nargs="?", default=None, help="Optional run ID")
    p_st.add_argument("--json", action="store_true", help="Emit JSON output")
    p_st.set_defaults(func=cmd_status)

    # cleanup
    p_cl = sub.add_parser("cleanup", help="Remove leftover one-brain git worktrees and temporary branches")
    p_cl.add_argument("run_id", nargs="?", default=None, help="Optional run ID (omit to clean all)")
    p_cl.set_defaults(func=cmd_cleanup)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())

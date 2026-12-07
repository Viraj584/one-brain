#!/usr/bin/env python3
"""
One-Brain v3.0 Automated Verification Suite.

Validates:
  1. Syntax & config schema (v3.0.0, 14 agents across 3 tiers, 0 Continue/cn refs, valid fallbacks)
  2. Live CLI preflight via `doctor --json` (Tier 0/1/2 availability & ui-forge discovery)
  3. Upfront pre-assignment via `plan --json` (round-robin Tier-2 distribution & Token Conservation Score)
  4. Full `orchestrate --dry-run` (Collective Memory files, `<<< YOU`, SE Playbook, UI-Forge v3 catalogs, auto-detected UI specs)
  5. 3D/WebGL routing (`kimi` + `ui-forge` + `threejs-*`)
  6. Runtime quota failover + persistent `quota-cooldown.json` + failover-proof UI-Forge injection + cross-wave Collective Memory propagation (isolated temp workspace)
  7. Relative markdown link integrity across SKILL.md, README.md, and references/*.md

Zero external dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import json
import os
import py_compile
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, List, Tuple

SKILL_DIR = Path(__file__).resolve().parent.parent
DISPATCH = SKILL_DIR / "scripts" / "dispatch.py"
DEFAULT_CFG = SKILL_DIR / "config" / "agents.default.json"
SAMPLE_PLAN = SKILL_DIR / "examples" / "fullstack-feature-plan.json"


def run_dispatch(args: List[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(DISPATCH), "--cwd", str(cwd)] + args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


class Verifier:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0
        self.failures: List[str] = []

    def check(self, name: str, fn: Callable[[], None]) -> None:
        try:
            fn()
            self.passed += 1
            print(f"[PASS] {name}")
        except AssertionError as exc:
            self.failed += 1
            msg = f"{name}: {exc}"
            self.failures.append(msg)
            print(f"[FAIL] {msg}")
        except Exception as exc:  # noqa: BLE001
            self.failed += 1
            msg = f"{name}: unexpected {type(exc).__name__}: {exc}"
            self.failures.append(msg)
            print(f"[FAIL] {msg}")


def main() -> int:
    v = Verifier()

    # 1. Syntax compile
    def test_py_compile() -> None:
        py_compile.compile(str(DISPATCH), doraise=True)

    v.check("dispatch.py compiles cleanly (py_compile)", test_py_compile)

    # 2. Config schema & invariants
    def test_config_schema() -> None:
        cfg = json.loads(DEFAULT_CFG.read_text(encoding="utf-8"))
        assert cfg.get("version") == "3.0.0", f"Expected version 3.0.0, got {cfg.get('version')}"
        assert int(cfg.get("max_runtime_failovers", 0)) >= 5, "max_runtime_failovers should be >= 5"
        assert int(cfg.get("quota_cooldown_seconds", 0)) == 900, "quota_cooldown_seconds should be 900"
        agents = cfg.get("agents", {})
        assert len(agents) == 15, f"Expected 15 agents, got {len(agents)}"
        assert "continue" not in agents and "cn" not in agents, "Continue CLI (cn) must remain removed"

        tiers = {0: [], 1: [], 2: []}
        for aid, acfg in agents.items():
            t = int(acfg["tier"])
            assert t in tiers, f"Invalid tier {t} on {aid}"
            tiers[t].append(aid)
            for fb in acfg.get("fallback_agents", []):
                assert fb in agents, f"Unknown fallback '{fb}' in agent '{aid}'"
        assert len(tiers[0]) == 3, f"Expected 3 Tier-0 agents, got {tiers[0]}"
        assert len(tiers[1]) == 7, f"Expected 7 Tier-1 agents, got {tiers[1]}"
        assert len(tiers[2]) == 5, f"Expected 5 Tier-2 agents, got {tiers[2]}"

        assert "Nemotron 3 Ultra 550B" in agents["qwen"]["model_label"], "qwen model_label mismatch"
        assert "Muse Ember" in agents["cline"]["model_label"], "cline model_label mismatch"
        assert "Kimi 3.1 Pro" in agents["kimi"]["model_label"], "kimi model_label mismatch"
        assert "laguna-xs-2.1" in agents["hermes"]["model_label"], "hermes model_label mismatch"
        assert "~/.config/nvidia/agent.env" in agents["hermes"].get("env_files", []), "hermes env_files mismatch"
        assert "frontend" in agents["agy"].get("enforce_ui_forge_for_kinds", []), "agy must enforce ui-forge for frontend"
        assert "3d_web" in agents["kimi"].get("enforce_ui_forge_for_kinds", []), "kimi must enforce ui-forge for 3d_web"
        assert "3d_web" in agents["kimi"].get("enforce_threejs_for_kinds", []), "kimi must enforce threejs-* for 3d_web"

    v.check("config/agents.default.json v3.0 schema & 15-agent invariants", test_config_schema)

    # 3. Doctor JSON check
    def test_doctor() -> None:
        proc = run_dispatch(["doctor", "--json"], cwd=SKILL_DIR)
        assert proc.returncode == 0, f"doctor failed: {proc.stderr}"
        data = json.loads(proc.stdout)
        assert data["version"] == "3.0.0", f"doctor version mismatch: {data['version']}"
        tc = data["tier_counts"]
        assert tc["0"]["total"] == 3 and tc["1"]["total"] == 7 and tc["2"]["total"] == 5, f"unexpected tier counts: {tc}"
        ready_total = tc["0"]["ready"] + tc["1"]["ready"] + tc["2"]["ready"]
        assert ready_total >= 1, "Expected at least 1 ready CLI on host"
        assert data["ui_forge_found"] is True, "Expected ui-forge skill to be discovered"

    v.check("dispatch.py doctor --json reports 3-tier inventory & ui-forge", test_doctor)

    # 4. Upfront pre-assignment (`plan --json`)
    def test_plan_preassign() -> None:
        with tempfile.TemporaryDirectory(prefix="one-brain-plan-") as tmp:
            tmp_path = Path(tmp)
            out_plan = tmp_path / "assigned-plan.json"
            proc = run_dispatch(["plan", "--plan", str(SAMPLE_PLAN), "--out", str(out_plan), "--json"], cwd=tmp_path)
            assert proc.returncode == 0, f"plan failed: {proc.stderr}"
            data = json.loads(proc.stdout)
            roster = data["roster"]
            assert len(roster) == 7, f"Expected 7 tasks in roster, got {len(roster)}"
            tm = data["token_metrics"]
            assert tm["offloaded_from_tier0_pct"] > 50.0, f"Expected >50% offloaded from T0, got {tm}"
            by_id = {r["task_id"]: r for r in roster}
            assert by_id["frontend-dashboard"]["use_ui_forge"] is True, "frontend-dashboard must enforce ui-forge"
            assert by_id["arch-contract"]["use_ui_forge"] is False, "non-UI architecture task should not waste tokens on ui-forge"
            assert by_id["cross-model-audit"]["use_ui_forge"] is False, "non-UI audit task should not waste tokens on ui-forge"
            t2_agents = [
                by_id["backend-api-worker"]["agent"],
                by_id["api-tests-worker"]["agent"],
                by_id["api-docs-worker"]["agent"],
            ]
            assert len(set(t2_agents)) == 3, f"Expected 3 distinct Tier-2 workers via round-robin, got {t2_agents}"
            assert out_plan.is_file(), "Expected --out assigned-plan.json to be written"
            locked = json.loads(out_plan.read_text(encoding="utf-8"))
            assert all(t["agent"] not in {"auto", "tier1", "tier2"} for t in locked["tasks"]), "All tasks should be resolved in locked plan"

    v.check("dispatch.py plan pre-assigns tasks, round-robins Tier-2, computes token metrics", test_plan_preassign)

    # 5. Dry-run orchestrate + Collective Memory + UI-Forge v3 + SE Playbook injection
    def test_dry_run_collective_memory() -> None:
        with tempfile.TemporaryDirectory(prefix="one-brain-dry-") as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "design-contract.md").write_text("# Design Contract\n", encoding="utf-8")
            (tmp_path / "DESIGN.md").write_text("# Portable DESIGN.md\n", encoding="utf-8")
            proc = run_dispatch(
                ["orchestrate", "--plan", str(SAMPLE_PLAN), "--host", "agy", "--dry-run", "--json"],
                cwd=tmp_path,
            )
            assert proc.returncode == 0, f"dry-run failed: {proc.stderr}"
            summary = json.loads(proc.stdout)
            run_dir = tmp_path / ".one-brain" / "runs" / summary["run_id"]
            for fname in ("assigned-plan.json", "memory.json", "memory.md", "summary.json", "report.md"):
                assert (run_dir / fname).is_file(), f"Missing artifact {fname}"

            mem_md = (run_dir / "memory.md").read_text(encoding="utf-8")
            assert "Token Conservation" in mem_md, "memory.md missing Token Conservation header"
            assert "design-contract.md" in mem_md and "DESIGN.md" in mem_md, "memory.md missing auto-detected UI specs"

            # Verify every generated prompt has Collective Memory + <<< YOU + SE standards
            for r in summary["results"]:
                p_text = Path(r["prompt_file"]).read_text(encoding="utf-8")
                assert "[ONE-BRAIN WORKER CONTRACT]" in p_text, f"{r['task_id']} missing worker contract"
                assert "[COLLECTIVE ONE-BRAIN MEMORY]" in p_text, f"{r['task_id']} missing collective memory"
                assert "<<< YOU" in p_text, f"{r['task_id']} missing <<< YOU marker"
                assert "[SOFTWARE ENGINEERING STANDARDS]" in p_text, f"{r['task_id']} missing SE standards"

            # Verify UI prompt has full ui-forge v3 data
            ui_rec = next(r for r in summary["results"] if r["task_id"] == "frontend-dashboard")
            ui_prompt = Path(ui_rec["prompt_file"]).read_text(encoding="utf-8")
            for token in (
                "[MANDATORY UI-FORGE DIRECTIVE]",
                "sanzo-wada-348.json",
                "CR-01..24",
                "AI-01..20",
                "DS-01..04",
                "FX-01..36",
                "T-05",
                "anti-slop-preflight.mjs",
                "design-contract.md",
                "DESIGN.md",
            ):
                assert token in ui_prompt, f"UI worker prompt missing '{token}'"

    v.check("orchestrate --dry-run generates Collective Memory, <<< YOU, SE rules & UI-Forge v3 prompt", test_dry_run_collective_memory)

    # 6. 3D / WebGL Routing to Kimi 3.1 Pro + UI-Forge + Three.js
    def test_3d_routing() -> None:
        proc = run_dispatch(
            [
                "route",
                "--kind",
                "3d_web",
                "--prompt",
                "Build an Igloo-style 3D Three.js WebGL shader scene with custom GLSL",
                "--json",
            ],
            cwd=SKILL_DIR,
        )
        assert proc.returncode == 0, f"route 3d_web failed: {proc.stderr}"
        data = json.loads(proc.stdout)
        assert data["effective_agent"] == "kimi", f"Expected kimi for 3d_web, got {data['effective_agent']}"
        assert data["tier"] == 1, f"Expected Tier 1 for kimi, got {data['tier']}"
        assert data["use_ui_forge"] is True, "3D WebGL task must enforce ui-forge"
        assert data["use_threejs"] is True, "3D WebGL task must enforce threejs-*"

    v.check("3D/WebGL task routes to kimi (Kimi 3.1 Pro) with ui-forge + threejs-*", test_3d_routing)

    # 7. Runtime quota failover + persistent cooldown + failover-proof UI-Forge + cross-wave memory
    def test_runtime_failover_and_cooldown() -> None:
        with tempfile.TemporaryDirectory(prefix="one-brain-failover-") as tmp:
            tmp_path = Path(tmp)
            mock_bin = tmp_path / "mock-bin"
            mock_bin.mkdir()

            quota_cli = mock_bin / "mock-quota-cli"
            quota_cli.write_text(
                "#!/bin/sh\necho 'HTTP 429: quota exceeded for primary agent' >&2\nexit 1\n",
                encoding="utf-8",
            )
            quota_cli.chmod(quota_cli.stat().st_mode | stat.S_IXUSR)

            ok_cli = mock_bin / "mock-ok-cli"
            ok_cli.write_text(
                "#!/bin/sh\n"
                "echo 'MOCK_BACKUP_SUCCEEDED: implemented GlassHero component in src/ui/Hero.tsx'\n"
                "exit 0\n",
                encoding="utf-8",
            )
            ok_cli.chmod(ok_cli.stat().st_mode | stat.S_IXUSR)

            custom_cfg = {
                "version": "3.0.0",
                "max_depth": 1,
                "max_parallel_workers": 2,
                "default_timeout_seconds": 30,
                "max_runtime_failovers": 5,
                "quota_cooldown_seconds": 900,
                "ui_forge_skill_path": "~/.agents/skills/ui-forge/SKILL.md",
                "threejs_skills_dir": "~/.agents/skills",
                "tiers": {
                    "0": {"name": "Tier 0", "pool": ["primary_ui"]},
                    "1": {"name": "Tier 1", "pool": ["backup_ui"]},
                    "2": {"name": "Tier 2", "pool": []},
                },
                "agents": {
                    "primary_ui": {
                        "tier": 0,
                        "display_name": "Mock Primary UI",
                        "role": "Primary UI Builder",
                        "model_label": "Mock Primary",
                        "bin": str(quota_cli),
                        "read_args": ["{prompt}"],
                        "write_args": ["{prompt}"],
                        "output_format": "text",
                        "enforce_ui_forge": True,
                        "best_for": ["frontend", "ui"],
                        "fallback_agents": ["backup_ui"],
                    },
                    "backup_ui": {
                        "tier": 1,
                        "display_name": "Mock Backup Thinker",
                        "role": "Backup Reviewer & Builder",
                        "model_label": "Mock Backup",
                        "bin": str(ok_cli),
                        "read_args": ["{prompt}"],
                        "write_args": ["{prompt}"],
                        "output_format": "text",
                        "enforce_ui_forge": False,
                        "best_for": ["research", "review"],
                        "fallback_agents": [],
                    },
                },
                "routing_keywords": {
                    "primary_ui": ["ui", "frontend"],
                    "backup_ui": ["review", "audit"],
                },
            }
            cfg_path = tmp_path / "custom-agents.json"
            cfg_path.write_text(json.dumps(custom_cfg, indent=2), encoding="utf-8")

            plan = {
                "goal": "Verify failover, cooldown persistence, UI-Forge preservation, and cross-wave Collective Memory",
                "tasks": [
                    {
                        "id": "wave1-ui",
                        "agent": "primary_ui",
                        "kind": "frontend",
                        "mode": "write",
                        "file_scope": ["src/ui/"],
                        "prompt": "Build the hero dashboard UI component.",
                    },
                    {
                        "id": "wave2-review",
                        "agent": "backup_ui",
                        "kind": "review",
                        "mode": "read",
                        "depends_on": ["wave1-ui"],
                        "file_scope": ["src/ui/"],
                        "prompt": "Review the hero UI component created in Wave 1.",
                    },
                ],
            }
            plan_path = tmp_path / "plan.json"
            plan_path.write_text(json.dumps(plan, indent=2), encoding="utf-8")

            proc = run_dispatch(
                ["--config", str(cfg_path), "orchestrate", "--plan", str(plan_path), "--json"],
                cwd=tmp_path,
            )
            assert proc.returncode == 0, f"failover orchestrate failed: {proc.stderr}\n{proc.stdout}"
            summary = json.loads(proc.stdout)
            assert summary["status"] == "succeeded", f"Expected succeeded, got {summary['status']}"

            w1 = next(r for r in summary["results"] if r["task_id"] == "wave1-ui")
            w2 = next(r for r in summary["results"] if r["task_id"] == "wave2-review")
            assert w1["agent"] == "backup_ui", f"Expected failover to backup_ui, got {w1['agent']}"
            assert w1["attempts"] == 2, f"Expected 2 attempts on failover, got {w1['attempts']}"
            assert w1["use_ui_forge"] is True, "UI-Forge must remain enforced after failover"
            retry_prompt = Path(w1["prompt_file"]).read_text(encoding="utf-8")
            assert "[MANDATORY UI-FORGE DIRECTIVE]" in retry_prompt, "Backup UI prompt missing UI-Forge directive"

            # Verify cross-wave Collective Memory propagation into Wave 2
            w2_prompt = Path(w2["prompt_file"]).read_text(encoding="utf-8")
            assert "MOCK_BACKUP_SUCCEEDED" in w2_prompt, "Wave 2 prompt missing Wave 1 finding in Collective Memory"

            # Verify workspace mirror & quota-cooldown.json
            assert (tmp_path / ".one-brain" / "collective-memory.md").is_file(), "Missing workspace collective-memory.md mirror"
            cd_file = tmp_path / ".one-brain" / "quota-cooldown.json"
            assert cd_file.is_file(), "Missing persistent quota-cooldown.json"
            cd_data = json.loads(cd_file.read_text(encoding="utf-8"))
            assert "primary_ui" in cd_data.get("agents", {}), "primary_ui not recorded in quota-cooldown.json"

            # Subsequent plan skips primary_ui automatically
            p2 = run_dispatch(["--config", str(cfg_path), "plan", "--plan", str(plan_path), "--json"], cwd=tmp_path)
            assert p2.returncode == 0, f"plan with cooldown failed: {p2.stderr}"
            p2_data = json.loads(p2.stdout)
            assert "primary_ui" in p2_data["active_cooldowns"], "Cooldown not loaded on subsequent plan"
            w1_plan2 = next(r for r in p2_data["roster"] if r["task_id"] == "wave1-ui")
            assert w1_plan2["agent"] == "backup_ui", "Subsequent plan did not skip cooled-down primary_ui"

            # --ignore-cooldown overrides cooldown
            p3 = run_dispatch(
                ["--config", str(cfg_path), "plan", "--plan", str(plan_path), "--ignore-cooldown", "--json"],
                cwd=tmp_path,
            )
            p3_data = json.loads(p3.stdout)
            w1_plan3 = next(r for r in p3_data["roster"] if r["task_id"] == "wave1-ui")
            assert w1_plan3["agent"] == "primary_ui", "--ignore-cooldown did not restore primary_ui"

    v.check("runtime quota failover, cooldown persistence, failover-proof UI-Forge & cross-wave memory", test_runtime_failover_and_cooldown)

    # 8. Relative markdown links check
    def test_markdown_links() -> None:
        md_files = [SKILL_DIR / "SKILL.md", SKILL_DIR / "README.md"] + sorted((SKILL_DIR / "references").glob("*.md"))
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        broken: List[Tuple[str, str]] = []
        for md in md_files:
            assert md.is_file(), f"Missing markdown file: {md}"
            text = md.read_text(encoding="utf-8")
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#", "file://")):
                    continue
                clean = target.split("#", 1)[0].strip()
                if not clean:
                    continue
                resolved = (md.parent / clean).resolve()
                if not resolved.exists():
                    broken.append((str(md.relative_to(SKILL_DIR)), target))
        assert not broken, f"Broken relative markdown links: {broken}"

    v.check("all relative markdown links in SKILL.md, README.md & references/*.md resolve", test_markdown_links)

    print("=" * 68)
    print(f"One-Brain v3.0 Verification Summary: {v.passed} passed, {v.failed} failed")
    print("=" * 68)
    return 0 if v.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

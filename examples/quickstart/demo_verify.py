#!/usr/bin/env python3
"""
Demo Verify — 在本地项目中运行最小主链路验证。

这个脚本创建一个临时项目目录，填充最小产物，然后依次运行：
  1. preflight_check  (项目体检)
  2. workflow_guard   (状态机检查)
  3. freeze_numbers   (冻结数值)
  4. evidence_gate    (最终质量门禁)

Usage:
    python examples/quickstart/demo_verify.py
"""

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent  # math-gate root


def load_script(name, rel_path):
    """动态加载脚本模块"""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, str(ROOT / rel_path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def create_minimal_project(project_dir: Path):
    """构造一个最小但完整的项目目录，模拟完成到 S5 阶段"""
    write_json(
        project_dir / "planning" / "preflight_report.json",
        {"status": "PASS", "errors": [], "checks": {}},
    )
    write_json(project_dir / "planning" / "input_manifest.json", {"attachments": []})
    write_json(project_dir / "planning" / "workflow_memory.json", {"mode": "standard"})
    write_text(project_dir / "planning" / "problem_parse.md", "# Problem Parse\nQ1: optimize cost.\n")
    write_json(project_dir / "planning" / "problem_parse.json", {"questions": ["Q1"]})

    write_text(project_dir / "methods" / "Q1" / "q1_final_method.md", "# Final Method\nLinear programming.\n")
    write_text(project_dir / "code" / "Q1" / "q1_model.py", "SEED = 2026\nprint('model ran')\n")
    write_text(project_dir / "code" / "Q1" / "reviews" / "q1_review.md", "- [x] code is runnable — code/Q1/q1_model.py:1\n")

    # Experiment results
    round_dir = project_dir / "results" / "Q1" / "experiments" / "round1"
    write_json(round_dir / "metrics" / "metrics.json", {
        "objective": 12.5,
        "constraint_violation": 0.0,
    })
    write_text(round_dir / "tables" / "summary.csv", "score,count\n12.5,3\n")
    write_json(round_dir / "run_summary.json", {
        "exit_code": 0,
        "producing_script": "code/Q1/q1_model.py",
        "seed": 2026,
        "experiment_round": 1,
        "timestamp": "2026-06-16T00:00:00Z",
    })

    # Paper area
    write_text(project_dir / "results" / "Q1" / "reports" / "q1_solution_package.md", "# Solution\n")
    write_text(project_dir / "paper" / "final_paper_source.md", "# Paper\nResult: 12.5.\n")
    write_text(project_dir / "paper" / "final_paper.docx", "placeholder-docx")
    write_json(project_dir / "paper" / "format_check_report.json", {"status": "PASS"})
    write_json(project_dir / "paper" / "audits" / "consistency_audit.json", {"status": "PASS"})


def run_demo():
    print("=" * 60)
    print("math-gate 最小主链路验证")
    print("=" * 60)

    # ---------- Step 1: 构建临时项目 ----------
    project_dir = Path(tempfile.mkdtemp(prefix="mathdemo_"))
    print(f"\n[1/4] 构造模拟项目目录: {project_dir}")
    create_minimal_project(project_dir)

    original_cwd = Path.cwd()
    try:
        import os
        os.chdir(str(project_dir))

        # ---------- Step 2: workflow_guard (first pass - before freeze) ----------
        print("\n[2/5] 首次 workflow_guard --status（冻结前）")
        wg = load_script("workflow_guard", ".claude/skills/workflow-orchestrator/scripts/workflow_guard.py")
        wg.run_status()
        report = json.loads((project_dir / "planning" / "workflow_guard_report.json").read_text(encoding="utf-8"))
        # S0-S4 all pass; S5 fails because frozen_numbers.json not yet created
        assert report["current_step"] == "S5", f"冻结前预期 S5，实际 {report['current_step']}"
        assert report["recommended_skill"] == "result-builder"
        print(f"      当前阶段: S5 ({report['current_description']})")
        print(f"      [PASS] 正确识别: 先冻结数值，再做最终 QA")

        # ---------- Step 3: freeze_numbers ----------
        print("\n[3/5] freeze_numbers --qx Q1 --round 1")
        fz = load_script("freeze_numbers", ".claude/skills/result-builder/scripts/freeze_numbers.py")
        fz.run("Q1", 1)

        frozen = json.loads((project_dir / "results" / "Q1" / "frozen_numbers.json").read_text(encoding="utf-8"))
        objective = frozen["Q1"]["objective"]
        assert objective["value"] == 12.5
        assert objective["source_artifact"] == "results/Q1/experiments/round1/metrics/metrics.json"
        assert objective["run_summary"] == "results/Q1/experiments/round1/run_summary.json"
        assert objective["producing_script"] == "code/Q1/q1_model.py"
        assert len(objective["artifact_sha256"]) == 64
        count = len(frozen["Q1"])
        print(f"      [PASS] {count} 个数值已冻结，带完整 provenance")

        # ---------- Step 4: workflow_guard (second pass - after freeze) ----------
        print("\n[4/5] 二次 workflow_guard --status（冻结后）")
        wg.run_status()
        report2 = json.loads((project_dir / "planning" / "workflow_guard_report.json").read_text(encoding="utf-8"))
        # S5/S6/S7 now pass; S8 fails because final_qa_report not yet generated
        assert report2["current_step"] == "S8", f"冻结后预期 S8，实际 {report2['current_step']}"
        assert report2["recommended_skill"] == "quality-gatekeeper"
        print(f"      当前阶段: S8 ({report2['current_description']})")
        print(f"      [PASS] 冻结后自动推进到最终 QA 阶段")

        # ---------- Step 5: evidence_gate ----------
        print("\n[5/5] evidence_gate.py --official（通过验证）")
        eg = load_script("evidence_gate", ".claude/skills/quality-gatekeeper/scripts/evidence_gate.py")
        gate_ok = eg.run(official=True)
        assert gate_ok == 0, f"预期 QA PASS(0)，实际 {gate_ok}"

        qa = json.loads((project_dir / "paper" / "final_qa_report.json").read_text(encoding="utf-8"))
        assert qa["status"] == "PASS"
        print(f"      Evidence={qa['summary']['evidence_status']} Completeness={qa['summary']['completeness_status']} AntiFabrication={qa['summary']['anti_fabrication_status']}")
        print("      [PASS] 最终 QA 全部通过")

        # ---------- Verify: 篡改后应 FAIL ----------
        print("\n验证: 篡改 metrics.json 后 QA 应 FAIL")
        write_json(
            project_dir / "results" / "Q1" / "experiments" / "round1" / "metrics" / "metrics.json",
            {"objective": 99.0},
        )
        after_tamper = eg.run(official=True)
        assert after_tamper == 1
        qa2 = json.loads((project_dir / "paper" / "final_qa_report.json").read_text(encoding="utf-8"))
        assert qa2["status"] == "FAIL"
        tamper_issues = qa2["subchecks"]["evidence_gate"]["issues"]
        assert any(i["type"] == "artifact_hash_mismatch" for i in tamper_issues)
        print("      [PASS] 篡改被正确检测为 artifact_hash_mismatch")

        print("\n" + "=" * 60)
        print("ALL CHECKS PASSED")
        print("=" * 60)

    finally:
        os.chdir(str(original_cwd))
        # Cleanup temp dir
        import shutil
        shutil.rmtree(project_dir, ignore_errors=True)


if __name__ == "__main__":
    try:
        run_demo()
    except AssertionError as e:
        print(f"\n[FAIL] {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(2)

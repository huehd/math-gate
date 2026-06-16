#!/usr/bin/env python3
"""
Workflow Guard — 状态门检查器。
检查 S0-S8 前置产物，输出下一步建议。

Usage:
    python workflow_guard.py --status       # 查看整体状态
    python workflow_guard.py --step S2      # 检查特定阶段
    python workflow_guard.py --skill <name> # 检查 skill 前置条件
"""

import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path.cwd()
PLANNING_DIR = ROOT / "planning"

STAGE_ORDER = ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]
STAGE_REQUIREMENTS = {
    "S0": {"description": "环境就绪"},
    "S1": {"description": "题目已解析"},
    "S2": {"description": "方法已验证"},
    "S3": {"description": "建模代码已生成"},
    "S4": {"description": "代码审查已完成"},
    "S5": {"description": "结果已构建并冻结"},
    "S6": {"description": "论文与格式输出已完成"},
    "S7": {"description": "一致性审计已通过"},
    "S8": {"description": "最终质量门禁已通过"},
}

MODE_STAGES = {
    "light": STAGE_ORDER,
    "standard": STAGE_ORDER,
    "strict": STAGE_ORDER,
}

SKILL_STAGE_MAP = {
    "problem-analyzer": ["S0"],
    "method-engineer": ["S1"],
    "data-engineer": ["S1"],
    "code-generator": ["S2"],
    "code-reviewer": ["S3"],
    "result-builder": ["S4"],
    "figure-engineer": ["S5"],
    "paper-writer": ["S5"],
    "paper-formatter": ["S6"],
    "consistency-auditor": ["S6"],
    "quality-gatekeeper": ["S7"],
}


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def path_exists(path_str):
    return (ROOT / path_str).exists()


def glob_exists(pattern):
    return any(ROOT.glob(pattern))


def check_json_status(path_str, expected):
    path = ROOT / path_str
    data = load_json(path)
    if not data:
        return False
    return data.get("status") == expected


def detect_mode():
    memory_path = PLANNING_DIR / "workflow_memory.json"
    if memory_path.exists():
        memory = load_json(memory_path)
        if memory:
            return memory.get("mode", "standard")
    return "standard"


def has_validated_methods():
    if glob_exists("methods/Q*/q*_final_method.md"):
        return True
    return glob_exists("methods/Q*/q*_method_candidates.md")


def has_generated_code():
    return glob_exists("code/Q*/*.py") or glob_exists("code/Q*/*.m")


def has_code_reviews():
    return glob_exists("code/Q*/reviews/*_review.md")


def has_results(mode):
    has_solution_package = glob_exists("results/Q*/reports/*_solution_package.md")
    if mode == "light":
        return has_solution_package or glob_exists("results/Q*/q*_results.*")
    return has_solution_package and glob_exists("results/Q*/frozen_numbers.json")


def has_formatted_paper():
    return path_exists("paper/final_paper_source.md") and path_exists("paper/final_paper.docx") and path_exists("paper/format_check_report.json")


def evaluate_stage(stage_id, mode=None):
    mode = mode or detect_mode()
    results = []

    if stage_id == "S0":
        ok_preflight = path_exists("planning/preflight_report.json")
        results.append({
            "path": "planning/preflight_report.json",
            "status": "PASS" if ok_preflight else "FAIL",
            "message": "存在" if ok_preflight else "preflight_check.py 未运行",
        })
        ok_manifest = path_exists("planning/input_manifest.json")
        results.append({
            "path": "planning/input_manifest.json",
            "status": "PASS" if ok_manifest else "FAIL",
            "message": "存在" if ok_manifest else "附件清单未生成",
        })
        ok_status = check_json_status("planning/preflight_report.json", "PASS")
        results.append({
            "path": "planning/preflight_report.json:status",
            "status": "PASS" if ok_status else "FAIL",
            "message": "PASS" if ok_status else "status != PASS",
        })
    elif stage_id == "S1":
        for path_str, fail_msg in [
            ("planning/problem_parse.md", "problem-analyzer 未运行"),
            ("planning/problem_parse.json", "结构化解析缺失"),
        ]:
            ok = path_exists(path_str)
            results.append({
                "path": path_str,
                "status": "PASS" if ok else "FAIL",
                "message": "存在" if ok else fail_msg,
            })
    elif stage_id == "S2":
        ok = has_validated_methods()
        results.append({
            "path": "methods/Q*/q*_final_method.md",
            "status": "PASS" if ok else "FAIL",
            "message": "存在候选或最终方法文件" if ok else "methods/Q*/ 下未找到方法产物",
        })
    elif stage_id == "S3":
        ok = has_generated_code()
        results.append({
            "path": "code/Q*/*.{py,m}",
            "status": "PASS" if ok else "FAIL",
            "message": "存在模型代码" if ok else "code/Q*/ 下未找到生成代码",
        })
    elif stage_id == "S4":
        ok = has_code_reviews()
        results.append({
            "path": "code/Q*/reviews/*_review.md",
            "status": "PASS" if ok else "FAIL",
            "message": "存在代码审查报告" if ok else "缺少代码审查落盘结果",
        })
    elif stage_id == "S5":
        ok = has_results(mode)
        results.append({
            "path": "results/Q*/reports/*_solution_package.md",
            "status": "PASS" if ok else "FAIL",
            "message": "结果产物完整" if ok else "结果构建未完成或 frozen_numbers 缺失",
        })
    elif stage_id == "S6":
        ok = has_formatted_paper()
        for path_str, fail_msg in [
            ("paper/final_paper_source.md", "论文源稿未生成"),
            ("paper/final_paper.docx", "Word 文档未生成"),
            ("paper/format_check_report.json", "格式门禁未运行"),
        ]:
            exists = path_exists(path_str)
            results.append({
                "path": path_str,
                "status": "PASS" if exists else "FAIL",
                "message": "存在" if exists else fail_msg,
            })
        if ok:
            results.append({
                "path": "paper/format_check_report.json:status",
                "status": "PASS" if check_json_status("paper/format_check_report.json", "PASS") else "FAIL",
                "message": "PASS" if check_json_status("paper/format_check_report.json", "PASS") else "status != PASS",
            })
    elif stage_id == "S7":
        ok_report = path_exists("paper/audits/consistency_audit.json")
        ok_status = check_json_status("paper/audits/consistency_audit.json", "PASS")
        results.append({
            "path": "paper/audits/consistency_audit.json",
            "status": "PASS" if ok_report else "FAIL",
            "message": "存在" if ok_report else "一致性审计未运行",
        })
        results.append({
            "path": "paper/audits/consistency_audit.json:status",
            "status": "PASS" if ok_status else "FAIL",
            "message": "PASS" if ok_status else "status != PASS",
        })
    elif stage_id == "S8":
        ok_report = path_exists("paper/final_qa_report.json")
        ok_status = check_json_status("paper/final_qa_report.json", "PASS")
        results.append({
            "path": "paper/final_qa_report.json",
            "status": "PASS" if ok_report else "FAIL",
            "message": "存在" if ok_report else "最终质量门禁未运行",
        })
        results.append({
            "path": "paper/final_qa_report.json:status",
            "status": "PASS" if ok_status else "FAIL",
            "message": "PASS" if ok_status else "status != PASS",
        })

    all_pass = all(r["status"] == "PASS" for r in results)
    return all_pass, results


def determine_current_stage(mode=None):
    mode = mode or detect_mode()
    for sid in MODE_STAGES.get(mode, MODE_STAGES["standard"]):
        passed, _ = evaluate_stage(sid, mode)
        if not passed:
            return sid
    return STAGE_ORDER[-1]


def get_next_stage(current, mode):
    required = MODE_STAGES.get(mode, MODE_STAGES["standard"])
    try:
        idx = required.index(current)
    except ValueError:
        return None
    return required[idx + 1] if idx + 1 < len(required) else None


def get_recommendation(current_stage):
    if current_stage == "S0":
        return "workflow-orchestrator", "运行 preflight_check.py 并初始化项目目录"
    if current_stage == "S1":
        return "problem-analyzer", "解析赛题，生成 problem_parse 与分类文件"
    if current_stage == "S2":
        return "method-engineer", "补齐 methods/Qx/ 下的候选方案、PoC 与最终方法"
    if current_stage == "S3":
        return "code-generator", "按 Qx 生成模型代码并输出到 results/Qx/experiments/"
    if current_stage == "S4":
        return "code-reviewer", "补齐 code/Qx/reviews/ 下的审查报告"
    if current_stage == "S5":
        return "result-builder", "运行代码、产出 solution package，并在标准/严格模式冻结数字"
    if current_stage == "S6":
        if not path_exists("paper/final_paper_source.md"):
            return "paper-writer", "生成论文源稿并整理图表引用"
        return "paper-formatter", "生成 final_paper.docx 并通过格式门禁"
    if current_stage == "S7":
        return "consistency-auditor", "运行跨媒介一致性审计并修复 FAIL 项"
    if current_stage == "S8":
        return "quality-gatekeeper", "运行最终质量门禁，检查 evidence/completeness/anti-fabrication"
    return "", ""


def run_status():
    mode = detect_mode()
    current = determine_current_stage(mode)
    next_stage = get_next_stage(current, mode)
    recommended_skill, next_action = get_recommendation(current)

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "current_step": current,
        "current_description": STAGE_REQUIREMENTS[current]["description"],
        "next_step": next_stage,
        "recommended_skill": recommended_skill,
        "next_action": next_action,
        "stage_results": {},
    }

    for sid in MODE_STAGES.get(mode, MODE_STAGES["standard"]):
        passed, results = evaluate_stage(sid, mode)
        report["stage_results"][sid] = {
            "description": STAGE_REQUIREMENTS[sid]["description"],
            "status": "PASS" if passed else "FAIL",
            "details": results,
        }

    PLANNING_DIR.mkdir(parents=True, exist_ok=True)
    (PLANNING_DIR / "workflow_guard_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("Workflow Guard Report\n=====================")
    print(f"模式: {mode}  当前: {current} ({STAGE_REQUIREMENTS[current]['description']})")
    if recommended_skill:
        print(f"建议: {recommended_skill} → {next_action}")
    for sid in MODE_STAGES.get(mode, MODE_STAGES["standard"]):
        stage_report = report["stage_results"][sid]
        icon = "[PASS]" if stage_report["status"] == "PASS" else "[FAIL]"
        print(f"  {icon} {sid}: {stage_report['description']}")
        if stage_report["status"] == "FAIL":
            for detail in stage_report["details"]:
                if detail["status"] == "FAIL":
                    print(f"      → {detail['path']}: {detail['message']}")

    all_pass = all(
        report["stage_results"][sid]["status"] == "PASS"
        for sid in MODE_STAGES.get(mode, MODE_STAGES["standard"])
    )
    return 0 if all_pass else 1


def run_step(step_id):
    sid = step_id.upper()
    if sid not in STAGE_REQUIREMENTS:
        print(f"[FAIL] 未知阶段: {step_id}")
        return 1
    passed, results = evaluate_stage(sid)
    for result in results:
        icon = "[PASS]" if result["status"] == "PASS" else "[FAIL]"
        print(f"  {icon} {result['path']}: {result['message']}")
    print(f"\n{'[PASS]' if passed else '[FAIL]'} {sid} {'通过' if passed else '未通过'}")
    return 0 if passed else 1


def run_skill(skill_name):
    if skill_name not in SKILL_STAGE_MAP:
        print(f"[FAIL] 未知 Skill: {skill_name}")
        return 1
    mode = detect_mode()
    for sid in SKILL_STAGE_MAP[skill_name]:
        passed, _ = evaluate_stage(sid, mode)
        if not passed:
            print(f"[FAIL] 前置阶段 {sid} 未通过 → 无法运行 {skill_name}")
            return 1
    print(f"[PASS] 所有前置条件满足 → 可以运行 {skill_name}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: --status | --step S2 | --skill <name>")
        sys.exit(1)

    arg = sys.argv[1]
    if arg == "--status":
        sys.exit(run_status())
    if arg == "--step" and len(sys.argv) > 2:
        sys.exit(run_step(sys.argv[2]))
    if arg == "--skill" and len(sys.argv) > 2:
        sys.exit(run_skill(sys.argv[2]))

    print(f"[FAIL] 未知参数: {arg}")
    sys.exit(1)

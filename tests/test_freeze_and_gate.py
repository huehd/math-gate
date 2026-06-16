import json
import unittest

from tests.helpers import load_script_module, temporary_project_dir, write_json, write_text


class FreezeAndGateSmokeTest(unittest.TestCase):
    def create_minimal_project(self, project_dir):
        write_json(project_dir / "planning" / "workflow_memory.json", {"mode": "standard"})
        write_text(project_dir / "planning" / "problem_parse.md", "# parse")
        write_json(project_dir / "planning" / "problem_parse.json", {"questions": ["Q1"]})
        write_text(project_dir / "methods" / "Q1" / "q1_final_method.md", "# method")
        write_text(project_dir / "code" / "Q1" / "q1_model.py", "SEED = 2026\nresult = 12.5\n")
        write_text(project_dir / "code" / "Q1" / "reviews" / "q1_review.md", "- [x] review\n")
        write_json(project_dir / "results" / "Q1" / "experiments" / "round1" / "metrics" / "metrics.json", {"objective": 12.5})
        write_text(project_dir / "results" / "Q1" / "experiments" / "round1" / "tables" / "summary.csv", "score,count\n12.5,3\n")
        write_json(
            project_dir / "results" / "Q1" / "experiments" / "round1" / "run_summary.json",
            {"exit_code": 0, "producing_script": "code/Q1/q1_model.py"},
        )
        write_text(project_dir / "results" / "Q1" / "reports" / "q1_solution_package.md", "# solution\n")
        write_text(project_dir / "paper" / "final_paper_source.md", "# Paper\n\n结果见表。\n")
        write_text(project_dir / "paper" / "final_paper.docx", "fake-docx")
        write_json(project_dir / "paper" / "format_check_report.json", {"status": "PASS"})
        write_json(project_dir / "paper" / "audits" / "consistency_audit.json", {"status": "PASS"})

    def test_freeze_numbers_writes_provenance_fields(self):
        with temporary_project_dir() as project_dir:
            self.create_minimal_project(project_dir)
            freeze_module = load_script_module(
                "freeze_numbers_test_case_1",
                ".claude/skills/result-builder/scripts/freeze_numbers.py",
            )

            result = freeze_module.run("Q1", 1)
            self.assertIsNone(result)

            frozen = json.loads((project_dir / "results" / "Q1" / "frozen_numbers.json").read_text(encoding="utf-8"))
            objective = frozen["Q1"]["objective"]
            self.assertEqual(objective["source_artifact"], "results/Q1/experiments/round1/metrics/metrics.json")
            self.assertEqual(objective["run_summary"], "results/Q1/experiments/round1/run_summary.json")
            self.assertEqual(objective["producing_script"], "code/Q1/q1_model.py")
            self.assertTrue(objective["artifact_sha256"])

    def test_quality_gate_fails_when_source_artifact_changes_after_freeze(self):
        with temporary_project_dir() as project_dir:
            self.create_minimal_project(project_dir)
            freeze_module = load_script_module(
                "freeze_numbers_test_case_2",
                ".claude/skills/result-builder/scripts/freeze_numbers.py",
            )
            gate_module = load_script_module(
                "evidence_gate_test_case_2",
                ".claude/skills/quality-gatekeeper/scripts/evidence_gate.py",
            )

            freeze_module.run("Q1", 1)

            write_json(project_dir / "results" / "Q1" / "experiments" / "round1" / "metrics" / "metrics.json", {"objective": 99.0})

            exit_code = gate_module.run(official=True, qx_filter="Q1")
            self.assertEqual(exit_code, 1)

            final_report = json.loads((project_dir / "paper" / "final_qa_report.json").read_text(encoding="utf-8"))
            issues = final_report["subchecks"]["evidence_gate"]["issues"]
            self.assertTrue(any(issue["type"] == "artifact_hash_mismatch" for issue in issues))


if __name__ == "__main__":
    unittest.main()

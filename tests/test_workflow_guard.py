import unittest

from tests.helpers import load_script_module, temporary_project_dir, write_json, write_text


class WorkflowGuardSmokeTest(unittest.TestCase):
    def test_recommends_consistency_auditor_after_paper_and_format_complete(self):
        with temporary_project_dir() as project_dir:
            write_json(project_dir / "planning" / "preflight_report.json", {"status": "PASS"})
            write_json(project_dir / "planning" / "input_manifest.json", {"attachments": []})
            write_text(project_dir / "planning" / "problem_parse.md", "# parse")
            write_json(project_dir / "planning" / "problem_parse.json", {"questions": ["Q1"]})
            write_text(project_dir / "methods" / "Q1" / "q1_final_method.md", "# method")
            write_text(project_dir / "code" / "Q1" / "q1_model.py", "SEED = 2026\n")
            write_text(project_dir / "code" / "Q1" / "reviews" / "q1_review.md", "- [x] review\n")
            write_text(project_dir / "results" / "Q1" / "reports" / "q1_solution_package.md", "# solution\n")
            write_json(
                project_dir / "results" / "Q1" / "frozen_numbers.json",
                {
                    "Q1": {
                        "objective": {
                            "value": 1.0,
                            "source_artifact": "results/Q1/experiments/round1/metrics/metrics.json",
                            "source_kind": "metrics_json",
                            "artifact_sha256": "abc",
                            "run_summary": "results/Q1/experiments/round1/run_summary.json",
                            "producing_script": "code/Q1/q1_model.py",
                            "source_file": "code/Q1/q1_model.py",
                            "source_line": 1,
                            "experiment_round": 1,
                            "frozen_at": "2026-01-01T00:00:00+00:00",
                            "frozen_by_skill": "result-builder",
                        }
                    },
                    "frozen_at": "2026-01-01T00:00:00+00:00",
                },
            )
            write_text(project_dir / "paper" / "final_paper_source.md", "# paper\n")
            write_text(project_dir / "paper" / "final_paper.docx", "fake-docx")
            write_json(project_dir / "paper" / "format_check_report.json", {"status": "PASS"})

            workflow_guard = load_script_module(
                "workflow_guard_test",
                ".claude/skills/workflow-orchestrator/scripts/workflow_guard.py",
            )

            self.assertEqual(workflow_guard.determine_current_stage("standard"), "S7")
            self.assertEqual(
                workflow_guard.get_recommendation("S7"),
                ("consistency-auditor", "运行跨媒介一致性审计并修复 FAIL 项"),
            )


if __name__ == "__main__":
    unittest.main()

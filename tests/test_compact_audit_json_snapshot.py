import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "score_route.py"
SNAPSHOTS = {
    "weak_ai": (
        ROOT / "examples" / "weak-ai-student.json",
        ROOT / "tests" / "snapshots" / "weak-ai-student-compact-audit-json-lines.txt",
    ),
    "ai_pm": (
        ROOT / "examples" / "ai-pm-student.json",
        ROOT / "tests" / "snapshots" / "ai-pm-student-compact-audit-json-lines.txt",
    ),
    "backend_ai": (
        ROOT / "examples" / "backend-ai-student.json",
        ROOT / "tests" / "snapshots" / "backend-ai-student-compact-audit-json-lines.txt",
    ),
    "fall_behind": (
        ROOT / "assets" / "progress_update_template.json",
        ROOT / "tests" / "snapshots" / "fall-behind-compact-audit-json-lines.txt",
    ),
    "chinese_reroute": (
        ROOT / "examples" / "chinese-reroute-student.json",
        ROOT / "tests" / "snapshots" / "chinese-reroute-compact-audit-json-lines.txt",
    ),
}


def render_compact_audit_json(example: Path) -> dict:
    output = subprocess.check_output(
        [
            sys.executable,
            str(SCRIPT),
            "--input",
            str(example),
            "--format",
            "audit-json",
            "--audit-style",
            "compact",
        ],
        text=True,
    )
    return json.loads(output)


def compact_audit_summary_lines(payload: dict) -> list[str]:
    correction = payload["route_correction"]
    return [
        f"role={payload['target_role_key']}",
        f"minimum_path={' > '.join(row['skill'] for row in payload['minimum_path'])}",
        f"top_p1={' > '.join(row['skill'] for row in payload['top_p1_checks'])}",
        f"defer={' > '.join(row['skill'] for row in payload['defer_checks']) or 'none'}",
        f"behind={str(correction['behind']).lower()}",
        f"keep={' > '.join(correction['keep']) or 'none'}",
        f"cut={' > '.join(correction['cut']) or 'none'}",
        f"next_7_days={' | '.join(correction['next_7_days'])}",
        f"warnings={payload['counts']['warnings']}",
    ]


class CompactAuditJsonSnapshotTest(unittest.TestCase):
    def test_compact_audit_json_keeps_critical_route_contract(self):
        for name, (example, snapshot) in SNAPSHOTS.items():
            with self.subTest(snapshot=name):
                payload = render_compact_audit_json(example)
                expected = [
                    line
                    for line in snapshot.read_text(encoding="utf-8").splitlines()
                    if line.strip()
                ]
                self.assertEqual(compact_audit_summary_lines(payload), expected)

    def test_fall_behind_compact_audit_json_preserves_route_correction_actions(self):
        payload = render_compact_audit_json(SNAPSHOTS["fall_behind"][0])
        correction = payload["route_correction"]
        self.assertTrue(correction["behind"])
        self.assertEqual(
            correction["keep"],
            [
                "HuggingFace transformers",
                "One RAG project with evaluation",
                "Resume rewrite around proof",
                "Application system + outreach",
            ],
        )
        self.assertEqual(correction["cut"], ["CUDA fundamentals", "Deep theory proofs"])
        self.assertEqual(
            correction["next_7_days"],
            [
                "Freeze new courses; work only on the current project, resume bullets, and applications.",
                "Cut every P3/P4 item until one visible artifact is shipped.",
                "Reduce project scope before reducing README, evaluation, demo, or resume proof quality.",
            ],
        )

    def test_chinese_reroute_compact_audit_json_preserves_localized_correction(self):
        payload = render_compact_audit_json(SNAPSHOTS["chinese_reroute"][0])
        correction = payload["route_correction"]
        self.assertEqual(payload["target_role_key"], "llm_algorithm_intern")
        self.assertTrue(correction["behind"])
        self.assertEqual(correction["cut"], ["CUDA fundamentals", "Deep theory proofs"])
        self.assertEqual(payload["route_summary"]["available_weeks"], 2)
        self.assertFalse(payload["route_summary"]["capacity_ok"])
        self.assertGreaterEqual(payload["counts"]["warnings"], 1)


if __name__ == "__main__":
    unittest.main()

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "score_route.py"
SNAPSHOTS = {
    "weak_ai": (
        ROOT / "examples" / "weak-ai-student.json",
        ROOT / "tests" / "snapshots" / "weak-ai-student-critical-lines.txt",
    ),
    "ai_pm": (
        ROOT / "examples" / "ai-pm-student.json",
        ROOT / "tests" / "snapshots" / "ai-pm-student-critical-lines.txt",
    ),
    "backend_ai": (
        ROOT / "examples" / "backend-ai-student.json",
        ROOT / "tests" / "snapshots" / "backend-ai-student-critical-lines.txt",
    ),
    "fall_behind": (
        ROOT / "assets" / "progress_update_template.json",
        ROOT / "tests" / "snapshots" / "fall-behind-critical-lines.txt",
    ),
    "chinese_reroute": (
        ROOT / "examples" / "chinese-reroute-student.json",
        ROOT / "tests" / "snapshots" / "chinese-reroute-critical-lines.txt",
    ),
}


def render_markdown(example: Path) -> str:
    return subprocess.check_output(
        [sys.executable, str(SCRIPT), "--input", str(example), "--format", "markdown"],
        text=True,
    )


class MarkdownSnapshotTest(unittest.TestCase):
    def test_representative_markdown_keeps_critical_route_contract(self):
        for name, (example, snapshot) in SNAPSHOTS.items():
            with self.subTest(snapshot=name):
                output = render_markdown(example)
                missing = [
                    line
                    for line in snapshot.read_text(encoding="utf-8").splitlines()
                    if line.strip() and line not in output
                ]
                self.assertEqual(missing, [])

    def test_weak_ai_student_markdown_does_not_report_explicit_empty_projects_as_missing(self):
        output = render_markdown(SNAPSHOTS["weak_ai"][0])
        self.assertNotIn("Missing context that would improve accuracy: current_projects", output)

    def test_weak_ai_student_section_order_is_stable(self):
        sections = [
            "## 1. Current Diagnosis",
            "## 2. Skill Gap Radar",
            "## 3. High ROI Learning Sequence",
            "## 4. Minimum Internship Path",
            "## 5. Weekly Plan",
            "## 6. Avoid These Time Wasters",
            "## 7. Resume Project Suggestions",
            "## 8. Risk Warnings",
            "## 9. Weekly Adjustment Strategy",
        ]
        for name, (example, _) in SNAPSHOTS.items():
            with self.subTest(example=name):
                output = render_markdown(example)
                positions = [output.index(section) for section in sections]
                self.assertEqual(positions, sorted(positions))


if __name__ == "__main__":
    unittest.main()

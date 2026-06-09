import json
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from schema_subset import validate_schema_subset


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "score_route.py"
EXAMPLE = ROOT / "examples" / "weak-ai-student.json"
AI_PM_EXAMPLE = ROOT / "examples" / "ai-pm-student.json"
BACKEND_EXAMPLE = ROOT / "examples" / "backend-ai-student.json"
CHINESE_REROUTE_EXAMPLE = ROOT / "examples" / "chinese-reroute-student.json"
BEHIND_EXAMPLE = ROOT / "assets" / "progress_update_template.json"
AUDIT_SCHEMA = ROOT / "assets" / "audit_schema.json"
COMPACT_AUDIT_SCHEMA = ROOT / "assets" / "compact_audit_schema.json"
MODEL_HEALTH_SCHEMA = ROOT / "assets" / "model_health_schema.json"
PROGRESS_SIGNAL_MODEL = ROOT / "assets" / "progress_signal_model.json"
PROGRESS_PHRASE_MATRIX = ROOT / "assets" / "progress_phrase_matrix.json"
PROGRESS_UPDATE_CORPUS = ROOT / "assets" / "progress_update_corpus.json"
VALIDATION_SCHEMA = ROOT / "assets" / "validation_schema.json"
PROGRESS_ROUTE_WARNING = "progress update: route correction likely needed"
PROGRESS_CUDA_WARNING = "progress update: CUDA/GPU detour should be pruned unless the target role explicitly needs it"
PROGRESS_ROUTE_WARNING_CODE = "progress_update:route_correction"
PROGRESS_CUDA_WARNING_CODE = "progress_update:cuda_detour"


def score_route_env():
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def score_route_command(*args):
    return [sys.executable, str(SCRIPT), *(str(arg) for arg in args)]


def check_score_route(*args):
    return subprocess.check_output(
        score_route_command(*args),
        text=True,
        encoding="utf-8",
        env=score_route_env(),
    )


def run_score_route(*args):
    return subprocess.run(
        score_route_command(*args),
        text=True,
        encoding="utf-8",
        capture_output=True,
        env=score_route_env(),
    )


def run_json(example=EXAMPLE):
    output = check_score_route("--input", example, "--format", "json")
    return json.loads(output)


def run_json_profile(profile):
    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "profile.json"
        path.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
        return run_json(path)


def run_validate_profile(profile):
    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / "profile.json"
        path.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
        completed = run_score_route("--input", path, "--validate-only")
        return completed, json.loads(completed.stdout)


def run_validate_file(example=EXAMPLE):
    output = check_score_route("--input", example, "--validate-only")
    return json.loads(output)


def run_audit_json(example=EXAMPLE):
    output = check_score_route("--input", example, "--format", "audit-json")
    return json.loads(output)


def run_compact_audit_markdown(example=EXAMPLE):
    return check_score_route("--input", example, "--format", "audit", "--audit-style", "compact")


def run_compact_audit_json(example=EXAMPLE):
    output = check_score_route("--input", example, "--format", "audit-json", "--audit-style", "compact")
    return json.loads(output)


def run_model_health_json():
    output = check_score_route("--format", "model-audit-json")
    return json.loads(output)


def load_score_route_module():
    spec = importlib.util.spec_from_file_location("score_route_test_module", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["score_route_test_module"] = module
    spec.loader.exec_module(module)
    return module


def phrase_matrix_taxonomy():
    return {
        "languages": ["en", "zh"],
        "signal_families": ["behind", "behind_and_cuda", "clean", "cuda_detour"],
    }


def phrase_matrix_coverage_targets():
    return {
        "languages": [
            {"value": "en", "minimum_phrases": 2},
            {"value": "zh", "minimum_phrases": 2},
        ],
        "signal_families": [
            {"value": "behind", "minimum_phrases": 2},
            {"value": "behind_and_cuda", "minimum_phrases": 2},
            {"value": "clean", "minimum_phrases": 2},
            {"value": "cuda_detour", "minimum_phrases": 2},
        ],
    }


class ScoreRouteTest(unittest.TestCase):
    def test_pytorch_is_prioritized_for_llm_intern(self):
        result = run_json()
        table = {row["skill"]: row for row in result["roi_table"]}
        self.assertIn(table["PyTorch fundamentals"]["priority"], {"P1", "P2"})
        self.assertIn(table["HuggingFace transformers"]["priority"], {"P1", "P2"})

    def test_cuda_is_deferred_for_weak_resume_llm_profile(self):
        result = run_json()
        table = {row["skill"]: row for row in result["roi_table"]}
        self.assertEqual(table["CUDA fundamentals"]["priority"], "P4")

    def test_minimum_path_contains_resume_or_project_proof(self):
        result = run_json()
        route_names = {row["skill"] for row in result["minimum_offer_path"]}
        self.assertIn("One RAG project with evaluation", route_names)
        self.assertIn("Resume rewrite around proof", route_names)

    def test_markdown_output_has_required_baseline_sections(self):
        output = check_score_route("--input", EXAMPLE, "--format", "markdown")
        required_sections = [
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
        for section in required_sections:
            with self.subTest(section=section):
                self.assertIn(section, output)

    def test_markdown_output_can_render_chinese_version(self):
        output = check_score_route("--input", EXAMPLE, "--format", "markdown", "--language", "zh")
        required_sections = [
            "# SkillGap Navigator \u4e2d\u6587\u8def\u7ebf",
            "## 1. \u5f53\u524d\u8bca\u65ad",
            "## 2. \u6280\u80fd\u5dee\u8ddd\u96f7\u8fbe",
            "## 3. \u9ad8 ROI \u5b66\u4e60\u987a\u5e8f",
            "## 4. \u6700\u77ed\u5b9e\u4e60\u8def\u5f84",
            "## 5. \u6bcf\u5468\u8ba1\u5212",
            "## 6. \u5148\u522b\u6d6a\u8d39\u65f6\u95f4\u5728\u8fd9\u4e9b\u4e8b\u4e0a",
            "## 7. \u7b80\u5386\u9879\u76ee\u5efa\u8bae",
            "## 8. \u98ce\u9669\u63d0\u9192",
            "## 9. \u6bcf\u5468\u8c03\u6574\u7b56\u7565",
            "| \u7c7b\u522b | \u6280\u80fd | \u5c0f\u65f6 | ROI | \u4f18\u5148\u7ea7 | \u8bc1\u636e |",
            "\u4e00\u4e2a\u5e26\u8bc4\u4f30\u7684 RAG \u9879\u76ee",
        ]
        for section in required_sections:
            with self.subTest(section=section):
                self.assertIn(section, output)
        self.assertNotIn("## 1. Current Diagnosis", output)

    def test_audit_output_explains_priority_evidence(self):
        output = check_score_route("--input", EXAMPLE, "--format", "audit")
        expected = [
            "# SkillGap Navigator Audit",
            "## Minimum Path Evidence",
            "## P1 Decision Audit",
            "## Defer Decision Audit",
            "One RAG project with evaluation",
            "project_proof",
            "CUDA fundamentals",
            "opportunity_cost",
        ]
        for item in expected:
            with self.subTest(item=item):
                self.assertIn(item, output)

    def test_compact_audit_output_is_available(self):
        output = run_compact_audit_markdown()
        self.assertIn("# SkillGap Navigator Compact Audit", output)
        self.assertIn("refs=llm_application, project_proof, resume_screening", output)
        self.assertIn("## Defer Checks", output)
        self.assertNotIn("| Evidence rationale |", output)

    def test_model_audit_output_summarizes_route_model_health(self):
        output = check_score_route("--format", "model-audit")
        expected = [
            "# SkillGap Navigator Route Model Health",
            "- Validation status: pass.",
            "- Roles: 6.",
            "- Skills: 18.",
            "- Evidence sources: 15.",
            "- Health gate failures: 0.",
            "## Role Seed Coverage",
            "| ai_product_manager | 5 | application, interview, project, screening | 7 | yes | yes | yes |",
            "## Deferred Skills",
            "CUDA fundamentals",
            "## Progress Signal Model",
            "- Validation status: pass.",
            "- Behind markers: 41.",
            "- CUDA/GPU markers: 3.",
            "- Chinese negation prefixes: 6.",
            "- Marker groups: 7.",
            "- Marker examples: 7.",
            "- False-positive markers: 5.",
            "- False-positive suffix patterns: 9.",
            r"false-positive:behind (1): \s+the\s+scenes\b",
            r"false-positive:cuda (2): \s+(?:(?:was|were|is|are)\s+(?:not|never)|(?:wasn|weren|isn|aren)'t|not|never)\s+(?:studied|used|learned|reviewed|practiced|touched|explored|prioritized|worked\s+on)\b, \s*(?:也|还|都)?(?:没有|没|不再|不)(?:看|学|学习|研究|折腾|碰|用|使用|练习|优先)",
            r"false-positive:gpu (2): \s+(?:(?:was|were|is|are)\s+(?:not|never)|(?:wasn|weren|isn|aren)'t|not|never)\s+(?:studied|used|learned|reviewed|practiced|touched|explored|prioritized|worked\s+on)\b, \s*(?:也|还|都)?(?:没有|没|不再|不)(?:看|学|学习|研究|折腾|碰|用|使用|练习|优先)",
            r"false-positive:no time (3): \s+(?:was\s+)?wasted\b, \s+to\s+waste\b, \s+lost\b",
            "false-positive:\u663e\u5361 (1): (?:\u4e5f|\u8fd8|\u90fd)?(?:\u6ca1|\u6ca1\u6709|\u4e0d\u518d|\u4e0d)(?:\u770b|\u5b66|\u7814\u7a76|\u6298\u817e|\u78b0|\u7528)",
            "- Marker languages: en=22, zh=28.",
            "- Marker intents: compute_detour=3, negation_prefix=6, progress_status=34, time_pressure=7.",
            "- Marker risks: 5.",
            "- Marker overlaps: 2.",
            "- Distribution warnings: 0.",
            "behind_markers:behind [substring_of_another_marker]",
            "behind_markers:late [short_ascii_single_token]",
            "behind_markers:out of time [substring_of_another_marker]",
            "cuda_markers:cuda [short_ascii_single_token]",
            "cuda_markers:gpu [short_ascii_single_token]",
            "overlap:\u6ca1+\u65f6\u95f4\u4e0d\u591f -> behind_markers:\u6ca1\u65f6\u95f4 at 0 [chinese_negation_prefix_creates_marker]",
            "overlap:\u5e76\u6ca1+\u65f6\u95f4\u4e0d\u591f -> behind_markers:\u6ca1\u65f6\u95f4 at 1 [chinese_negation_prefix_creates_marker]",
            "## Progress Phrase Matrix",
            "- Validation status: pass.",
            "- Matrix cases: 7.",
            "- Matrix phrases: 21.",
            "- Rendered phrases: 21.",
            "- Taxonomy languages: en, zh.",
            "- Taxonomy signal families: behind, behind_and_cuda, clean, cuda_detour.",
            "- Languages: en=9, zh=12.",
            "- Signal families: behind=6, behind_and_cuda=2, clean=9, cuda_detour=4.",
            "- Coverage targets: 6.",
            "- Coverage gaps: 0.",
            "- Distribution warnings: 0.",
            "- Rendered signal mismatches: 0.",
            "en_clean_false_positive_phrases: clean; language=en; family=clean; phrases=4",
            "zh_clean_false_positive_phrases: clean; language=zh; family=clean; phrases=5",
            "mixed_true_behind_and_cuda_phrases: behind, cuda_detour; language=zh; family=behind_and_cuda; phrases=2",
            "## Progress Update Corpus",
            "- Corpus cases: 13.",
            "- Behind cases: 4.",
            "- CUDA/GPU detour cases: 4.",
            "- Clean cases: 7.",
            "- Warning codes: progress_update:cuda_detour=4, progress_update:route_correction=4.",
            "- Languages: en=7, zh=6.",
            "- Case types: boundary_suffix_clean=1, clean_false_positive=1, false_positive_with_multi_signal=2, false_positive_with_true_positive=1, marker_before_negation_clean=3, negated_clean=2, negation_with_cuda_detour=2, negation_with_true_positive=1.",
            "- Signal families: behind=2, behind_and_cuda=2, clean=7, cuda_detour=2.",
            "- Distribution warnings: 0.",
            "idioms_then_unfinished_and_time_pressure: behind; language=en; type=false_positive_with_true_positive; family=behind",
            "all_clear_with_false_positive_idioms: clean; language=en; type=clean_false_positive; family=clean",
            "zh_negated_status_clean: clean; language=zh; type=negated_clean; family=clean",
            "zh_negated_behind_with_gpu_detour: cuda_detour; language=zh; type=negation_with_cuda_detour; family=cuda_detour",
            "zh_false_positive_then_real_behind_and_gpu: behind, cuda_detour; language=zh; type=false_positive_with_multi_signal; family=behind_and_cuda",
            "english_negated_clean_with_boundary_terms: clean; language=en; type=negated_clean; family=clean",
            "english_marker_before_negation_clean: clean; language=en; type=marker_before_negation_clean; family=clean",
            "zh_marker_before_negation_clean: clean; language=zh; type=marker_before_negation_clean; family=clean",
            "zh_mixed_script_cuda_negation_clean: clean; language=zh; type=marker_before_negation_clean; family=clean",
            "## Progress Taxonomy Alignment",
            "- Validation status: pass.",
            "- Alignment gaps: 0.",
            "- Phrase languages: en, zh.",
            "- Corpus languages: en, zh.",
            "- Missing corpus languages: none.",
            "- Extra corpus languages: none.",
            "- Phrase signal families: behind, behind_and_cuda, clean, cuda_detour.",
            "- Corpus signal families: behind, behind_and_cuda, clean, cuda_detour.",
            "- Missing corpus signal families: none.",
            "- Extra corpus signal families: none.",
        ]
        for item in expected:
            with self.subTest(item=item):
                self.assertIn(item, output)

    def test_model_audit_json_output_is_structured(self):
        result = run_model_health_json()
        self.assertEqual(result["model_health_schema_version"], 1)
        self.assertEqual(result["validation_status"], "pass")
        self.assertEqual(result["validation_errors"], [])
        self.assertEqual(result["health_gate_failures"], [])
        self.assertEqual(result["counts"]["roles"], 6)
        self.assertEqual(result["counts"]["skills"], 18)
        self.assertEqual(result["stage_counts"]["defer"], 2)
        ai_pm = {row["role"]: row for row in result["role_seed_coverage"]}["ai_product_manager"]
        self.assertTrue(ai_pm["has_screening"])
        self.assertTrue(ai_pm["has_proof"])
        self.assertTrue(ai_pm["has_application"])
        self.assertGreaterEqual(ai_pm["evidence_ref_count"], 5)
        deferred = {row["skill"]: row for row in result["deferred_skills"]}
        self.assertIn("CUDA fundamentals", deferred)
        self.assertLessEqual(deferred["CUDA fundamentals"]["max_role_relevance"], 3)
        progress_health = result["progress_signal_health"]
        self.assertEqual(progress_health["schema_version"], 1)
        self.assertEqual(progress_health["validation_status"], "pass")
        self.assertEqual(progress_health["behind_marker_count"], 41)
        self.assertEqual(progress_health["cuda_marker_count"], 3)
        self.assertEqual(progress_health["chinese_negation_prefix_count"], 6)
        self.assertEqual(progress_health["marker_group_count"], 7)
        self.assertEqual(progress_health["marker_example_count"], 7)
        self.assertEqual(progress_health["false_positive_marker_count"], 5)
        self.assertEqual(progress_health["false_positive_pattern_count"], 9)
        false_positive_filters = {row["marker"]: row for row in progress_health["false_positive_filters"]}
        self.assertEqual(sorted(false_positive_filters), ["behind", "cuda", "gpu", "no time", "\u663e\u5361"])
        self.assertEqual(false_positive_filters["behind"]["pattern_count"], 1)
        self.assertEqual(false_positive_filters["behind"]["patterns"], [r"\s+the\s+scenes\b"])
        english_marker_before_negation_pattern = (
            r"\s+(?:(?:was|were|is|are)\s+(?:not|never)|(?:wasn|weren|isn|aren)'t|not|never)\s+(?:studied|used|learned|reviewed|practiced|touched|explored|prioritized|worked\s+on)\b"
        )
        mixed_script_chinese_negation_pattern = (
            r"\s*(?:也|还|都)?(?:没有|没|不再|不)(?:看|学|学习|研究|折腾|碰|用|使用|练习|优先)"
        )
        self.assertEqual(false_positive_filters["cuda"]["pattern_count"], 2)
        self.assertEqual(
            false_positive_filters["cuda"]["patterns"],
            [english_marker_before_negation_pattern, mixed_script_chinese_negation_pattern],
        )
        self.assertEqual(false_positive_filters["gpu"]["pattern_count"], 2)
        self.assertEqual(
            false_positive_filters["gpu"]["patterns"],
            [english_marker_before_negation_pattern, mixed_script_chinese_negation_pattern],
        )
        self.assertEqual(false_positive_filters["no time"]["pattern_count"], 3)
        self.assertEqual(
            false_positive_filters["no time"]["patterns"],
            [r"\s+(?:was\s+)?wasted\b", r"\s+to\s+waste\b", r"\s+lost\b"],
        )
        self.assertEqual(false_positive_filters["\u663e\u5361"]["pattern_count"], 1)
        self.assertEqual(
            false_positive_filters["\u663e\u5361"]["patterns"],
            [
                "(?:\u4e5f|\u8fd8|\u90fd)?(?:\u6ca1|\u6ca1\u6709|\u4e0d\u518d|\u4e0d)(?:\u770b|\u5b66|\u7814\u7a76|\u6298\u817e|\u78b0|\u7528)"
            ],
        )
        self.assertEqual(progress_health["marker_language_counts"], {"en": 22, "zh": 28})
        self.assertEqual(
            progress_health["marker_intent_counts"],
            {"compute_detour": 3, "negation_prefix": 6, "progress_status": 34, "time_pressure": 7},
        )
        self.assertEqual(progress_health["marker_risk_count"], 5)
        risk_by_marker = {row["marker"]: row for row in progress_health["marker_risks"]}
        self.assertEqual(risk_by_marker["behind"]["risk_codes"], ["substring_of_another_marker"])
        self.assertEqual(risk_by_marker["late"]["risk_codes"], ["short_ascii_single_token"])
        self.assertEqual(risk_by_marker["out of time"]["risk_codes"], ["substring_of_another_marker"])
        self.assertEqual(risk_by_marker["cuda"]["risk_codes"], ["short_ascii_single_token"])
        self.assertEqual(risk_by_marker["gpu"]["risk_codes"], ["short_ascii_single_token"])
        self.assertEqual(progress_health["marker_overlap_count"], 2)
        overlaps_by_sample = {row["sample"]: row for row in progress_health["marker_overlaps"]}
        self.assertEqual(
            sorted(overlaps_by_sample),
            ["\u5e76\u6ca1\u65f6\u95f4\u4e0d\u591f", "\u6ca1\u65f6\u95f4\u4e0d\u591f"],
        )
        self.assertEqual(overlaps_by_sample["\u6ca1\u65f6\u95f4\u4e0d\u591f"]["negation_prefix"], "\u6ca1")
        self.assertEqual(
            overlaps_by_sample["\u6ca1\u65f6\u95f4\u4e0d\u591f"]["negated_marker"],
            "\u65f6\u95f4\u4e0d\u591f",
        )
        self.assertEqual(overlaps_by_sample["\u6ca1\u65f6\u95f4\u4e0d\u591f"]["overlap_marker"], "\u6ca1\u65f6\u95f4")
        self.assertEqual(overlaps_by_sample["\u6ca1\u65f6\u95f4\u4e0d\u591f"]["overlap_start"], 0)
        self.assertEqual(overlaps_by_sample["\u5e76\u6ca1\u65f6\u95f4\u4e0d\u591f"]["overlap_start"], 1)
        self.assertEqual(
            overlaps_by_sample["\u5e76\u6ca1\u65f6\u95f4\u4e0d\u591f"]["risk_code"],
            "chinese_negation_prefix_creates_marker",
        )
        self.assertEqual(progress_health["distribution_warning_count"], 0)
        self.assertEqual(progress_health["distribution_warnings"], [])
        self.assertTrue(progress_health["has_english_negation_pattern"])
        self.assertTrue(progress_health["has_chinese_negation_pattern"])
        phrase_health = result["progress_phrase_matrix_health"]
        self.assertEqual(phrase_health["schema_version"], 1)
        self.assertEqual(phrase_health["validation_status"], "pass")
        self.assertEqual(phrase_health["validation_errors"], [])
        self.assertEqual(phrase_health["case_count"], 7)
        self.assertEqual(phrase_health["phrase_count"], 21)
        self.assertEqual(phrase_health["rendered_phrase_count"], 21)
        self.assertEqual(phrase_health["taxonomy_language_count"], 2)
        self.assertEqual(phrase_health["taxonomy_languages"], ["en", "zh"])
        self.assertEqual(phrase_health["taxonomy_signal_family_count"], 4)
        self.assertEqual(
            phrase_health["taxonomy_signal_families"],
            ["behind", "behind_and_cuda", "clean", "cuda_detour"],
        )
        self.assertEqual(phrase_health["language_counts"], {"en": 9, "zh": 12})
        self.assertEqual(
            phrase_health["signal_family_counts"],
            {"behind": 6, "behind_and_cuda": 2, "clean": 9, "cuda_detour": 4},
        )
        self.assertEqual(phrase_health["coverage_target_count"], 6)
        self.assertEqual(phrase_health["coverage_gap_count"], 0)
        self.assertEqual(phrase_health["coverage_gaps"], [])
        coverage_targets = {(row["dimension"], row["value"]): row for row in phrase_health["coverage_targets"]}
        self.assertEqual(
            sorted(coverage_targets),
            [
                ("language", "en"),
                ("language", "zh"),
                ("signal_family", "behind"),
                ("signal_family", "behind_and_cuda"),
                ("signal_family", "clean"),
                ("signal_family", "cuda_detour"),
            ],
        )
        self.assertEqual(coverage_targets[("language", "en")]["count"], 9)
        self.assertEqual(coverage_targets[("language", "en")]["minimum"], 2)
        self.assertEqual(coverage_targets[("language", "en")]["status"], "pass")
        self.assertEqual(coverage_targets[("signal_family", "behind_and_cuda")]["count"], 2)
        self.assertEqual(coverage_targets[("signal_family", "behind_and_cuda")]["missing_count"], 0)
        self.assertEqual(phrase_health["distribution_warning_count"], 0)
        self.assertEqual(phrase_health["distribution_warnings"], [])
        self.assertEqual(phrase_health["rendered_signal_mismatch_count"], 0)
        self.assertEqual(phrase_health["rendered_signal_mismatches"], [])
        phrase_rows = {row["name"]: row for row in phrase_health["case_rows"]}
        self.assertEqual(len(phrase_rows), 7)
        self.assertEqual(phrase_rows["en_clean_false_positive_phrases"]["phrase_count"], 4)
        self.assertFalse(phrase_rows["en_clean_false_positive_phrases"]["behind"])
        self.assertFalse(phrase_rows["en_clean_false_positive_phrases"]["cuda_detour"])
        self.assertEqual(phrase_rows["zh_clean_false_positive_phrases"]["phrase_count"], 5)
        self.assertFalse(phrase_rows["zh_clean_false_positive_phrases"]["behind"])
        self.assertFalse(phrase_rows["zh_clean_false_positive_phrases"]["cuda_detour"])
        self.assertTrue(phrase_rows["mixed_true_behind_and_cuda_phrases"]["behind"])
        self.assertTrue(phrase_rows["mixed_true_behind_and_cuda_phrases"]["cuda_detour"])
        corpus_health = result["progress_update_corpus_health"]
        self.assertEqual(corpus_health["schema_version"], 1)
        self.assertEqual(corpus_health["validation_status"], "pass")
        self.assertEqual(corpus_health["validation_errors"], [])
        self.assertEqual(corpus_health["case_count"], 13)
        self.assertEqual(corpus_health["behind_case_count"], 4)
        self.assertEqual(corpus_health["cuda_detour_case_count"], 4)
        self.assertEqual(corpus_health["clean_case_count"], 7)
        self.assertEqual(
            corpus_health["warning_code_counts"],
            {"progress_update:cuda_detour": 4, "progress_update:route_correction": 4},
        )
        self.assertEqual(corpus_health["language_counts"], {"en": 7, "zh": 6})
        self.assertEqual(
            corpus_health["case_type_counts"],
            {
                "boundary_suffix_clean": 1,
                "clean_false_positive": 1,
                "false_positive_with_multi_signal": 2,
                "false_positive_with_true_positive": 1,
                "marker_before_negation_clean": 3,
                "negated_clean": 2,
                "negation_with_cuda_detour": 2,
                "negation_with_true_positive": 1,
            },
        )
        self.assertEqual(
            corpus_health["signal_family_counts"],
            {"behind": 2, "behind_and_cuda": 2, "clean": 7, "cuda_detour": 2},
        )
        self.assertEqual(corpus_health["distribution_warning_count"], 0)
        self.assertEqual(corpus_health["distribution_warnings"], [])
        case_rows = {row["name"]: row for row in corpus_health["case_rows"]}
        self.assertEqual(len(case_rows), 13)
        self.assertTrue(case_rows["idioms_then_unfinished_and_time_pressure"]["behind"])
        self.assertEqual(case_rows["idioms_then_unfinished_and_time_pressure"]["language"], "en")
        self.assertEqual(
            case_rows["idioms_then_unfinished_and_time_pressure"]["case_type"],
            "false_positive_with_true_positive",
        )
        self.assertEqual(case_rows["idioms_then_unfinished_and_time_pressure"]["signal_family"], "behind")
        self.assertFalse(case_rows["all_clear_with_false_positive_idioms"]["behind"])
        self.assertFalse(case_rows["all_clear_with_false_positive_idioms"]["cuda_detour"])
        self.assertFalse(case_rows["zh_negated_status_clean"]["behind"])
        self.assertFalse(case_rows["zh_negated_status_clean"]["cuda_detour"])
        self.assertFalse(case_rows["zh_negated_behind_with_gpu_detour"]["behind"])
        self.assertTrue(case_rows["zh_negated_behind_with_gpu_detour"]["cuda_detour"])
        self.assertTrue(case_rows["zh_false_positive_then_real_behind_and_gpu"]["behind"])
        self.assertTrue(case_rows["zh_false_positive_then_real_behind_and_gpu"]["cuda_detour"])
        self.assertFalse(case_rows["english_negated_clean_with_boundary_terms"]["behind"])
        self.assertFalse(case_rows["english_negated_clean_with_boundary_terms"]["cuda_detour"])
        self.assertFalse(case_rows["english_marker_before_negation_clean"]["behind"])
        self.assertFalse(case_rows["english_marker_before_negation_clean"]["cuda_detour"])
        self.assertFalse(case_rows["zh_marker_before_negation_clean"]["behind"])
        self.assertFalse(case_rows["zh_marker_before_negation_clean"]["cuda_detour"])
        self.assertFalse(case_rows["zh_mixed_script_cuda_negation_clean"]["behind"])
        self.assertFalse(case_rows["zh_mixed_script_cuda_negation_clean"]["cuda_detour"])
        alignment_health = result["progress_taxonomy_alignment_health"]
        self.assertEqual(alignment_health["validation_status"], "pass")
        self.assertEqual(alignment_health["validation_errors"], [])
        self.assertEqual(alignment_health["alignment_gap_count"], 0)
        self.assertEqual(alignment_health["phrase_language_count"], 2)
        self.assertEqual(alignment_health["phrase_languages"], ["en", "zh"])
        self.assertEqual(alignment_health["corpus_language_count"], 2)
        self.assertEqual(alignment_health["corpus_languages"], ["en", "zh"])
        self.assertEqual(alignment_health["missing_corpus_languages"], [])
        self.assertEqual(alignment_health["extra_corpus_languages"], [])
        self.assertEqual(alignment_health["phrase_signal_family_count"], 4)
        self.assertEqual(
            alignment_health["phrase_signal_families"],
            ["behind", "behind_and_cuda", "clean", "cuda_detour"],
        )
        self.assertEqual(alignment_health["corpus_signal_family_count"], 4)
        self.assertEqual(
            alignment_health["corpus_signal_families"],
            ["behind", "behind_and_cuda", "clean", "cuda_detour"],
        )
        self.assertEqual(alignment_health["missing_corpus_signal_families"], [])
        self.assertEqual(alignment_health["extra_corpus_signal_families"], [])

    def test_model_audit_json_counts_match_detail_rows(self):
        result = run_model_health_json()
        progress_model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
        counts = result["counts"]
        self.assertEqual(result["health_gate_failures"], [])
        self.assertEqual(result["validation_errors"], [])
        self.assertEqual(counts["roles"], len(result["role_seed_coverage"]))
        self.assertEqual(counts["skills"], sum(result["stage_counts"].values()))
        self.assertEqual(counts["evidence_sources"], sum(result["evidence_source_type_counts"].values()))
        self.assertEqual(counts["evidence_metadata_records"], counts["evidence_sources"])
        self.assertEqual(len(result["deferred_skills"]), result["stage_counts"]["defer"])
        progress_health = result["progress_signal_health"]
        self.assertEqual(progress_health["behind_marker_count"], len(progress_model["behind_markers"]))
        self.assertEqual(progress_health["cuda_marker_count"], len(progress_model["cuda_markers"]))
        self.assertEqual(
            progress_health["chinese_negation_prefix_count"],
            len(progress_model["chinese_negation_prefixes"]),
        )
        self.assertEqual(progress_health["marker_group_count"], len(progress_model["marker_groups"]))
        self.assertEqual(
            progress_health["marker_example_count"],
            sum(len(group["examples"]) for group in progress_model["marker_groups"]),
        )
        self.assertEqual(
            progress_health["false_positive_marker_count"],
            len(progress_model["false_positive_suffix_patterns"]),
        )
        self.assertEqual(
            progress_health["false_positive_pattern_count"],
            sum(len(patterns) for patterns in progress_model["false_positive_suffix_patterns"].values()),
        )
        expected_false_positive_filters = [
            {
                "marker": marker,
                "pattern_count": len(patterns),
                "patterns": patterns,
            }
            for marker, patterns in sorted(progress_model["false_positive_suffix_patterns"].items())
        ]
        self.assertEqual(progress_health["false_positive_filters"], expected_false_positive_filters)
        language_counts = Counter()
        intent_counts = Counter()
        field_counts = Counter()
        for group in progress_model["marker_groups"]:
            marker_count = len(group["markers"])
            language_counts[group["language"]] += marker_count
            intent_counts[group["intent"]] += marker_count
            field_counts[group["field"]] += marker_count
        self.assertEqual(progress_health["marker_language_counts"], dict(sorted(language_counts.items())))
        self.assertEqual(progress_health["marker_intent_counts"], dict(sorted(intent_counts.items())))
        self.assertEqual(progress_health["marker_field_counts"], dict(sorted(field_counts.items())))
        self.assertEqual(progress_health["marker_risk_count"], len(progress_health["marker_risks"]))
        for row in progress_health["marker_risks"]:
            with self.subTest(marker=row["marker"]):
                self.assertIn(row["field"], {"behind_markers", "cuda_markers"})
                self.assertTrue(row["risk_codes"])
        self.assertEqual(progress_health["marker_overlap_count"], len(progress_health["marker_overlaps"]))
        for row in progress_health["marker_overlaps"]:
            with self.subTest(sample=row["sample"]):
                self.assertIn(row["negated_field"], {"behind_markers", "cuda_markers"})
                self.assertIn(row["overlap_field"], {"behind_markers", "cuda_markers"})
                self.assertGreaterEqual(row["overlap_start"], 0)
                self.assertEqual(row["risk_code"], "chinese_negation_prefix_creates_marker")
        self.assertEqual(progress_health["distribution_warning_count"], len(progress_health["distribution_warnings"]))
        phrase_matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))
        phrase_health = result["progress_phrase_matrix_health"]
        self.assertEqual(phrase_health["case_count"], len(phrase_matrix["cases"]))
        self.assertEqual(phrase_health["case_count"], len(phrase_health["case_rows"]))
        self.assertEqual(
            phrase_health["taxonomy_language_count"],
            len(phrase_matrix["taxonomy"]["languages"]),
        )
        self.assertEqual(phrase_health["taxonomy_languages"], phrase_matrix["taxonomy"]["languages"])
        self.assertEqual(
            phrase_health["taxonomy_signal_family_count"],
            len(phrase_matrix["taxonomy"]["signal_families"]),
        )
        self.assertEqual(
            phrase_health["taxonomy_signal_families"],
            phrase_matrix["taxonomy"]["signal_families"],
        )
        self.assertEqual(
            phrase_health["phrase_count"],
            sum(len(case["phrases"]) for case in phrase_matrix["cases"]),
        )
        self.assertEqual(phrase_health["rendered_phrase_count"], phrase_health["phrase_count"])
        expected_phrase_language_counts = Counter()
        expected_phrase_family_counts = Counter()
        for case in phrase_matrix["cases"]:
            phrase_count = len(case["phrases"])
            expected_phrase_language_counts[case["language"]] += phrase_count
            expected_phrase_family_counts[case["signal_family"]] += phrase_count
        self.assertEqual(phrase_health["language_counts"], dict(sorted(expected_phrase_language_counts.items())))
        self.assertEqual(
            phrase_health["signal_family_counts"],
            dict(sorted(expected_phrase_family_counts.items())),
        )
        self.assertEqual(phrase_health["coverage_target_count"], len(phrase_health["coverage_targets"]))
        self.assertEqual(phrase_health["coverage_gap_count"], len(phrase_health["coverage_gaps"]))
        expected_coverage_targets = [
            {
                "dimension": "language",
                "value": target["value"],
                "count": expected_phrase_language_counts[target["value"]],
                "minimum": target["minimum_phrases"],
                "missing_count": max(0, target["minimum_phrases"] - expected_phrase_language_counts[target["value"]]),
                "status": "pass"
                if expected_phrase_language_counts[target["value"]] >= target["minimum_phrases"]
                else "fail",
                "target_code": "phrase_matrix_coverage:language_minimum",
            }
            for target in phrase_matrix["coverage_targets"]["languages"]
        ]
        expected_coverage_targets.extend(
            {
                "dimension": "signal_family",
                "value": target["value"],
                "count": expected_phrase_family_counts[target["value"]],
                "minimum": target["minimum_phrases"],
                "missing_count": max(0, target["minimum_phrases"] - expected_phrase_family_counts[target["value"]]),
                "status": "pass"
                if expected_phrase_family_counts[target["value"]] >= target["minimum_phrases"]
                else "fail",
                "target_code": "phrase_matrix_coverage:signal_family_minimum",
            }
            for target in phrase_matrix["coverage_targets"]["signal_families"]
        )
        self.assertEqual(phrase_health["coverage_targets"], expected_coverage_targets)
        for row in phrase_health["coverage_targets"]:
            with self.subTest(coverage_target=(row["dimension"], row["value"])):
                self.assertEqual(row["missing_count"], max(0, row["minimum"] - row["count"]))
                self.assertEqual(row["status"], "pass" if row["missing_count"] == 0 else "fail")
        for row in phrase_health["coverage_gaps"]:
            with self.subTest(coverage_gap=(row["dimension"], row["value"])):
                self.assertEqual(row["status"], "fail")
                self.assertGreater(row["missing_count"], 0)
        self.assertEqual(
            phrase_health["rendered_signal_mismatch_count"],
            len(phrase_health["rendered_signal_mismatches"]),
        )
        self.assertEqual(phrase_health["distribution_warning_count"], len(phrase_health["distribution_warnings"]))
        expected_phrase_rows = [
            {
                "name": case["name"],
                "language": case["language"],
                "signal_family": case["signal_family"],
                "phrase_count": len(case["phrases"]),
                "behind": case["expected_signals"]["behind"],
                "cuda_detour": case["expected_signals"]["cuda_detour"],
            }
            for case in phrase_matrix["cases"]
        ]
        self.assertEqual(phrase_health["case_rows"], expected_phrase_rows)
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus_health = result["progress_update_corpus_health"]
        self.assertEqual(corpus_health["case_count"], len(corpus["cases"]))
        self.assertEqual(corpus_health["case_count"], len(corpus_health["case_rows"]))
        self.assertEqual(
            corpus_health["behind_case_count"],
            sum(1 for case in corpus["cases"] if case["expected_signals"]["behind"]),
        )
        self.assertEqual(
            corpus_health["cuda_detour_case_count"],
            sum(1 for case in corpus["cases"] if case["expected_signals"]["cuda_detour"]),
        )
        self.assertEqual(
            corpus_health["clean_case_count"],
            sum(
                1
                for case in corpus["cases"]
                if not case["expected_signals"]["behind"] and not case["expected_signals"]["cuda_detour"]
            ),
        )
        expected_warning_code_counts = Counter(
            code for case in corpus["cases"] for code in case["expected_warning_codes"]
        )
        self.assertEqual(
            corpus_health["warning_code_counts"],
            {
                "progress_update:cuda_detour": expected_warning_code_counts["progress_update:cuda_detour"],
                "progress_update:route_correction": expected_warning_code_counts["progress_update:route_correction"],
            },
        )
        expected_language_counts = Counter(case["language"] for case in corpus["cases"])
        expected_case_type_counts = Counter(case["case_type"] for case in corpus["cases"])
        expected_signal_family_counts = Counter(case["signal_family"] for case in corpus["cases"])
        self.assertEqual(corpus_health["language_counts"], dict(sorted(expected_language_counts.items())))
        self.assertEqual(corpus_health["case_type_counts"], dict(sorted(expected_case_type_counts.items())))
        self.assertEqual(corpus_health["signal_family_counts"], dict(sorted(expected_signal_family_counts.items())))
        self.assertEqual(corpus_health["distribution_warning_count"], len(corpus_health["distribution_warnings"]))
        expected_case_rows = [
            {
                "name": case["name"],
                "language": case["language"],
                "case_type": case["case_type"],
                "signal_family": case["signal_family"],
                "text_length": len(case["progress_update"]),
                "behind": case["expected_signals"]["behind"],
                "cuda_detour": case["expected_signals"]["cuda_detour"],
                "expected_warning_codes": case["expected_warning_codes"],
            }
            for case in corpus["cases"]
        ]
        self.assertEqual(corpus_health["case_rows"], expected_case_rows)
        alignment_health = result["progress_taxonomy_alignment_health"]
        self.assertEqual(alignment_health["phrase_language_count"], len(phrase_matrix["taxonomy"]["languages"]))
        self.assertEqual(alignment_health["phrase_languages"], phrase_matrix["taxonomy"]["languages"])
        self.assertEqual(alignment_health["corpus_language_count"], len(expected_language_counts))
        self.assertEqual(alignment_health["corpus_languages"], sorted(expected_language_counts))
        self.assertEqual(alignment_health["missing_corpus_languages"], [])
        self.assertEqual(alignment_health["extra_corpus_languages"], [])
        self.assertEqual(
            alignment_health["phrase_signal_family_count"],
            len(phrase_matrix["taxonomy"]["signal_families"]),
        )
        self.assertEqual(
            alignment_health["phrase_signal_families"],
            phrase_matrix["taxonomy"]["signal_families"],
        )
        self.assertEqual(alignment_health["corpus_signal_family_count"], len(expected_signal_family_counts))
        self.assertEqual(alignment_health["corpus_signal_families"], sorted(expected_signal_family_counts))
        self.assertEqual(alignment_health["missing_corpus_signal_families"], [])
        self.assertEqual(alignment_health["extra_corpus_signal_families"], [])
        self.assertEqual(alignment_health["alignment_gap_count"], len(alignment_health["validation_errors"]))

        proof_stages = {"project", "interview"}
        for row in result["role_seed_coverage"]:
            with self.subTest(role=row["role"]):
                self.assertGreater(row["seed_count"], 0)
                self.assertEqual(row["evidence_ref_count"], len(row["evidence_refs"]))
                self.assertEqual(row["has_screening"], "screening" in row["stages"])
                self.assertEqual(row["has_proof"], bool(proof_stages.intersection(row["stages"])))
                self.assertEqual(row["has_application"], "application" in row["stages"])

    def test_model_audit_json_output_matches_schema_subset(self):
        schema = json.loads(MODEL_HEALTH_SCHEMA.read_text(encoding="utf-8"))
        validate_schema_subset(run_model_health_json(), schema)

    def test_model_health_schema_rejects_invalid_stage(self):
        schema = json.loads(MODEL_HEALTH_SCHEMA.read_text(encoding="utf-8"))
        payload = run_model_health_json()
        payload["role_seed_coverage"][0]["stages"].append("portfolio")
        with self.assertRaisesRegex(AssertionError, "should be one of"):
            validate_schema_subset(payload, schema)

    def test_model_health_gate_failures_include_route_model_errors(self):
        module = load_score_route_module()
        route_model = json.loads(json.dumps(module._ROUTE_MODEL))
        route_model["skills"][0]["stage"] = "portfolio"

        payload = module.route_model_health_payload(route_model)

        self.assertEqual(payload["validation_status"], "fail")
        failures = {row["component"]: row for row in payload["health_gate_failures"]}
        self.assertEqual(sorted(failures), ["route_model"])
        self.assertEqual(failures["route_model"]["validation_status"], "fail")
        self.assertEqual(failures["route_model"]["severity"], "critical")
        self.assertEqual(failures["route_model"]["owner_hint"], "route_model")
        self.assertEqual(failures["route_model"]["affected_paths"], ["assets/route_model.json"])
        self.assertEqual(failures["route_model"]["affected_refs"], ["assets/route_model.json#/"])
        self.assertEqual(failures["route_model"]["affected_case_names"], [])
        self.assertEqual(
            failures["route_model"]["remediation_actions"],
            [
                {
                    "action_code": "route_model:fix_contract",
                    "target_ref": "assets/route_model.json#/",
                    "summary": "Fix route model validation errors before publishing model health.",
                }
            ],
        )
        self.assertEqual(failures["route_model"]["error_count"], len(failures["route_model"]["errors"]))
        self.assertIn("skill Git + GitHub workflow has invalid stage: portfolio", "\n".join(failures["route_model"]["errors"]))

    def test_model_health_top_level_status_fails_when_subhealth_fails(self):
        module = load_score_route_module()
        progress_model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
        progress_model["schema_version"] = 999

        payload = module.route_model_health_payload(module._ROUTE_MODEL, progress_signal_model=progress_model)

        self.assertEqual(payload["progress_signal_health"]["validation_status"], "fail")
        self.assertEqual(payload["validation_status"], "fail")
        self.assertIn(
            "progress_signal_health validation failed with 1 error(s)",
            payload["validation_errors"],
        )
        failures = {row["component"]: row for row in payload["health_gate_failures"]}
        self.assertEqual(sorted(failures), ["progress_signal_health"])
        self.assertEqual(failures["progress_signal_health"]["validation_status"], "fail")
        self.assertEqual(failures["progress_signal_health"]["severity"], "critical")
        self.assertEqual(failures["progress_signal_health"]["owner_hint"], "progress_signal_model")
        self.assertEqual(
            failures["progress_signal_health"]["affected_paths"],
            ["assets/progress_signal_model.json"],
        )
        self.assertEqual(
            failures["progress_signal_health"]["affected_refs"],
            ["assets/progress_signal_model.json#/schema_version"],
        )
        self.assertEqual(failures["progress_signal_health"]["affected_case_names"], [])
        self.assertEqual(
            failures["progress_signal_health"]["remediation_actions"],
            [
                {
                    "action_code": "progress_signal_model:fix_contract",
                    "target_ref": "assets/progress_signal_model.json#/schema_version",
                    "summary": "Fix progress signal model validation errors or marker drift.",
                }
            ],
        )
        self.assertEqual(failures["progress_signal_health"]["error_count"], 1)
        self.assertEqual(failures["progress_signal_health"]["errors"], ["schema_version must be 1"])

    def test_model_health_gate_failures_include_case_level_refs(self):
        module = load_score_route_module()
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus["cases"][0]["expected_signals"]["behind"] = False

        payload = module.route_model_health_payload(module._ROUTE_MODEL, progress_update_corpus=corpus)

        self.assertEqual(payload["progress_update_corpus_health"]["validation_status"], "fail")
        failures = {row["component"]: row for row in payload["health_gate_failures"]}
        self.assertEqual(sorted(failures), ["progress_update_corpus_health"])
        self.assertEqual(failures["progress_update_corpus_health"]["severity"], "high")
        self.assertEqual(failures["progress_update_corpus_health"]["owner_hint"], "progress_update_corpus")
        self.assertEqual(
            failures["progress_update_corpus_health"]["affected_paths"],
            ["assets/progress_update_corpus.json"],
        )
        self.assertEqual(
            failures["progress_update_corpus_health"]["affected_refs"],
            ["assets/progress_update_corpus.json#/cases/0"],
        )
        self.assertEqual(
            failures["progress_update_corpus_health"]["affected_case_names"],
            ["idioms_then_unfinished_and_time_pressure"],
        )
        self.assertEqual(
            failures["progress_update_corpus_health"]["remediation_actions"],
            [
                {
                    "action_code": "progress_update_corpus:fix_contract",
                    "target_ref": "assets/progress_update_corpus.json#/cases/0",
                    "summary": "Fix corpus cases, expected signals, or warning codes.",
                }
            ],
        )
        self.assertEqual(failures["progress_update_corpus_health"]["error_count"], 2)
        self.assertIn(
            "cases[0] route warning code must match expected_signals.behind",
            failures["progress_update_corpus_health"]["errors"],
        )
        validate_schema_subset(payload, json.loads(MODEL_HEALTH_SCHEMA.read_text(encoding="utf-8")))

    def test_model_health_top_level_status_fails_when_taxonomy_alignment_fails(self):
        module = load_score_route_module()
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus["cases"] = [case for case in corpus["cases"] if case["language"] == "en"]

        payload = module.route_model_health_payload(module._ROUTE_MODEL, progress_update_corpus=corpus)

        self.assertEqual(payload["progress_update_corpus_health"]["validation_status"], "pass")
        self.assertEqual(payload["progress_taxonomy_alignment_health"]["validation_status"], "fail")
        self.assertEqual(payload["progress_taxonomy_alignment_health"]["missing_corpus_languages"], ["zh"])
        self.assertEqual(payload["validation_status"], "fail")
        self.assertIn(
            "progress_taxonomy_alignment_health validation failed with 1 error(s)",
            payload["validation_errors"],
        )
        failures = {row["component"]: row for row in payload["health_gate_failures"]}
        self.assertEqual(sorted(failures), ["progress_taxonomy_alignment_health"])
        self.assertEqual(failures["progress_taxonomy_alignment_health"]["validation_status"], "fail")
        self.assertEqual(failures["progress_taxonomy_alignment_health"]["severity"], "high")
        self.assertEqual(failures["progress_taxonomy_alignment_health"]["owner_hint"], "taxonomy_alignment")
        self.assertEqual(
            failures["progress_taxonomy_alignment_health"]["affected_paths"],
            ["assets/progress_phrase_matrix.json", "assets/progress_update_corpus.json"],
        )
        self.assertEqual(
            failures["progress_taxonomy_alignment_health"]["affected_refs"],
            ["assets/progress_phrase_matrix.json#/taxonomy", "assets/progress_update_corpus.json#/cases"],
        )
        self.assertEqual(failures["progress_taxonomy_alignment_health"]["affected_case_names"], [])
        self.assertEqual(
            failures["progress_taxonomy_alignment_health"]["remediation_actions"],
            [
                {
                    "action_code": "taxonomy_alignment:sync_taxonomy",
                    "target_ref": "assets/progress_phrase_matrix.json#/taxonomy",
                    "summary": "Align phrase matrix taxonomy with corpus case taxonomy.",
                },
                {
                    "action_code": "taxonomy_alignment:sync_taxonomy",
                    "target_ref": "assets/progress_update_corpus.json#/cases",
                    "summary": "Align phrase matrix taxonomy with corpus case taxonomy.",
                },
            ],
        )
        self.assertEqual(failures["progress_taxonomy_alignment_health"]["error_count"], 1)
        self.assertEqual(
            failures["progress_taxonomy_alignment_health"]["errors"],
            ["corpus missing phrase taxonomy language: zh"],
        )

    def test_progress_signal_distribution_warnings_detect_dominance(self):
        module = load_score_route_module()
        progress_model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
        extra_markers = [f"synthetic english drift marker {index}" for index in range(70)]
        progress_model["behind_markers"].extend(extra_markers)
        progress_model["marker_groups"][0]["markers"].extend(extra_markers)

        health = module.progress_signal_health_payload(progress_model)
        warnings = {(row["dimension"], row["value"]): row for row in health["distribution_warnings"]}

        self.assertGreaterEqual(health["distribution_warning_count"], 2)
        self.assertIn(("language", "en"), warnings)
        self.assertEqual(warnings[("language", "en")]["warning_code"], "marker_distribution:language_dominance")
        self.assertGreaterEqual(warnings[("language", "en")]["share"], 0.75)
        self.assertIn(("intent", "progress_status"), warnings)
        self.assertEqual(
            warnings[("intent", "progress_status")]["warning_code"],
            "marker_distribution:intent_dominance",
        )
        self.assertGreaterEqual(warnings[("intent", "progress_status")]["share"], 0.70)

    def test_progress_marker_overlap_audit_detects_chinese_negation_compositions(self):
        module = load_score_route_module()
        model = {
            "behind_markers": [
                "\u65f6\u95f4\u4e0d\u591f",
                "\u6ca1\u65f6\u95f4",
            ],
            "cuda_markers": [
                "\u663e\u5361",
            ],
            "chinese_negation_prefixes": [
                "\u6ca1",
                "\u5e76\u6ca1",
            ],
        }

        rows = module.progress_marker_overlap_rows(model)

        self.assertEqual(
            rows,
            [
                {
                    "negation_prefix": "\u6ca1",
                    "negated_field": "behind_markers",
                    "negated_marker": "\u65f6\u95f4\u4e0d\u591f",
                    "overlap_field": "behind_markers",
                    "overlap_marker": "\u6ca1\u65f6\u95f4",
                    "sample": "\u6ca1\u65f6\u95f4\u4e0d\u591f",
                    "overlap_start": 0,
                    "risk_code": "chinese_negation_prefix_creates_marker",
                },
                {
                    "negation_prefix": "\u5e76\u6ca1",
                    "negated_field": "behind_markers",
                    "negated_marker": "\u65f6\u95f4\u4e0d\u591f",
                    "overlap_field": "behind_markers",
                    "overlap_marker": "\u6ca1\u65f6\u95f4",
                    "sample": "\u5e76\u6ca1\u65f6\u95f4\u4e0d\u591f",
                    "overlap_start": 1,
                    "risk_code": "chinese_negation_prefix_creates_marker",
                },
            ],
        )

    def test_progress_phrase_matrix_health_detects_runtime_mismatch(self):
        module = load_score_route_module()
        matrix = {
            "schema_version": 1,
            "templates": {
                "en": "Progress update: {phrase}; the resume and application plan are being reviewed.",
                "zh": "\u8fdb\u5ea6\u66f4\u65b0\uff1a{phrase}\uff0c\u7b80\u5386\u548c\u6295\u9012\u8ba1\u5212\u6b63\u5728\u590d\u76d8\u3002",
            },
            "taxonomy": phrase_matrix_taxonomy(),
            "coverage_targets": phrase_matrix_coverage_targets(),
            "cases": [
                {
                    "name": "mismatched_clean_case",
                    "language": "en",
                    "signal_family": "clean",
                    "phrases": ["I fell behind"],
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": False},
                },
                {
                    "name": "true_behind_case",
                    "language": "en",
                    "signal_family": "behind",
                    "phrases": ["The RAG project is unfinished"],
                    "expected_signals": {"present": True, "behind": True, "cuda_detour": False},
                },
                {
                    "name": "true_cuda_case",
                    "language": "en",
                    "signal_family": "cuda_detour",
                    "phrases": ["I used a CUDA tutorial"],
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": True},
                },
            ],
        }

        health = module.progress_phrase_matrix_health_payload(matrix)

        self.assertEqual(health["validation_status"], "fail")
        self.assertEqual(health["validation_errors"], [])
        self.assertEqual(health["rendered_signal_mismatch_count"], 1)
        mismatch = health["rendered_signal_mismatches"][0]
        self.assertEqual(mismatch["case"], "mismatched_clean_case")
        self.assertEqual(mismatch["reason"], "signal mismatch")
        self.assertEqual(mismatch["expected_signals"], {"present": True, "behind": False, "cuda_detour": False})
        self.assertEqual(mismatch["actual_signals"], {"present": True, "behind": True, "cuda_detour": False})

    def test_progress_phrase_matrix_distribution_warnings_detect_dominance(self):
        module = load_score_route_module()
        matrix = {
            "schema_version": 1,
            "templates": {
                "en": "Progress update: {phrase}; the resume and application plan are being reviewed.",
                "zh": "\u8fdb\u5ea6\u66f4\u65b0\uff1a{phrase}\uff0c\u7b80\u5386\u548c\u6295\u9012\u8ba1\u5212\u6b63\u5728\u590d\u76d8\u3002",
            },
            "taxonomy": phrase_matrix_taxonomy(),
            "coverage_targets": phrase_matrix_coverage_targets(),
            "cases": [
                {
                    "name": "dominant_clean_case",
                    "language": "en",
                    "signal_family": "clean",
                    "phrases": [f"I shipped proof {index}" for index in range(8)],
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": False},
                },
                {
                    "name": "behind_case",
                    "language": "en",
                    "signal_family": "behind",
                    "phrases": ["I fell behind"],
                    "expected_signals": {"present": True, "behind": True, "cuda_detour": False},
                },
                {
                    "name": "cuda_case",
                    "language": "en",
                    "signal_family": "cuda_detour",
                    "phrases": ["I used a CUDA tutorial"],
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": True},
                },
            ],
        }

        health = module.progress_phrase_matrix_health_payload(matrix)
        warnings = {(row["dimension"], row["value"]): row for row in health["distribution_warnings"]}

        self.assertEqual(health["validation_status"], "pass")
        self.assertEqual(health["rendered_signal_mismatch_count"], 0)
        self.assertGreaterEqual(health["distribution_warning_count"], 2)
        self.assertIn(("language", "en"), warnings)
        self.assertEqual(
            warnings[("language", "en")]["warning_code"],
            "phrase_matrix_distribution:language_dominance",
        )
        self.assertEqual(warnings[("language", "en")]["share"], 1.0)
        self.assertIn(("signal_family", "clean"), warnings)
        self.assertEqual(
            warnings[("signal_family", "clean")]["warning_code"],
            "phrase_matrix_distribution:signal_family_dominance",
        )
        self.assertEqual(warnings[("signal_family", "clean")]["share"], 0.8)

    def test_progress_phrase_matrix_coverage_targets_detect_missing_fixture_rows(self):
        module = load_score_route_module()
        matrix = {
            "schema_version": 1,
            "templates": {
                "en": "Progress update: {phrase}; the resume and application plan are being reviewed.",
                "zh": "\u8fdb\u5ea6\u66f4\u65b0\uff1a{phrase}\uff0c\u7b80\u5386\u548c\u6295\u9012\u8ba1\u5212\u6b63\u5728\u590d\u76d8\u3002",
            },
            "taxonomy": phrase_matrix_taxonomy(),
            "coverage_targets": phrase_matrix_coverage_targets(),
            "cases": [
                {
                    "name": "en_clean_case",
                    "language": "en",
                    "signal_family": "clean",
                    "phrases": ["I worked behind the scenes", "No time was wasted"],
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": False},
                },
                {
                    "name": "en_behind_case",
                    "language": "en",
                    "signal_family": "behind",
                    "phrases": ["I fell behind", "The RAG project is unfinished"],
                    "expected_signals": {"present": True, "behind": True, "cuda_detour": False},
                },
                {
                    "name": "en_cuda_case",
                    "language": "en",
                    "signal_family": "cuda_detour",
                    "phrases": ["I used a CUDA tutorial", "I worked through GPU tutorials"],
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": True},
                },
            ],
        }

        health = module.progress_phrase_matrix_health_payload(matrix)
        gaps = {(row["dimension"], row["value"]): row for row in health["coverage_gaps"]}

        self.assertEqual(health["validation_status"], "pass")
        self.assertEqual(health["rendered_signal_mismatch_count"], 0)
        self.assertEqual(health["coverage_target_count"], 6)
        self.assertEqual(health["coverage_gap_count"], 2)
        self.assertEqual(gaps[("language", "zh")]["target_code"], "phrase_matrix_coverage:language_minimum")
        self.assertEqual(gaps[("language", "zh")]["count"], 0)
        self.assertEqual(gaps[("language", "zh")]["minimum"], 2)
        self.assertEqual(gaps[("language", "zh")]["missing_count"], 2)
        self.assertEqual(
            gaps[("signal_family", "behind_and_cuda")]["target_code"],
            "phrase_matrix_coverage:signal_family_minimum",
        )
        self.assertEqual(gaps[("signal_family", "behind_and_cuda")]["count"], 0)
        self.assertEqual(gaps[("signal_family", "behind_and_cuda")]["minimum"], 2)
        self.assertEqual(gaps[("signal_family", "behind_and_cuda")]["missing_count"], 2)

    def test_progress_update_corpus_distribution_warnings_detect_dominance(self):
        module = load_score_route_module()
        corpus = {"schema_version": 1, "cases": []}
        long_text = "This weekly progress update is deliberately long enough for validation and audit coverage."
        for index in range(8):
            corpus["cases"].append(
                {
                    "name": f"clean_case_{index}",
                    "language": "en",
                    "case_type": "clean_false_positive",
                    "signal_family": "clean",
                    "progress_update": long_text,
                    "expected_signals": {"present": True, "behind": False, "cuda_detour": False},
                    "expected_warning_codes": [],
                }
            )
        corpus["cases"].append(
            {
                "name": "behind_case",
                "language": "en",
                "case_type": "negation_with_true_positive",
                "signal_family": "behind",
                "progress_update": long_text,
                "expected_signals": {"present": True, "behind": True, "cuda_detour": False},
                "expected_warning_codes": ["progress_update:route_correction"],
            }
        )
        corpus["cases"].append(
            {
                "name": "cuda_case",
                "language": "en",
                "case_type": "negation_with_cuda_detour",
                "signal_family": "cuda_detour",
                "progress_update": long_text,
                "expected_signals": {"present": True, "behind": False, "cuda_detour": True},
                "expected_warning_codes": ["progress_update:cuda_detour"],
            }
        )

        health = module.progress_update_corpus_health_payload(corpus)
        warnings = {(row["dimension"], row["value"]): row for row in health["distribution_warnings"]}

        self.assertEqual(health["validation_status"], "pass")
        self.assertGreaterEqual(health["distribution_warning_count"], 2)
        self.assertIn(("language", "en"), warnings)
        self.assertEqual(
            warnings[("language", "en")]["warning_code"],
            "corpus_distribution:language_dominance",
        )
        self.assertEqual(warnings[("language", "en")]["share"], 1.0)
        self.assertIn(("signal_family", "clean"), warnings)
        self.assertEqual(
            warnings[("signal_family", "clean")]["warning_code"],
            "corpus_distribution:signal_family_dominance",
        )
        self.assertEqual(warnings[("signal_family", "clean")]["share"], 0.8)

    def test_progress_update_corpus_health_detects_contract_drift(self):
        module = load_score_route_module()
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus["cases"][0]["expected_signals"]["behind"] = False

        health = module.progress_update_corpus_health_payload(corpus)

        self.assertEqual(health["validation_status"], "fail")
        self.assertIn("route warning code must match expected_signals.behind", "\n".join(health["validation_errors"]))

    def test_progress_update_corpus_health_detects_taxonomy_drift(self):
        module = load_score_route_module()
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus["cases"][0]["signal_family"] = "clean"

        health = module.progress_update_corpus_health_payload(corpus)

        self.assertEqual(health["validation_status"], "fail")
        self.assertIn("signal_family must match expected signals: behind", "\n".join(health["validation_errors"]))

    def test_progress_taxonomy_alignment_health_detects_corpus_drift(self):
        module = load_score_route_module()
        matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus["cases"] = [
            case
            for case in corpus["cases"]
            if case["language"] == "en" and case["signal_family"] != "behind_and_cuda"
        ]
        extra_case = dict(corpus["cases"][0])
        extra_case["name"] = "synthetic_taxonomy_alignment_drift"
        extra_case["language"] = "ja"
        extra_case["signal_family"] = "sidequest"
        corpus["cases"].append(extra_case)

        health = module.progress_taxonomy_alignment_health_payload(matrix, corpus)

        self.assertEqual(health["validation_status"], "fail")
        self.assertEqual(health["alignment_gap_count"], 4)
        self.assertEqual(health["missing_corpus_languages"], ["zh"])
        self.assertEqual(health["extra_corpus_languages"], ["ja"])
        self.assertEqual(health["missing_corpus_signal_families"], ["behind_and_cuda"])
        self.assertEqual(health["extra_corpus_signal_families"], ["sidequest"])
        self.assertIn("corpus missing phrase taxonomy language: zh", health["validation_errors"])
        self.assertIn("corpus has signal_family outside phrase taxonomy: sidequest", health["validation_errors"])

    def test_progress_signal_group_examples_match_runtime_signals(self):
        module = load_score_route_module()
        progress_model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
        expected_by_field = {
            "behind_markers": {"behind": True, "cuda_detour": False},
            "cuda_markers": {"behind": False, "cuda_detour": True},
            "chinese_negation_prefixes": {"behind": False, "cuda_detour": False},
        }

        for group in progress_model["marker_groups"]:
            expected = expected_by_field[group["field"]]
            for example in group["examples"]:
                with self.subTest(field=group["field"], intent=group["intent"], example=example):
                    signals = module.progress_update_signals({"progress_update": example})
                    self.assertTrue(signals["present"])
                    self.assertEqual(signals["behind"], expected["behind"])
                    self.assertEqual(signals["cuda_detour"], expected["cuda_detour"])

    def test_ai_pm_audit_covers_product_evidence(self):
        output = check_score_route("--input", AI_PM_EXAMPLE, "--format", "audit")
        self.assertIn("Product case study for AI PM", output)
        self.assertIn("product_metrics", output)
        self.assertIn("AI Product Manager", output)

    def test_backend_ai_audit_covers_backend_evidence(self):
        output = check_score_route("--input", BACKEND_EXAMPLE, "--format", "audit")
        self.assertIn("Backend API for AI app", output)
        self.assertIn("backend_service", output)
        self.assertIn("Backend AI Engineer", output)

    def test_ai_pm_route_prioritizes_product_case_study(self):
        result = run_json(AI_PM_EXAMPLE)
        route_names = [row["skill"] for row in result["minimum_offer_path"]]
        self.assertIn("Product case study for AI PM", route_names[:3])
        self.assertIn("Statistics + experiment thinking", route_names)

    def test_backend_ai_route_prioritizes_backend_api(self):
        result = run_json(BACKEND_EXAMPLE)
        route_names = [row["skill"] for row in result["minimum_offer_path"]]
        self.assertIn("Backend API for AI app", route_names)

    def test_progress_update_triggers_route_correction(self):
        result = run_json(BEHIND_EXAMPLE)
        correction = result["route_correction"]
        self.assertTrue(correction["behind"])
        self.assertIn("CUDA fundamentals", correction["cut"])
        self.assertTrue(any("Timeline mismatch" in warning for warning in result["warnings"]))

    def test_route_correction_is_consistent_across_structured_outputs(self):
        examples = (EXAMPLE, BEHIND_EXAMPLE, CHINESE_REROUTE_EXAMPLE)
        for example in examples:
            with self.subTest(example=example.name):
                result = run_json(example)
                audit_result = run_audit_json(example)
                compact_result = run_compact_audit_json(example)
                validation_result = run_validate_file(example)
                correction = result["route_correction"]
                progress_signals = validation_result["progress_update_signals"]

                self.assertEqual(audit_result["route_correction"], correction)
                self.assertEqual(compact_result["route_correction"], correction)
                self.assertEqual(correction["behind"], progress_signals["behind"])
                self.assertEqual(
                    PROGRESS_ROUTE_WARNING_CODE in validation_result["warning_codes"],
                    correction["behind"],
                )
                if progress_signals["cuda_detour"]:
                    self.assertIn("CUDA fundamentals", correction["cut"])
                    self.assertIn(PROGRESS_CUDA_WARNING_CODE, validation_result["warning_codes"])
                self.assertEqual(
                    correction["keep"],
                    [row["skill"] for row in result["minimum_offer_path"][:4]],
                )
                self.assertLessEqual(len(correction["keep"]), 4)
                self.assertEqual(len(correction["next_7_days"]), 3)
                if correction["behind"]:
                    self.assertIn("Freeze new courses", correction["next_7_days"][0])
                else:
                    self.assertIn("Start the first P1 task", correction["next_7_days"][0])

    def test_progress_update_phrase_matrix_matches_route_and_validation(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cases = [
            ("cuda_only", "I spent this week on GPU kernel tutorials.", False, True),
            ("not_enough_time", "I have not enough time to finish the RAG project.", True, False),
            ("incomplete_overdue", "The RAG project is incomplete and the demo is overdue.", True, False),
            ("mixed", "I spent time on CUDA kernels and fell behind on the project.", True, True),
            ("chinese_time_pressure", "时间不够，这周做不完项目。", True, False),
        ]
        for name, progress_update, expected_behind, expected_cuda in cases:
            with self.subTest(case=name):
                profile = dict(base_profile)
                profile["progress_update"] = progress_update
                route_result = run_json_profile(profile)
                _, validation_result = run_validate_profile(profile)
                correction = route_result["route_correction"]
                signals = validation_result["progress_update_signals"]

                self.assertTrue(signals["present"])
                self.assertEqual(signals["behind"], expected_behind)
                self.assertEqual(signals["cuda_detour"], expected_cuda)
                self.assertEqual(correction["behind"], expected_behind)
                self.assertEqual(
                    PROGRESS_ROUTE_WARNING_CODE in validation_result["warning_codes"],
                    expected_behind,
                )
                self.assertEqual(
                    PROGRESS_CUDA_WARNING_CODE in validation_result["warning_codes"],
                    expected_cuda,
                )
                if expected_cuda:
                    self.assertIn("CUDA fundamentals", correction["cut"])
                if expected_behind:
                    self.assertIn("Freeze new courses", correction["next_7_days"][0])
                else:
                    self.assertIn("Start the first P1 task", correction["next_7_days"][0])

    def test_progress_update_negation_does_not_trigger_false_reroute(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cases = [
            ("not_behind", "I am not behind; the project is on schedule."),
            ("not_stuck_or_blocked", "I am not stuck or blocked anymore."),
            ("not_incomplete", "The project is not incomplete; the demo is shipped."),
            ("did_not_use_cuda", "I did not use CUDA this week; I shipped the RAG demo."),
            ("no_gpu_detour", "No GPU detour this week; I focused on applications."),
            (
                "chinese_not_behind",
                "\u6ca1\u6709\u843d\u540e\uff0c\u9879\u76ee\u6309\u65f6\u5b8c\u6210\u4e86\u3002",
            ),
        ]
        for name, progress_update in cases:
            with self.subTest(case=name):
                profile = dict(base_profile)
                profile["progress_update"] = progress_update
                route_result = run_json_profile(profile)
                _, validation_result = run_validate_profile(profile)

                self.assertEqual(
                    validation_result["progress_update_signals"],
                    {"present": True, "behind": False, "cuda_detour": False},
                )
                self.assertFalse(route_result["route_correction"]["behind"])
                self.assertNotIn(PROGRESS_ROUTE_WARNING_CODE, validation_result["warning_codes"])
                self.assertNotIn(PROGRESS_CUDA_WARNING_CODE, validation_result["warning_codes"])
                self.assertIn("Start the first P1 task", route_result["route_correction"]["next_7_days"][0])

    def test_progress_update_mixed_negation_and_positive_signals(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cases = [
            ("not_behind_but_cuda", "I am not behind, but GPU tutorials consumed this week.", False, True),
            ("not_cuda_but_behind", "I did not use CUDA, but I fell behind on the RAG demo.", True, False),
            ("not_stuck_but_overdue", "I am not stuck anymore, but the demo is overdue.", True, False),
            (
                "chinese_no_gpu_but_behind",
                "\u6ca1\u6709\u7528\u663e\u5361\uff0c\u4f46\u662f\u8fdb\u5ea6\u843d\u540e\u4e86\u3002",
                True,
                False,
            ),
            (
                "chinese_not_behind_but_time_short",
                "\u6ca1\u6709\u843d\u540e\uff0c\u4f46\u662f\u65f6\u95f4\u4e0d\u591f\u4e86\u3002",
                True,
                False,
            ),
        ]
        for name, progress_update, expected_behind, expected_cuda in cases:
            with self.subTest(case=name):
                profile = dict(base_profile)
                profile["progress_update"] = progress_update
                route_result = run_json_profile(profile)
                _, validation_result = run_validate_profile(profile)
                signals = validation_result["progress_update_signals"]

                self.assertEqual(signals["behind"], expected_behind)
                self.assertEqual(signals["cuda_detour"], expected_cuda)
                self.assertEqual(route_result["route_correction"]["behind"], expected_behind)
                self.assertEqual(
                    PROGRESS_ROUTE_WARNING_CODE in validation_result["warning_codes"],
                    expected_behind,
                )
                self.assertEqual(
                    PROGRESS_CUDA_WARNING_CODE in validation_result["warning_codes"],
                    expected_cuda,
                )

    def test_progress_update_corpus_cases_match_validation_contract(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        self.assertEqual(corpus["schema_version"], 1)
        self.assertGreaterEqual(len(corpus["cases"]), 6)

        seen_names: set[str] = set()
        for case in corpus["cases"]:
            with self.subTest(case=case["name"]):
                self.assertNotIn(case["name"], seen_names)
                seen_names.add(case["name"])
                self.assertIsInstance(case["progress_update"], str)
                self.assertGreaterEqual(len(case["progress_update"]), 40)
                self.assertEqual(
                    sorted(case["expected_signals"]),
                    ["behind", "cuda_detour", "present"],
                )

                profile = dict(base_profile)
                profile["progress_update"] = case["progress_update"]
                route_result = run_json_profile(profile)
                completed, validation_result = run_validate_profile(profile)
                self.assertEqual(completed.returncode, 0, completed.stderr)

                expected_signals = case["expected_signals"]
                self.assertEqual(validation_result["progress_update_signals"], expected_signals)
                self.assertEqual(route_result["route_correction"]["behind"], expected_signals["behind"])
                progress_warning_codes = [
                    code for code in validation_result["warning_codes"] if code.startswith("progress_update:")
                ]
                self.assertEqual(progress_warning_codes, case["expected_warning_codes"])
                if expected_signals["cuda_detour"]:
                    self.assertIn("CUDA fundamentals", route_result["route_correction"]["cut"])
                if expected_signals["behind"]:
                    self.assertIn("Freeze new courses", route_result["route_correction"]["next_7_days"][0])
                else:
                    self.assertIn("Start the first P1 task", route_result["route_correction"]["next_7_days"][0])

    def test_progress_phrase_matrix_cases_match_runtime_signals(self):
        module = load_score_route_module()
        matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))
        self.assertEqual(matrix["schema_version"], 1)
        self.assertGreaterEqual(len(matrix["cases"]), 6)

        expected_families = {
            (False, False): "clean",
            (True, False): "behind",
            (False, True): "cuda_detour",
            (True, True): "behind_and_cuda",
        }
        seen_names: set[str] = set()
        seen_phrases: set[str] = set()
        for case in matrix["cases"]:
            with self.subTest(case=case["name"]):
                self.assertNotIn(case["name"], seen_names)
                seen_names.add(case["name"])
                expected_signals = case["expected_signals"]
                self.assertTrue(expected_signals["present"])
                expected_family = expected_families[(expected_signals["behind"], expected_signals["cuda_detour"])]
                self.assertEqual(case["signal_family"], expected_family)

            template = matrix["templates"][case["language"]]
            for phrase in case["phrases"]:
                with self.subTest(case=case["name"], phrase=phrase):
                    self.assertNotIn(phrase, seen_phrases)
                    seen_phrases.add(phrase)
                    progress_update = template.format(phrase=phrase)
                    self.assertIn(phrase, progress_update)
                    self.assertGreaterEqual(len(progress_update), 40)
                    self.assertEqual(
                        module.progress_update_signals({"progress_update": progress_update}),
                        case["expected_signals"],
                    )

    def test_chinese_progress_update_triggers_route_correction(self):
        profile = json.loads(BEHIND_EXAMPLE.read_text(encoding="utf-8"))
        profile["progress_update"] = "进度落后，RAG 项目未完成，卡住了，还在看显卡优化教程"
        result = run_json_profile(profile)
        correction = result["route_correction"]
        self.assertTrue(correction["behind"])
        self.assertIn("CUDA fundamentals", correction["cut"])
        self.assertEqual(
            correction["next_7_days"][0],
            "Freeze new courses; work only on the current project, resume bullets, and applications.",
        )

    def test_input_contract_and_capacity_are_reported(self):
        result = run_json()
        self.assertEqual(result["input_contract"]["confidence"], "High")
        self.assertNotIn("current_projects", result["input_contract"]["missing_recommended"])
        self.assertIn("usable_hours", result["capacity"])
        self.assertIn("estimated_readiness_weeks", result["route_summary"])

    def test_json_output_includes_route_model_evidence(self):
        result = run_json()
        self.assertIn("evidence_sources", result)
        self.assertIn("evidence_source_metadata", result)
        self.assertIn("project_proof", result["evidence_sources"])
        self.assertEqual(
            result["evidence_source_metadata"]["project_proof"]["source_type"],
            "official_occupational_profile",
        )
        self.assertRegex(result["evidence_source_metadata"]["project_proof"]["reviewed_on"], r"^\d{4}-\d{2}-\d{2}$")
        table = {row["skill"]: row for row in result["roi_table"]}
        self.assertIn("evidence_refs", table["One RAG project with evaluation"])
        self.assertIn("project_proof", table["One RAG project with evaluation"]["evidence_refs"])

    def test_audit_json_output_is_structured_for_tools(self):
        result = run_audit_json()
        self.assertEqual(result["audit_schema_version"], 2)
        self.assertEqual(result["target_role_key"], "llm_algorithm_intern")
        self.assertEqual(result["counts"]["evidence_sources"], 15)
        self.assertIn("repo_screening", result["evidence_source_metadata"])
        self.assertIn("source_ref", result["evidence_source_metadata"]["repo_screening"])
        self.assertGreaterEqual(result["counts"]["p1_decisions"], 1)
        route = {row["skill"]: row for row in result["minimum_path"]}
        self.assertIn("One RAG project with evaluation", route)
        self.assertIn("project_proof", route["One RAG project with evaluation"]["evidence_rationales"])
        deferred = {row["skill"]: row for row in result["defer_decisions"]}
        self.assertIn("CUDA fundamentals", deferred)
        self.assertIn("opportunity_cost", deferred["CUDA fundamentals"]["evidence_rationales"])

    def test_audit_json_output_matches_schema_subset(self):
        schema = json.loads(AUDIT_SCHEMA.read_text(encoding="utf-8"))
        for example in (EXAMPLE, AI_PM_EXAMPLE, BACKEND_EXAMPLE):
            with self.subTest(example=example.name):
                validate_schema_subset(run_audit_json(example), schema)

    def test_audit_json_counts_match_detail_rows(self):
        for example in (EXAMPLE, AI_PM_EXAMPLE, BACKEND_EXAMPLE):
            with self.subTest(example=example.name):
                result = run_audit_json(example)
                self.assertEqual(result["counts"]["evidence_sources"], len(result["evidence_source_metadata"]))
                self.assertEqual(result["counts"]["minimum_path_items"], len(result["minimum_path"]))
                self.assertEqual(result["counts"]["p1_decisions"], len(result["p1_decisions"]))
                self.assertEqual(result["counts"]["defer_decisions"], len(result["defer_decisions"]))
                self.assertEqual(result["counts"]["warnings"], len(result["warnings"]))

    def test_compact_audit_json_output_is_structured_for_small_integrations(self):
        result = run_compact_audit_json()
        self.assertEqual(result["compact_audit_schema_version"], 1)
        self.assertEqual(result["target_role_key"], "llm_algorithm_intern")
        self.assertNotIn("evidence_source_metadata", result)
        self.assertNotIn("evidence_rationales", result["minimum_path"][0])
        self.assertEqual(result["counts"]["minimum_path_items"], len(result["minimum_path"]))
        self.assertEqual(result["counts"]["p1_checks_returned"], len(result["top_p1_checks"]))
        self.assertLessEqual(result["counts"]["p1_checks_returned"], 8)
        self.assertEqual(result["counts"]["defer_checks_returned"], len(result["defer_checks"]))
        self.assertLessEqual(result["counts"]["defer_checks_returned"], 6)
        route = {row["skill"]: row for row in result["minimum_path"]}
        self.assertIn("One RAG project with evaluation", route)
        self.assertIn("project_proof", route["One RAG project with evaluation"]["evidence_refs"])
        self.assertEqual(
            route["One RAG project with evaluation"]["evidence_ref_count"],
            len(route["One RAG project with evaluation"]["evidence_refs"]),
        )

    def test_compact_audit_json_matches_compact_markdown_decision_rows(self):
        output = run_compact_audit_markdown()
        result = run_compact_audit_json()
        p1_section = output.split("## Top P1 Checks", 1)[1].split("## Defer Checks", 1)[0]
        defer_section = output.split("## Defer Checks", 1)[1].split("## Risk Count", 1)[0]
        p1_skills = [
            line.removeprefix("- ").split(":", 1)[0]
            for line in p1_section.splitlines()
            if line.startswith("- ")
        ]
        defer_skills = [
            line.removeprefix("- ").split(":", 1)[0]
            for line in defer_section.splitlines()
            if line.startswith("- ")
        ]
        self.assertEqual(p1_skills, [row["skill"] for row in result["top_p1_checks"]])
        self.assertEqual(defer_skills, [row["skill"] for row in result["defer_checks"]])

    def test_compact_audit_json_output_matches_schema_subset(self):
        schema = json.loads(COMPACT_AUDIT_SCHEMA.read_text(encoding="utf-8"))
        for example in (EXAMPLE, AI_PM_EXAMPLE, BACKEND_EXAMPLE):
            with self.subTest(example=example.name):
                validate_schema_subset(run_compact_audit_json(example), schema)

    def test_audit_schema_rejects_invalid_enum_values(self):
        schema = json.loads(AUDIT_SCHEMA.read_text(encoding="utf-8"))
        invalid_cases = [
            ("priority", "P0"),
            ("stage", "portfolio"),
            ("hiring_roi_label", "Extreme"),
        ]
        for field, invalid_value in invalid_cases:
            with self.subTest(field=field):
                payload = run_audit_json()
                payload["minimum_path"][0][field] = invalid_value
                with self.assertRaisesRegex(AssertionError, "should be one of"):
                    validate_schema_subset(payload, schema)

    def test_audit_schema_rejects_unknown_stage_count(self):
        schema = json.loads(AUDIT_SCHEMA.read_text(encoding="utf-8"))
        payload = run_audit_json()
        payload["route_summary"]["stage_counts"]["portfolio"] = 1
        with self.assertRaisesRegex(AssertionError, "unexpected field"):
            validate_schema_subset(payload, schema)

    def test_audit_schema_rejects_invalid_metadata_date(self):
        schema = json.loads(AUDIT_SCHEMA.read_text(encoding="utf-8"))
        payload = run_audit_json()
        payload["evidence_source_metadata"]["repo_screening"]["reviewed_on"] = "June 2026"
        with self.assertRaisesRegex(AssertionError, "should match pattern"):
            validate_schema_subset(payload, schema)

    def test_role_specific_audit_json_evidence_is_preserved(self):
        ai_pm = run_audit_json(AI_PM_EXAMPLE)
        ai_pm_route = {row["skill"]: row for row in ai_pm["minimum_path"]}
        self.assertIn("product_metrics", ai_pm_route["Product case study for AI PM"]["evidence_refs"])

        backend = run_audit_json(BACKEND_EXAMPLE)
        backend_route = {row["skill"]: row for row in backend["minimum_path"]}
        self.assertIn("backend_service", backend_route["Backend API for AI app"]["evidence_refs"])

    def test_chinese_and_variant_role_aliases_resolve_to_canonical_routes(self):
        base_profile = {
            "university": "regional university",
            "major": "computer science",
            "year": "junior",
            "gpa_level": "average",
            "target_company_level": "AI startup",
            "current_skills": [],
            "current_projects": [],
            "weak_areas": ["resume", "project"],
            "weekly_study_time": 10,
            "timeline": "8 weeks",
            "resume_status": "weak",
            "coding_level": "beginner",
            "math_level": "basic",
            "english_level": "ok",
        }
        cases = [
            ("大模型算法实习生", "llm_algorithm_intern", "One RAG project with evaluation"),
            ("AI产品经理", "ai_product_manager", "Product case study for AI PM"),
            ("AI   产品经理", "ai_product_manager", "Product case study for AI PM"),
            ("AI-产品经理", "ai_product_manager", "Product case study for AI PM"),
            ("大模型后端工程师", "backend_ai_engineer", "Backend API for AI app"),
            ("Senior Backend AI Engineer internship", "backend_ai_engineer", "Backend API for AI app"),
            ("想做后端AI工程师", "backend_ai_engineer", "Backend API for AI app"),
            ("机器学习工程师", "ml_engineer", "PyTorch fundamentals"),
        ]
        for target_role, expected_role, expected_skill in cases:
            with self.subTest(target_role=target_role):
                result = run_json_profile({**base_profile, "target_role": target_role})
                self.assertEqual(result["target_role_key"], expected_role)
                route_skills = {row["skill"] for row in result["minimum_offer_path"]}
                roi_skills = {row["skill"] for row in result["roi_table"] if row["priority"] in {"P1", "P2"}}
                self.assertTrue(expected_skill in route_skills or expected_skill in roi_skills)

    def test_bom_json_and_natural_language_weekly_hours_are_supported(self):
        profile = {
            "university": "regional university",
            "major": "computer science",
            "year": "junior",
            "gpa_level": "average",
            "target_role": "AI Engineer",
            "target_company_level": "AI startup",
            "current_skills": [],
            "current_projects": [],
            "weak_areas": ["resume", "project"],
            "weekly_study_time": "10 hours/week",
            "timeline": "8 weeks",
            "resume_status": "weak",
            "coding_level": "beginner",
            "math_level": "basic",
            "english_level": "strong",
        }
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "profile.json"
            path.write_text(json.dumps(profile), encoding="utf-8-sig")
            result = run_json(path)
        self.assertEqual(result["capacity"]["weekly_hours"], 10.0)
        self.assertEqual(result["input_contract"]["confidence"], "High")

    def test_chinese_delimited_project_text_preserves_completed_proof(self):
        profile = {
            "university": "regional university",
            "major": "computer science",
            "year": "junior",
            "gpa_level": "average",
            "target_role": "Backend AI Engineer",
            "target_company_level": "AI startup",
            "current_skills": "Python fluency、GitHub workflow，PyTorch basics",
            "current_projects": "未完成 RAG project，completed FastAPI model API",
            "weak_areas": "resume；project polish",
            "weekly_study_time": "10 hours/week",
            "timeline": "8 weeks",
            "resume_status": "weak",
            "coding_level": "beginner",
            "math_level": "basic",
            "english_level": "strong",
        }
        result = run_json_profile(profile)
        table = {row["skill"]: row for row in result["roi_table"]}
        self.assertTrue(table["Git + GitHub workflow"]["already_has"])
        self.assertFalse(table["One RAG project with evaluation"]["already_has"])
        self.assertTrue(table["Backend API for AI app"]["already_has"])

    def test_chinese_timeline_text_is_supported(self):
        base_profile = {
            "university": "regional university",
            "major": "computer science",
            "year": "junior",
            "gpa_level": "average",
            "target_role": "AI Engineer",
            "target_company_level": "AI startup",
            "current_skills": [],
            "current_projects": [],
            "weak_areas": ["resume", "project"],
            "weekly_study_time": 10,
            "resume_status": "weak",
            "coding_level": "beginner",
            "math_level": "basic",
            "english_level": "strong",
        }
        cases = [
            ("14天", 2, 17.0, True),
            ("三周", 3, 25.5, True),
            ("两个月", 8, 68.0, False),
            ("1年", 52, 442.0, False),
            ("尽快", 4, 34.0, True),
        ]
        for timeline, expected_weeks, expected_hours, should_be_short in cases:
            with self.subTest(timeline=timeline):
                result = run_json_profile({**base_profile, "timeline": timeline})
                self.assertEqual(result["capacity"]["weeks"], expected_weeks)
                self.assertEqual(result["route_summary"]["available_weeks"], expected_weeks)
                self.assertEqual(result["capacity"]["usable_hours"], expected_hours)
                self.assertEqual("short_timeline" in result["profile_flags"], should_be_short)
                self.assertEqual(len(result["weekly_plan"]), min(expected_weeks, 12))

    def test_invalid_weekly_hours_defaults_and_lowers_confidence(self):
        profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        profile["weekly_study_time"] = "none"
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "profile.json"
            path.write_text(json.dumps(profile), encoding="utf-8")
            result = run_json(path)
        self.assertEqual(result["capacity"]["weekly_hours"], 8.0)
        self.assertEqual(result["input_contract"]["confidence"], "Low")
        self.assertIn("weekly_study_time", result["input_contract"]["invalid_fields"])

    def test_validate_only_accepts_valid_profile(self):
        completed = run_score_route("--input", EXAMPLE, "--validate-only")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        result = json.loads(completed.stdout)
        self.assertEqual(result["validation_schema_version"], 2)
        self.assertTrue(result["valid"])
        self.assertEqual(result["capacity"]["weekly_hours"], 10.0)

    def test_validate_only_reports_localized_timeline_and_progress_signals(self):
        profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        profile["target_role"] = "大模型算法实习生"
        profile["timeline"] = "14天"
        profile["weekly_study_time"] = "10 hours/week"
        profile["progress_update"] = "进度落后，项目未完成，卡住了，还在看显卡优化教程"
        completed, result = run_validate_profile(profile)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertTrue(result["valid"])
        self.assertEqual(result["target_role_key"], "llm_algorithm_intern")
        self.assertEqual(result["capacity"]["weeks"], 2)
        self.assertEqual(result["capacity"]["usable_hours"], 17.0)
        self.assertIn("short_timeline", result["profile_flags"])
        self.assertEqual(
            result["progress_update_signals"],
            {"present": True, "behind": True, "cuda_detour": True},
        )
        self.assertIn(PROGRESS_ROUTE_WARNING, result["warnings"])
        self.assertIn(PROGRESS_CUDA_WARNING, result["warnings"])
        self.assertIn(PROGRESS_ROUTE_WARNING_CODE, result["warning_codes"])
        self.assertIn(PROGRESS_CUDA_WARNING_CODE, result["warning_codes"])

    def test_validate_only_progress_signal_warnings_are_consistent(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cases = [
            (None, {"present": False, "behind": False, "cuda_detour": False}, [], []),
            (
                "I fell behind on the project.",
                {"present": True, "behind": True, "cuda_detour": False},
                [PROGRESS_ROUTE_WARNING],
                [PROGRESS_ROUTE_WARNING_CODE],
            ),
            (
                "I spent this week on GPU tutorials.",
                {"present": True, "behind": False, "cuda_detour": True},
                [PROGRESS_CUDA_WARNING],
                [PROGRESS_CUDA_WARNING_CODE],
            ),
            (
                "进度落后，还在看显卡优化教程",
                {"present": True, "behind": True, "cuda_detour": True},
                [PROGRESS_ROUTE_WARNING, PROGRESS_CUDA_WARNING],
                [PROGRESS_ROUTE_WARNING_CODE, PROGRESS_CUDA_WARNING_CODE],
            ),
        ]
        for progress_update, expected_signals, expected_warnings, expected_warning_codes in cases:
            with self.subTest(progress_update=progress_update):
                profile = dict(base_profile)
                if progress_update is None:
                    profile.pop("progress_update", None)
                else:
                    profile["progress_update"] = progress_update
                completed, result = run_validate_profile(profile)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(result["progress_update_signals"], expected_signals)
                for warning in (PROGRESS_ROUTE_WARNING, PROGRESS_CUDA_WARNING):
                    with self.subTest(warning=warning):
                        self.assertEqual(warning in result["warnings"], warning in expected_warnings)
                for code in (PROGRESS_ROUTE_WARNING_CODE, PROGRESS_CUDA_WARNING_CODE):
                    with self.subTest(code=code):
                        self.assertEqual(code in result["warning_codes"], code in expected_warning_codes)

    def test_progress_update_ascii_markers_require_boundaries(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cases = [
            (
                "The latest plan unblocked my setup and the project is stable.",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "I was late on the project and need to reroute.",
                {"present": True, "behind": True, "cuda_detour": False},
            ),
            (
                "I used a gpu-based tutorial this week.",
                {"present": True, "behind": False, "cuda_detour": True},
            ),
        ]
        for progress_update, expected_signals in cases:
            with self.subTest(progress_update=progress_update):
                profile = dict(base_profile)
                profile["progress_update"] = progress_update
                completed, result = run_validate_profile(profile)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(result["progress_update_signals"], expected_signals)

    def test_progress_marker_negation_and_ascii_boundary_properties(self):
        module = load_score_route_module()
        negation_prefixes = [
            "not",
            "never",
            "did not",
            "didn't",
            "do not",
            "don't",
            "does not",
            "doesn't",
            "no longer",
            "no",
        ]
        marker_expectations = {
            "behind": {"behind": True, "cuda_detour": False},
            "late": {"behind": True, "cuda_detour": False},
            "stuck": {"behind": True, "cuda_detour": False},
            "cuda": {"behind": False, "cuda_detour": True},
            "gpu": {"behind": False, "cuda_detour": True},
        }

        for marker, expected_positive in marker_expectations.items():
            with self.subTest(marker=marker, mode="positive"):
                positive = module.progress_update_signals({"progress_update": f"I hit {marker} work this week."})
                self.assertTrue(positive["present"])
                self.assertEqual(positive["behind"], expected_positive["behind"])
                self.assertEqual(positive["cuda_detour"], expected_positive["cuda_detour"])

            for prefix in negation_prefixes:
                with self.subTest(marker=marker, prefix=prefix):
                    negated = module.progress_update_signals(
                        {"progress_update": f"I am {prefix} {marker} this week and the route is on schedule."}
                    )
                    self.assertEqual(negated, {"present": True, "behind": False, "cuda_detour": False})

        boundary_cases = {
            "late": ["latest", "slate", "late2", "xlate"],
            "gpu": ["egpu", "gpu2", "xgpu", "gpux"],
            "cuda": ["cudagraph", "cuda11", "xcuda", "cudax"],
        }
        for marker, words in boundary_cases.items():
            for word in words:
                with self.subTest(marker=marker, word=word):
                    self.assertEqual(module.progress_marker_indices(word, marker), [])

        positive_boundary_cases = [
            ("late", "late."),
            ("gpu", "gpu-based"),
            ("cuda", "cuda tutorial"),
        ]
        for marker, text in positive_boundary_cases:
            with self.subTest(marker=marker, text=text):
                self.assertTrue(module.progress_marker_indices(text, marker))

    def test_chinese_progress_marker_negation_properties(self):
        module = load_score_route_module()
        negation_prefixes = [
            "\u6ca1",
            "\u6ca1\u6709",
            "\u4e0d",
            "\u4e0d\u518d",
            "\u5e76\u6ca1",
            "\u5e76\u6ca1\u6709",
        ]
        marker_expectations = {
            "\u843d\u540e": {"behind": True, "cuda_detour": False},
            "\u672a\u5b8c\u6210": {"behind": True, "cuda_detour": False},
            "\u5361\u4f4f": {"behind": True, "cuda_detour": False},
            "\u65f6\u95f4\u4e0d\u591f": {"behind": True, "cuda_detour": False},
            "\u663e\u5361": {"behind": False, "cuda_detour": True},
        }

        for marker, expected_positive in marker_expectations.items():
            with self.subTest(marker=marker, mode="positive"):
                positive = module.progress_update_signals({"progress_update": f"\u8fd9\u5468\u9879\u76ee{marker}\uff0c\u9700\u8981\u8c03\u6574\u8def\u7ebf\u3002"})
                self.assertTrue(positive["present"])
                self.assertEqual(positive["behind"], expected_positive["behind"])
                self.assertEqual(positive["cuda_detour"], expected_positive["cuda_detour"])

            for prefix in negation_prefixes:
                if marker == "\u65f6\u95f4\u4e0d\u591f" and prefix in {"\u6ca1", "\u5e76\u6ca1"}:
                    continue
                with self.subTest(marker=marker, prefix=prefix):
                    text = f"\u8fd9\u5468{prefix}{marker}\uff0c\u7b80\u5386\u548c\u9879\u76ee\u90fd\u6309\u8ba1\u5212\u63a8\u8fdb\u3002"
                    indices = module.progress_marker_indices(text, marker)
                    self.assertTrue(indices)
                    self.assertTrue(all(module.progress_marker_is_negated(text, index) for index in indices))
                    self.assertEqual(
                        module.progress_update_signals({"progress_update": text}),
                        {"present": True, "behind": False, "cuda_detour": False},
                    )

    def test_progress_update_ignores_common_false_positive_contexts(self):
        base_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        cases = [
            (
                "No time was wasted this week; I shipped the RAG demo and stayed on schedule.",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "I worked behind the scenes on outreach, and the project remains on schedule.",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "I have no time left this week and need to cut scope.",
                {"present": True, "behind": True, "cuda_detour": False},
            ),
            (
                "I fell behind the schedule and the demo is late.",
                {"present": True, "behind": True, "cuda_detour": False},
            ),
            (
                "\u8fd9\u5468\u663e\u5361\u4e5f\u6ca1\u770b\uff0c\u9879\u76ee\u6309\u8ba1\u5212\u63a8\u8fdb\u3002",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "\u8fd9\u5468\u5728\u770b\u663e\u5361\u4f18\u5316\u6559\u7a0b\uff0c\u9879\u76ee\u5206\u5fc3\u4e86\u3002",
                {"present": True, "behind": False, "cuda_detour": True},
            ),
            (
                "GPU was not studied this week; the project stayed on schedule.",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "CUDA was not used this week; the project stayed on schedule.",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "\u8fd9\u5468 CUDA \u4e5f\u6ca1\u6709\u7528\uff0cGPU \u6ca1\u6709\u770b\uff0c\u9879\u76ee\u6309\u8ba1\u5212\u63a8\u8fdb\u3002",
                {"present": True, "behind": False, "cuda_detour": False},
            ),
            (
                "I worked through GPU tutorials this week.",
                {"present": True, "behind": False, "cuda_detour": True},
            ),
            (
                "\u8fd9\u5468\u770b\u4e86 CUDA \u90e8\u7f72\u6559\u7a0b\uff0c\u9879\u76ee\u6ca1\u6709\u7ee7\u7eed\u63a8\u8fdb\u3002",
                {"present": True, "behind": False, "cuda_detour": True},
            ),
        ]
        for progress_update, expected_signals in cases:
            with self.subTest(progress_update=progress_update):
                profile = dict(base_profile)
                profile["progress_update"] = progress_update
                completed, result = run_validate_profile(profile)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(result["progress_update_signals"], expected_signals)

    def test_validate_only_contract_fields_match_errors_and_warnings(self):
        complete_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        thin_profile = {
            "target_role": "AI Engineer",
            "weekly_study_time": "6 hours/week",
            "timeline": "4 weeks",
            "resume_status": "generic",
            "coding_level": "beginner",
        }
        invalid_profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        invalid_profile.pop("target_role")
        invalid_profile["weekly_study_time"] = "none"
        progress_profile = json.loads(BEHIND_EXAMPLE.read_text(encoding="utf-8"))

        for name, profile in [
            ("complete", complete_profile),
            ("thin", thin_profile),
            ("invalid", invalid_profile),
            ("progress", progress_profile),
        ]:
            with self.subTest(profile=name):
                _, result = run_validate_profile(profile)
                contract = result["input_contract"]
                signals = result["progress_update_signals"]
                expected_errors = [
                    *(f"missing required field: {field}" for field in contract["missing_required"]),
                    *(f"invalid field: {field}" for field in contract["invalid_fields"]),
                ]
                expected_error_codes = [
                    *(f"missing_required:{field}" for field in contract["missing_required"]),
                    *(f"invalid_field:{field}" for field in contract["invalid_fields"]),
                ]
                expected_warnings = [
                    *(f"missing recommended field: {field}" for field in contract["missing_recommended"]),
                    *(f"profile flag: {flag}" for flag in result["profile_flags"]),
                    *([PROGRESS_ROUTE_WARNING] if signals["behind"] else []),
                    *([PROGRESS_CUDA_WARNING] if signals["cuda_detour"] else []),
                ]
                expected_warning_codes = [
                    *(f"missing_recommended:{field}" for field in contract["missing_recommended"]),
                    *(f"profile_flag:{flag}" for flag in result["profile_flags"]),
                    *([PROGRESS_ROUTE_WARNING_CODE] if signals["behind"] else []),
                    *([PROGRESS_CUDA_WARNING_CODE] if signals["cuda_detour"] else []),
                ]
                self.assertEqual(result["error_codes"], expected_error_codes)
                self.assertEqual(result["errors"], expected_errors)
                self.assertEqual(result["warning_codes"], expected_warning_codes)
                self.assertEqual(result["warnings"], expected_warnings)

    def test_validate_only_rejects_invalid_profile(self):
        profile = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        profile.pop("target_role")
        profile["weekly_study_time"] = "none"
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "profile.json"
            path.write_text(json.dumps(profile), encoding="utf-8")
            completed = run_score_route("--input", path, "--validate-only")
        self.assertEqual(completed.returncode, 2)
        result = json.loads(completed.stdout)
        self.assertFalse(result["valid"])
        self.assertIn("missing required field: target_role", result["errors"])
        self.assertIn("invalid field: weekly_study_time", result["errors"])

    def test_validate_only_output_matches_schema_subset(self):
        schema = json.loads(VALIDATION_SCHEMA.read_text(encoding="utf-8"))
        profiles = [
            json.loads(EXAMPLE.read_text(encoding="utf-8")),
            json.loads(BEHIND_EXAMPLE.read_text(encoding="utf-8")),
            {**json.loads(EXAMPLE.read_text(encoding="utf-8")), "weekly_study_time": "none"},
        ]
        profiles[2].pop("target_role")
        for index, profile in enumerate(profiles):
            with self.subTest(profile=index):
                _, result = run_validate_profile(profile)
                validate_schema_subset(result, schema)

    def test_validation_schema_rejects_invalid_progress_signal_shape(self):
        schema = json.loads(VALIDATION_SCHEMA.read_text(encoding="utf-8"))
        _, result = run_validate_profile(json.loads(EXAMPLE.read_text(encoding="utf-8")))
        result["progress_update_signals"]["behind"] = "yes"
        with self.assertRaisesRegex(AssertionError, r"progress_update_signals\.behind should be boolean"):
            validate_schema_subset(result, schema)

    def test_validation_schema_rejects_invalid_warning_code_shape(self):
        schema = json.loads(VALIDATION_SCHEMA.read_text(encoding="utf-8"))
        _, result = run_validate_profile(json.loads(EXAMPLE.read_text(encoding="utf-8")))
        result["warning_codes"].append("english sentence warning")
        with self.assertRaisesRegex(AssertionError, r"warning_codes"):
            validate_schema_subset(result, schema)


if __name__ == "__main__":
    unittest.main()

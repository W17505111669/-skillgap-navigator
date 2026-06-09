import importlib.util
import unittest
import copy
import json
import sys
import tempfile
from pathlib import Path

from schema_subset import validate_schema_subset


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "score_route.py"
ROUTE_MODEL = ROOT / "assets" / "route_model.json"
ROUTE_MODEL_SCHEMA = ROOT / "assets" / "route_model_schema.json"
PROGRESS_SIGNAL_MODEL = ROOT / "assets" / "progress_signal_model.json"
PROGRESS_SIGNAL_MODEL_SCHEMA = ROOT / "assets" / "progress_signal_model_schema.json"
PROGRESS_PHRASE_MATRIX = ROOT / "assets" / "progress_phrase_matrix.json"
PROGRESS_PHRASE_MATRIX_SCHEMA = ROOT / "assets" / "progress_phrase_matrix_schema.json"
PROGRESS_UPDATE_CORPUS = ROOT / "assets" / "progress_update_corpus.json"
PROGRESS_UPDATE_CORPUS_SCHEMA = ROOT / "assets" / "progress_update_corpus_schema.json"
PROFILE_SCHEMA = ROOT / "assets" / "profile_schema.json"
VALIDATION_SCHEMA = ROOT / "assets" / "validation_schema.json"
VALIDATION_CODES = ROOT / "references" / "validation_codes.md"
REF_ASSETS = {
    "assets/route_model.json": ROUTE_MODEL,
    "assets/progress_signal_model.json": PROGRESS_SIGNAL_MODEL,
    "assets/progress_phrase_matrix.json": PROGRESS_PHRASE_MATRIX,
    "assets/progress_update_corpus.json": PROGRESS_UPDATE_CORPUS,
}


def load_score_route_module():
    spec = importlib.util.spec_from_file_location("score_route_contract", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["score_route_contract"] = module
    spec.loader.exec_module(module)
    return module


def resolve_json_pointer(document, pointer):
    if pointer == "/":
        return document
    if not pointer.startswith("/"):
        raise AssertionError(f"JSON pointer must start with /: {pointer}")
    current = document
    for raw_part in pointer[1:].split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            if part not in current:
                raise AssertionError(f"JSON pointer part not found: {pointer}")
            current = current[part]
            continue
        if isinstance(current, list):
            if not part.isdecimal():
                raise AssertionError(f"JSON pointer list index must be numeric: {pointer}")
            index = int(part)
            if index >= len(current):
                raise AssertionError(f"JSON pointer list index out of range: {pointer}")
            current = current[index]
            continue
        raise AssertionError(f"JSON pointer cannot descend into scalar: {pointer}")
    return current


class RepositoryContractTest(unittest.TestCase):
    def test_required_files_exist(self):
        required = [
            "SKILL.md",
            "README.md",
            "README.zh-CN.md",
            "CHANGELOG.md",
            "agents/openai.yaml",
            "references/input_contract.md",
            "references/market_scan.md",
            "references/output_rubric.md",
            "references/project_playbooks.md",
            "references/route_mechanics.md",
            "references/role_signals.md",
            "references/roi_model.md",
            "references/validation_codes.md",
            "assets/audit_schema.json",
            "assets/compact_audit_schema.json",
            "assets/intake_template.json",
            "assets/markdown_zh_CN.json",
            "assets/model_health_schema.json",
            "assets/output_template.md",
            "assets/output_template.zh-CN.md",
            "assets/profile_schema.json",
            "assets/progress_phrase_matrix.json",
            "assets/progress_phrase_matrix_schema.json",
            "assets/progress_signal_model.json",
            "assets/progress_signal_model_schema.json",
            "assets/progress_update_corpus.json",
            "assets/progress_update_corpus_schema.json",
            "assets/progress_update_template.json",
            "assets/route_model.json",
            "assets/route_model_schema.json",
            "assets/validation_schema.json",
            "examples/ai-pm-student.json",
            "examples/backend-ai-student.json",
            "examples/chinese-reroute-student.json",
            "examples/weak-ai-student.json",
            "examples/weak-ai-student-output.md",
            "scripts/score_route.py",
            "tests/snapshots/ai-pm-student-compact-audit-json-lines.txt",
            "tests/snapshots/ai-pm-student-critical-lines.txt",
            "tests/snapshots/backend-ai-student-compact-audit-json-lines.txt",
            "tests/snapshots/backend-ai-student-critical-lines.txt",
            "tests/snapshots/chinese-reroute-compact-audit-json-lines.txt",
            "tests/snapshots/chinese-reroute-critical-lines.txt",
            "tests/snapshots/fall-behind-compact-audit-json-lines.txt",
            "tests/snapshots/fall-behind-critical-lines.txt",
            "tests/snapshots/weak-ai-student-compact-audit-json-lines.txt",
            "tests/snapshots/weak-ai-student-critical-lines.txt",
            "tests/test_compact_audit_json_snapshot.py",
        ]
        for relative in required:
            with self.subTest(relative=relative):
                self.assertTrue((ROOT / relative).exists())

    def test_skill_has_no_template_todos(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("[TO" + "DO", text)
        self.assertIn("Skill Gap Scanner", text)
        self.assertIn("ROI Learning Prioritizer", text)
        self.assertIn("Minimum Offer Path", text)
        self.assertIn("Dynamic Route Correction", text)
        self.assertIn("Regret Prevention", text)

    def test_core_script_is_ascii_clean(self):
        script = ROOT / "scripts" / "score_route.py"
        text = script.read_text(encoding="utf-8")
        try:
            text.encode("ascii")
        except UnicodeEncodeError as exc:
            self.fail(f"score_route.py should stay ASCII-only for portability: {exc}")

    def test_profile_schema_is_valid_json(self):
        schema = json.loads(PROFILE_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Student Profile")
        self.assertIn("target_role", schema["required"])

    def test_profile_schema_accepts_array_and_string_list_inputs(self):
        schema = json.loads(PROFILE_SCHEMA.read_text(encoding="utf-8"))
        base_profile = {
            "target_role": "AI Engineer",
            "weekly_study_time": "5-8 hours/week",
            "timeline": "8 weeks",
            "resume_status": "weak",
            "coding_level": "beginner",
        }
        array_profile = {
            **base_profile,
            "current_skills": ["Python", "Git"],
            "current_projects": [],
            "weak_areas": ["resume", "project"],
        }
        string_profile = {
            **base_profile,
            "current_skills": "Python、Git，PyTorch",
            "current_projects": "unfinished RAG project；FastAPI model API",
            "weak_areas": "resume；project polish",
        }

        validate_schema_subset(array_profile, schema)
        validate_schema_subset(string_profile, schema)

    def test_profile_schema_rejects_invalid_list_field_types(self):
        schema = json.loads(PROFILE_SCHEMA.read_text(encoding="utf-8"))
        profile = {
            "target_role": "AI Engineer",
            "weekly_study_time": 8,
            "timeline": "8 weeks",
            "resume_status": "weak",
            "coding_level": "beginner",
            "current_skills": 42,
        }
        with self.assertRaisesRegex(AssertionError, r"current_skills.*oneOf"):
            validate_schema_subset(profile, schema)

    def test_audit_schema_is_valid_json(self):
        schema = json.loads((ROOT / "assets" / "audit_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Audit Payload")
        self.assertIn("audit_schema_version", schema["required"])
        self.assertIn("audit_item", schema["$defs"])

    def test_compact_audit_schema_is_valid_json(self):
        schema = json.loads((ROOT / "assets" / "compact_audit_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Compact Audit Payload")
        self.assertIn("compact_audit_schema_version", schema["required"])
        self.assertIn("compact_audit_item", schema["$defs"])

    def test_chinese_markdown_locale_is_valid_json(self):
        locale = json.loads((ROOT / "assets" / "markdown_zh_CN.json").read_text(encoding="utf-8"))
        self.assertEqual(locale["title"], "SkillGap Navigator \u4e2d\u6587\u8def\u7ebf")
        self.assertEqual(len(locale["sections"]), 9)
        self.assertIn("radar", locale["table_headers"])
        self.assertIn("Git + GitHub workflow", locale["skill_names"])
        self.assertIn("One RAG project with evaluation", locale["skill_details"])
        self.assertIn("ai_engineer", locale["project_playbooks"])

    def test_model_health_schema_is_valid_json(self):
        schema = json.loads((ROOT / "assets" / "model_health_schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Model Health Payload")
        self.assertIn("model_health_schema_version", schema["required"])
        self.assertIn("health_gate_failures", schema["required"])
        self.assertIn("progress_signal_health", schema["required"])
        self.assertIn("progress_phrase_matrix_health", schema["required"])
        self.assertIn("progress_update_corpus_health", schema["required"])
        self.assertIn("progress_taxonomy_alignment_health", schema["required"])
        self.assertIn("role_seed_coverage", schema["$defs"])
        self.assertIn("progress_signal_health", schema["$defs"])
        self.assertIn("progress_phrase_matrix_health", schema["$defs"])
        self.assertIn("progress_phrase_matrix_case_health", schema["$defs"])
        self.assertIn("progress_phrase_coverage_target", schema["$defs"])
        self.assertIn("progress_phrase_signal_mismatch", schema["$defs"])
        self.assertIn("progress_signal_result", schema["$defs"])
        self.assertIn("progress_update_corpus_health", schema["$defs"])
        self.assertIn("progress_update_corpus_case_health", schema["$defs"])
        self.assertIn("progress_taxonomy_alignment_health", schema["$defs"])
        self.assertIn("health_gate_failure", schema["$defs"])
        self.assertIn("progress_false_positive_filter", schema["$defs"])
        self.assertIn("progress_marker_risk", schema["$defs"])
        self.assertIn("progress_marker_overlap", schema["$defs"])
        self.assertIn("progress_distribution_warning", schema["$defs"])
        distribution_warning_codes = schema["$defs"]["progress_distribution_warning"]["properties"]["warning_code"][
            "enum"
        ]
        self.assertIn("phrase_matrix_distribution:language_dominance", distribution_warning_codes)
        self.assertIn("phrase_matrix_distribution:signal_family_dominance", distribution_warning_codes)
        gate_failure_required = schema["$defs"]["health_gate_failure"]["required"]
        self.assertIn("component", gate_failure_required)
        self.assertIn("validation_status", gate_failure_required)
        self.assertIn("severity", gate_failure_required)
        self.assertIn("owner_hint", gate_failure_required)
        self.assertIn("affected_paths", gate_failure_required)
        self.assertIn("affected_refs", gate_failure_required)
        self.assertIn("affected_case_names", gate_failure_required)
        self.assertIn("remediation_actions", gate_failure_required)
        self.assertIn("error_count", gate_failure_required)
        self.assertIn("errors", gate_failure_required)
        gate_failure_components = schema["$defs"]["health_gate_failure"]["properties"]["component"]["enum"]
        self.assertIn("route_model", gate_failure_components)
        self.assertIn("progress_signal_health", gate_failure_components)
        self.assertIn("progress_phrase_matrix_health", gate_failure_components)
        self.assertIn("progress_update_corpus_health", gate_failure_components)
        self.assertIn("progress_taxonomy_alignment_health", gate_failure_components)
        gate_failure_severities = schema["$defs"]["health_gate_failure"]["properties"]["severity"]["enum"]
        self.assertIn("critical", gate_failure_severities)
        self.assertIn("high", gate_failure_severities)
        gate_failure_owner_hints = schema["$defs"]["health_gate_failure"]["properties"]["owner_hint"]["enum"]
        self.assertIn("route_model", gate_failure_owner_hints)
        self.assertIn("progress_signal_model", gate_failure_owner_hints)
        self.assertIn("progress_phrase_matrix", gate_failure_owner_hints)
        self.assertIn("progress_update_corpus", gate_failure_owner_hints)
        self.assertIn("taxonomy_alignment", gate_failure_owner_hints)
        gate_failure_paths = schema["$defs"]["health_gate_failure"]["properties"]["affected_paths"]["items"]["enum"]
        self.assertIn("assets/route_model.json", gate_failure_paths)
        self.assertIn("assets/progress_signal_model.json", gate_failure_paths)
        self.assertIn("assets/progress_phrase_matrix.json", gate_failure_paths)
        self.assertIn("assets/progress_update_corpus.json", gate_failure_paths)
        gate_failure_ref_pattern = schema["$defs"]["health_gate_failure"]["properties"]["affected_refs"]["items"][
            "pattern"
        ]
        self.assertRegex("assets/route_model.json#/", gate_failure_ref_pattern)
        self.assertRegex("assets/progress_signal_model.json#/schema_version", gate_failure_ref_pattern)
        self.assertRegex("assets/progress_phrase_matrix.json#/cases/0", gate_failure_ref_pattern)
        self.assertRegex("assets/progress_phrase_matrix.json#/taxonomy/languages/0", gate_failure_ref_pattern)
        self.assertRegex("assets/progress_update_corpus.json#/cases/12", gate_failure_ref_pattern)
        affected_case_names = schema["$defs"]["health_gate_failure"]["properties"]["affected_case_names"]
        self.assertEqual(affected_case_names["type"], "array")
        self.assertEqual(affected_case_names["items"]["type"], "string")
        self.assertEqual(affected_case_names["items"]["minLength"], 1)
        self.assertIn("health_gate_remediation_action", schema["$defs"])
        remediation_action = schema["$defs"]["health_gate_remediation_action"]
        self.assertEqual(
            remediation_action["required"],
            ["action_code", "target_ref", "summary"],
        )
        remediation_action_codes = remediation_action["properties"]["action_code"]["enum"]
        self.assertIn("route_model:fix_contract", remediation_action_codes)
        self.assertIn("progress_signal_model:fix_contract", remediation_action_codes)
        self.assertIn("progress_phrase_matrix:fix_contract", remediation_action_codes)
        self.assertIn("progress_update_corpus:fix_contract", remediation_action_codes)
        self.assertIn("taxonomy_alignment:sync_taxonomy", remediation_action_codes)
        self.assertEqual(
            remediation_action["properties"]["target_ref"]["pattern"],
            gate_failure_ref_pattern,
        )
        progress_signal_required = schema["$defs"]["progress_signal_health"]["required"]
        self.assertIn("marker_overlap_count", progress_signal_required)
        self.assertIn("marker_overlaps", progress_signal_required)
        phrase_health_required = schema["$defs"]["progress_phrase_matrix_health"]["required"]
        self.assertIn("phrase_count", phrase_health_required)
        self.assertIn("rendered_phrase_count", phrase_health_required)
        self.assertIn("taxonomy_language_count", phrase_health_required)
        self.assertIn("taxonomy_languages", phrase_health_required)
        self.assertIn("taxonomy_signal_family_count", phrase_health_required)
        self.assertIn("taxonomy_signal_families", phrase_health_required)
        self.assertIn("coverage_target_count", phrase_health_required)
        self.assertIn("coverage_gap_count", phrase_health_required)
        self.assertIn("coverage_targets", phrase_health_required)
        self.assertIn("coverage_gaps", phrase_health_required)
        self.assertIn("distribution_warning_count", phrase_health_required)
        self.assertIn("distribution_warnings", phrase_health_required)
        self.assertIn("rendered_signal_mismatch_count", phrase_health_required)
        self.assertIn("rendered_signal_mismatches", phrase_health_required)
        coverage_target_required = schema["$defs"]["progress_phrase_coverage_target"]["required"]
        self.assertIn("missing_count", coverage_target_required)
        self.assertIn("target_code", coverage_target_required)
        corpus_health_required = schema["$defs"]["progress_update_corpus_health"]["required"]
        self.assertIn("language_counts", corpus_health_required)
        self.assertIn("case_type_counts", corpus_health_required)
        self.assertIn("signal_family_counts", corpus_health_required)
        self.assertIn("distribution_warning_count", corpus_health_required)
        self.assertIn("distribution_warnings", corpus_health_required)
        taxonomy_alignment_required = schema["$defs"]["progress_taxonomy_alignment_health"]["required"]
        self.assertIn("alignment_gap_count", taxonomy_alignment_required)
        self.assertIn("phrase_languages", taxonomy_alignment_required)
        self.assertIn("corpus_languages", taxonomy_alignment_required)
        self.assertIn("missing_corpus_languages", taxonomy_alignment_required)
        self.assertIn("extra_corpus_languages", taxonomy_alignment_required)
        self.assertIn("phrase_signal_families", taxonomy_alignment_required)
        self.assertIn("corpus_signal_families", taxonomy_alignment_required)
        self.assertIn("missing_corpus_signal_families", taxonomy_alignment_required)
        self.assertIn("extra_corpus_signal_families", taxonomy_alignment_required)
        case_health_required = schema["$defs"]["progress_update_corpus_case_health"]["required"]
        self.assertIn("language", case_health_required)
        self.assertIn("case_type", case_health_required)
        self.assertIn("signal_family", case_health_required)
        case_type_enum = schema["$defs"]["progress_update_corpus_case_health"]["properties"]["case_type"]["enum"]
        self.assertIn("negated_clean", case_type_enum)
        self.assertIn("marker_before_negation_clean", case_type_enum)

    def test_model_health_gate_failure_affected_refs_resolve_to_assets(self):
        module = load_score_route_module()
        payloads = []

        route_model = copy.deepcopy(module._ROUTE_MODEL)
        route_model["skills"][0]["stage"] = "portfolio"
        payloads.append(module.route_model_health_payload(route_model))

        progress_model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
        progress_model["schema_version"] = 999
        payloads.append(module.route_model_health_payload(module._ROUTE_MODEL, progress_signal_model=progress_model))

        phrase_matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))
        phrase_matrix["cases"][0]["phrases"] = ["I am behind schedule"]
        payloads.append(module.route_model_health_payload(module._ROUTE_MODEL, progress_phrase_matrix=phrase_matrix))

        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        corpus["cases"][0]["expected_signals"]["behind"] = False
        payloads.append(module.route_model_health_payload(module._ROUTE_MODEL, progress_update_corpus=corpus))

        taxonomy_corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        taxonomy_corpus["cases"] = [case for case in taxonomy_corpus["cases"] if case["language"] == "en"]
        payloads.append(module.route_model_health_payload(module._ROUTE_MODEL, progress_update_corpus=taxonomy_corpus))

        refs_by_payload = []
        for payload in payloads:
            self.assertEqual(payload["validation_status"], "fail")
            refs = [
                ref
                for failure in payload["health_gate_failures"]
                for ref in failure["affected_refs"]
            ]
            self.assertTrue(refs)
            refs_by_payload.append(tuple(refs))
            for failure in payload["health_gate_failures"]:
                self.assertEqual(
                    [action["target_ref"] for action in failure["remediation_actions"]],
                    failure["affected_refs"],
                )
                self.assertTrue(all(action["summary"] for action in failure["remediation_actions"]))
            for ref in refs:
                with self.subTest(ref=ref):
                    asset_path, pointer = ref.split("#", 1)
                    self.assertIn(asset_path, REF_ASSETS)
                    document = json.loads(REF_ASSETS[asset_path].read_text(encoding="utf-8"))
                    resolve_json_pointer(document, pointer)

        flattened_refs = {ref for refs in refs_by_payload for ref in refs}
        self.assertIn("assets/route_model.json#/", flattened_refs)
        self.assertIn("assets/progress_signal_model.json#/schema_version", flattened_refs)
        self.assertIn("assets/progress_phrase_matrix.json#/cases", flattened_refs)
        self.assertIn("assets/progress_update_corpus.json#/cases/0", flattened_refs)
        self.assertIn("assets/progress_phrase_matrix.json#/taxonomy", flattened_refs)
        self.assertIn("assets/progress_update_corpus.json#/cases", flattened_refs)

    def test_route_model_is_valid_json(self):
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        self.assertEqual(model["schema_version"], 1)
        self.assertIn("role_labels", model)
        self.assertIn("evidence_sources", model)
        self.assertIn("evidence_source_metadata", model)
        self.assertIn("skills", model)
        self.assertIn("role_seeds", model)

    def test_route_model_schema_is_valid_json(self):
        schema = json.loads(ROUTE_MODEL_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Route Model")
        self.assertIn("skill", schema["$defs"])
        self.assertIn("evidence_metadata", schema["$defs"])

    def test_progress_signal_model_schema_is_valid_json(self):
        schema = json.loads(PROGRESS_SIGNAL_MODEL_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Progress Signal Model")
        self.assertIn("behind_markers", schema["required"])
        self.assertIn("marker_groups", schema["required"])
        self.assertIn("false_positive_suffix_patterns", schema["required"])
        self.assertIn("marker_group", schema["$defs"])
        self.assertIn("examples", schema["$defs"]["marker_group"]["required"])
        self.assertIn("english_negation_prefix_pattern", schema["required"])

    def test_progress_signal_model_matches_schema_subset(self):
        model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
        schema = json.loads(PROGRESS_SIGNAL_MODEL_SCHEMA.read_text(encoding="utf-8"))
        validate_schema_subset(model, schema)

    def test_progress_phrase_matrix_schema_is_valid_json(self):
        schema = json.loads(PROGRESS_PHRASE_MATRIX_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Progress Phrase Matrix")
        self.assertIn("templates", schema["required"])
        self.assertIn("taxonomy", schema["required"])
        self.assertIn("coverage_targets", schema["required"])
        self.assertIn("cases", schema["required"])
        self.assertIn("progress_phrase_taxonomy", schema["$defs"])
        self.assertIn("progress_phrase_coverage_targets", schema["$defs"])
        self.assertIn("progress_phrase_language_coverage_target", schema["$defs"])
        self.assertIn("progress_phrase_signal_family_coverage_target", schema["$defs"])
        self.assertIn("progress_phrase_case", schema["$defs"])
        self.assertIn("progress_update_signals", schema["$defs"])
        taxonomy_required = schema["$defs"]["progress_phrase_taxonomy"]["required"]
        self.assertIn("languages", taxonomy_required)
        self.assertIn("signal_families", taxonomy_required)
        coverage_required = schema["$defs"]["progress_phrase_coverage_targets"]["required"]
        self.assertIn("languages", coverage_required)
        self.assertIn("signal_families", coverage_required)
        case_required = schema["$defs"]["progress_phrase_case"]["required"]
        self.assertIn("language", case_required)
        self.assertIn("signal_family", case_required)
        self.assertIn("phrases", case_required)

    def test_progress_phrase_matrix_matches_schema_subset(self):
        matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))
        schema = json.loads(PROGRESS_PHRASE_MATRIX_SCHEMA.read_text(encoding="utf-8"))
        validate_schema_subset(matrix, schema)

    def test_progress_phrase_matrix_schema_rejects_invalid_cases(self):
        schema = json.loads(PROGRESS_PHRASE_MATRIX_SCHEMA.read_text(encoding="utf-8"))
        matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))

        invalid_name = copy.deepcopy(matrix)
        invalid_name["cases"][0]["name"] = "Bad Name"
        with self.assertRaisesRegex(AssertionError, r"name should match pattern"):
            validate_schema_subset(invalid_name, schema)

        missing_template_token = copy.deepcopy(matrix)
        missing_template_token["templates"]["en"] = "Progress update without token."
        with self.assertRaisesRegex(AssertionError, r"templates\.en should match pattern"):
            validate_schema_subset(missing_template_token, schema)

        invalid_taxonomy_language = copy.deepcopy(matrix)
        invalid_taxonomy_language["taxonomy"]["languages"][0] = "mixed"
        with self.assertRaisesRegex(AssertionError, r"taxonomy\.languages"):
            validate_schema_subset(invalid_taxonomy_language, schema)

        invalid_coverage_language = copy.deepcopy(matrix)
        invalid_coverage_language["coverage_targets"]["languages"][0]["value"] = "mixed"
        with self.assertRaisesRegex(AssertionError, r"value should be one of"):
            validate_schema_subset(invalid_coverage_language, schema)

        invalid_coverage_minimum = copy.deepcopy(matrix)
        invalid_coverage_minimum["coverage_targets"]["signal_families"][0]["minimum_phrases"] = 0
        with self.assertRaisesRegex(AssertionError, r"minimum_phrases should be greater than or equal to 1"):
            validate_schema_subset(invalid_coverage_minimum, schema)

        invalid_signal_family = copy.deepcopy(matrix)
        invalid_signal_family["cases"][0]["signal_family"] = "other"
        with self.assertRaisesRegex(AssertionError, r"signal_family should be one of"):
            validate_schema_subset(invalid_signal_family, schema)

        empty_phrases = copy.deepcopy(matrix)
        empty_phrases["cases"][0]["phrases"] = []
        with self.assertRaisesRegex(AssertionError, r"phrases should contain at least 1 item"):
            validate_schema_subset(empty_phrases, schema)

    def test_progress_phrase_matrix_loader_rejects_invalid_coverage_targets(self):
        module = load_score_route_module()
        invalid_cases = [
            (
                "missing_taxonomy",
                "taxonomy must be an object",
                lambda matrix: matrix.pop("taxonomy"),
            ),
            (
                "duplicate_taxonomy_language",
                "taxonomy.languages.*duplicate",
                lambda matrix: matrix["taxonomy"]["languages"].append(matrix["taxonomy"]["languages"][0]),
            ),
            (
                "unsupported_taxonomy_language",
                "taxonomy.languages.*unsupported",
                lambda matrix: matrix["taxonomy"]["languages"].append("jp"),
            ),
            (
                "missing_taxonomy_signal_family",
                "taxonomy.signal_families missing required value",
                lambda matrix: matrix["taxonomy"]["signal_families"].pop(),
            ),
            (
                "missing_coverage_targets",
                "coverage_targets must be an object",
                lambda matrix: matrix.pop("coverage_targets"),
            ),
            (
                "duplicate_language_target",
                "coverage_targets.languages.*duplicate",
                lambda matrix: matrix["coverage_targets"]["languages"].append(
                    copy.deepcopy(matrix["coverage_targets"]["languages"][0])
                ),
            ),
            (
                "missing_signal_family_target",
                "coverage_targets.signal_families missing target",
                lambda matrix: matrix["coverage_targets"]["signal_families"].pop(),
            ),
            (
                "invalid_minimum_type",
                "minimum_phrases must be an integer",
                lambda matrix: matrix["coverage_targets"]["languages"][0].update({"minimum_phrases": True}),
            ),
            (
                "coverage_language_outside_taxonomy",
                "coverage_targets.languages.*invalid",
                lambda matrix: matrix["coverage_targets"]["languages"][1].update({"value": "jp"}),
            ),
        ]

        for case_name, message, mutate in invalid_cases:
            with self.subTest(case=case_name):
                matrix = json.loads(PROGRESS_PHRASE_MATRIX.read_text(encoding="utf-8"))
                mutate(matrix)
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "progress_phrase_matrix.json"
                    path.write_text(json.dumps(matrix), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, message):
                        module.load_progress_phrase_matrix(path)

    def test_progress_update_corpus_schema_is_valid_json(self):
        schema = json.loads(PROGRESS_UPDATE_CORPUS_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Progress Update Corpus")
        self.assertIn("cases", schema["required"])
        self.assertIn("progress_update_case", schema["$defs"])
        self.assertIn("progress_update_signals", schema["$defs"])
        case_required = schema["$defs"]["progress_update_case"]["required"]
        self.assertIn("language", case_required)
        self.assertIn("case_type", case_required)
        self.assertIn("signal_family", case_required)
        case_type_enum = schema["$defs"]["progress_update_case"]["properties"]["case_type"]["enum"]
        self.assertIn("negated_clean", case_type_enum)
        self.assertIn("marker_before_negation_clean", case_type_enum)

    def test_progress_update_corpus_matches_schema_subset(self):
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))
        schema = json.loads(PROGRESS_UPDATE_CORPUS_SCHEMA.read_text(encoding="utf-8"))
        validate_schema_subset(corpus, schema)

    def test_progress_update_corpus_schema_rejects_invalid_cases(self):
        schema = json.loads(PROGRESS_UPDATE_CORPUS_SCHEMA.read_text(encoding="utf-8"))
        corpus = json.loads(PROGRESS_UPDATE_CORPUS.read_text(encoding="utf-8"))

        invalid_name = copy.deepcopy(corpus)
        invalid_name["cases"][0]["name"] = "Bad Name"
        with self.assertRaisesRegex(AssertionError, r"name should match pattern"):
            validate_schema_subset(invalid_name, schema)

        missing_signal = copy.deepcopy(corpus)
        missing_signal["cases"][0]["expected_signals"].pop("behind")
        with self.assertRaisesRegex(AssertionError, r"expected_signals\.behind is required"):
            validate_schema_subset(missing_signal, schema)

        unknown_warning_code = copy.deepcopy(corpus)
        unknown_warning_code["cases"][0]["expected_warning_codes"].append("progress_update:other")
        with self.assertRaisesRegex(AssertionError, r"should be one of"):
            validate_schema_subset(unknown_warning_code, schema)

        invalid_language = copy.deepcopy(corpus)
        invalid_language["cases"][0]["language"] = "mixed"
        with self.assertRaisesRegex(AssertionError, r"language should be one of"):
            validate_schema_subset(invalid_language, schema)

        invalid_case_type = copy.deepcopy(corpus)
        invalid_case_type["cases"][0]["case_type"] = "other"
        with self.assertRaisesRegex(AssertionError, r"case_type should be one of"):
            validate_schema_subset(invalid_case_type, schema)

        invalid_signal_family = copy.deepcopy(corpus)
        invalid_signal_family["cases"][0]["signal_family"] = "other"
        with self.assertRaisesRegex(AssertionError, r"signal_family should be one of"):
            validate_schema_subset(invalid_signal_family, schema)

        short_progress_update = copy.deepcopy(corpus)
        short_progress_update["cases"][0]["progress_update"] = "too short"
        with self.assertRaisesRegex(AssertionError, r"progress_update should be at least 40 character"):
            validate_schema_subset(short_progress_update, schema)

    def test_progress_signal_model_loader_rejects_invalid_data(self):
        module = load_score_route_module()
        invalid_cases = [
            (
                "duplicate_marker",
                "duplicate markers",
                lambda model: model["behind_markers"].append(model["behind_markers"][0]),
            ),
            (
                "invalid_regex",
                "invalid regex",
                lambda model: model.update({"english_negation_prefix_pattern": "["}),
            ),
            (
                "uppercase_marker",
                "must be lowercase",
                lambda model: model["cuda_markers"].append("GPU"),
            ),
            (
                "missing_group_marker",
                "marker_groups do not match behind_markers",
                lambda model: model["marker_groups"][0]["markers"].pop(),
            ),
            (
                "unknown_group_language",
                "language is invalid",
                lambda model: model["marker_groups"][0].update({"language": "jp"}),
            ),
            (
                "missing_group_examples",
                "examples must be a non-empty list",
                lambda model: model["marker_groups"][0].pop("examples"),
            ),
            (
                "group_example_without_marker",
                "must contain a group marker",
                lambda model: model["marker_groups"][0].update({"examples": ["all work is fine"]}),
            ),
            (
                "unknown_false_positive_marker",
                "false_positive_suffix_patterns marker is unknown",
                lambda model: model["false_positive_suffix_patterns"].update({"after": [r"\s+hours\b"]}),
            ),
            (
                "invalid_false_positive_regex",
                "false_positive_suffix_patterns.*invalid regex",
                lambda model: model["false_positive_suffix_patterns"]["behind"].append("["),
            ),
            (
                "empty_false_positive_patterns",
                "false_positive_suffix_patterns.*must be a non-empty list",
                lambda model: model["false_positive_suffix_patterns"].update({"behind": []}),
            ),
        ]

        for case_name, message, mutate in invalid_cases:
            with self.subTest(case=case_name):
                model = json.loads(PROGRESS_SIGNAL_MODEL.read_text(encoding="utf-8"))
                mutate(model)
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "progress_signal_model.json"
                    path.write_text(json.dumps(model), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, message):
                        module.load_progress_signal_model(path)

    def test_validation_schema_is_valid_json(self):
        schema = json.loads(VALIDATION_SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "SkillGap Navigator Validation Payload")
        self.assertIn("validation_schema_version", schema["required"])
        self.assertEqual(schema["properties"]["validation_schema_version"]["const"], 2)
        self.assertIn("progress_update_signals", schema["properties"])
        self.assertIn("error_codes", schema["required"])
        self.assertIn("warning_codes", schema["required"])

    def test_validation_code_reference_covers_runtime_codes(self):
        module = load_score_route_module()
        schema = json.loads(VALIDATION_SCHEMA.read_text(encoding="utf-8"))
        reference = VALIDATION_CODES.read_text(encoding="utf-8")
        contract = {
            "missing_required": list(module.REQUIRED_FIELDS),
            "missing_recommended": list(module.RECOMMENDED_FIELDS),
            "invalid_fields": ["weekly_study_time"],
        }
        flags = schema["properties"]["profile_flags"]["items"]["enum"]
        progress_signals = {"present": True, "behind": True, "cuda_detour": True}
        codes = [
            *module.validation_error_codes(contract),
            *module.validation_warning_codes(contract, flags, progress_signals),
        ]

        self.assertIn("validation_schema_version: 2", reference)
        for code in codes:
            with self.subTest(code=code):
                self.assertIn(f"`{code}`", reference)

    def test_route_model_matches_schema_subset(self):
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        schema = json.loads(ROUTE_MODEL_SCHEMA.read_text(encoding="utf-8"))
        validate_schema_subset(model, schema)

    def test_route_model_schema_rejects_invalid_stage_and_extra_fields(self):
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        schema = json.loads(ROUTE_MODEL_SCHEMA.read_text(encoding="utf-8"))

        invalid_stage = copy.deepcopy(model)
        invalid_stage["skills"][0]["stage"] = "portfolio"
        with self.assertRaisesRegex(AssertionError, "should be one of"):
            validate_schema_subset(invalid_stage, schema)

        extra_field = copy.deepcopy(model)
        extra_field["skills"][0]["shortcut"] = "learn it later"
        with self.assertRaisesRegex(AssertionError, "unexpected field"):
            validate_schema_subset(extra_field, schema)

        zero_impact = copy.deepcopy(model)
        zero_impact["skills"][0]["impact"] = 0
        with self.assertRaisesRegex(AssertionError, "greater than"):
            validate_schema_subset(zero_impact, schema)

        high_impact = copy.deepcopy(model)
        high_impact["skills"][0]["impact"] = 8
        with self.assertRaisesRegex(AssertionError, "less than or equal"):
            validate_schema_subset(high_impact, schema)

        high_role_weight = copy.deepcopy(model)
        high_role_weight["skills"][0]["roles"]["ai_engineer"] = 8
        with self.assertRaisesRegex(AssertionError, "less than or equal"):
            validate_schema_subset(high_role_weight, schema)

    def test_route_model_references_are_consistent(self):
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        supported_roles = set(model["role_labels"])
        evidence_sources = set(model["evidence_sources"])
        evidence_source_metadata = model["evidence_source_metadata"]
        skill_names = {skill["name"] for skill in model["skills"]}
        allowed_source_types = {
            "official_occupational_profile",
            "career_readiness_framework",
            "internal_route_heuristic",
        }
        required_metadata_fields = {
            "source_type",
            "source_title",
            "source_ref",
            "reviewed_on",
            "calibration_note",
        }
        required_skill_fields = {
            "name",
            "hours",
            "impact",
            "roles",
            "tags",
            "evidence_refs",
            "stage",
            "why",
            "first_action",
            "proof",
            "regret",
        }

        self.assertEqual(set(model["project_playbooks"]), supported_roles)
        self.assertEqual(set(model["role_seeds"]), supported_roles)
        self.assertTrue(set(model["role_aliases"].values()).issubset(supported_roles))
        self.assertGreaterEqual(len(evidence_sources), 10)
        self.assertEqual(set(evidence_source_metadata), evidence_sources)

        for source, metadata in evidence_source_metadata.items():
            with self.subTest(evidence_source=source):
                self.assertTrue(required_metadata_fields.issubset(metadata))
                self.assertIn(metadata["source_type"], allowed_source_types)
                self.assertRegex(metadata["reviewed_on"], r"^\d{4}-\d{2}-\d{2}$")
                for field in required_metadata_fields:
                    self.assertTrue(str(metadata[field]).strip())

        for skill in model["skills"]:
            with self.subTest(skill=skill["name"]):
                self.assertTrue(required_skill_fields.issubset(skill))
                self.assertGreater(skill["hours"], 0)
                self.assertGreater(skill["impact"], 0)
                self.assertEqual(set(skill["roles"]), supported_roles)
                self.assertIsInstance(skill["tags"], list)
                self.assertTrue(skill["evidence_refs"])
                self.assertTrue(set(skill["evidence_refs"]).issubset(evidence_sources))
                self.assertIn(skill["stage"], {"screening", "interview", "project", "application", "defer"})

        for role, seed_skills in model["role_seeds"].items():
            with self.subTest(role=role):
                self.assertTrue(seed_skills)
                self.assertTrue(set(seed_skills).issubset(skill_names))

    def test_cross_role_alias_containment_prefers_longest_match(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        aliases = model["role_aliases"]
        overlaps = []
        for shorter_alias, shorter_role in aliases.items():
            for longer_alias, longer_role in aliases.items():
                if shorter_alias == longer_alias or shorter_role == longer_role:
                    continue
                if shorter_alias in longer_alias:
                    overlaps.append((shorter_alias, shorter_role, longer_alias, longer_role))

        match_lengths = [len(alias) for alias, _ in module.ROLE_ALIAS_SUBSTRING_MATCHES]
        self.assertEqual(match_lengths, sorted(match_lengths, reverse=True))
        self.assertGreaterEqual(len(overlaps), 2)
        for shorter_alias, shorter_role, longer_alias, longer_role in overlaps:
            with self.subTest(shorter_alias=shorter_alias, longer_alias=longer_alias):
                self.assertGreater(len(longer_alias), len(shorter_alias))
                self.assertNotEqual(shorter_role, longer_role)
                self.assertEqual(module.canonical_role(f"target {longer_alias} now"), longer_role)

    def test_role_aliases_are_unique_after_runtime_normalization(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        normalized_aliases = {}
        for alias, role in model["role_aliases"].items():
            normalized = module.normalize_role_text(alias)
            with self.subTest(alias=alias):
                self.assertTrue(normalized)
                self.assertNotIn(normalized, normalized_aliases)
                self.assertEqual(module.ROLE_ALIASES[normalized], role)
            normalized_aliases[normalized] = (alias, role)
        self.assertEqual(len(module.ROLE_ALIASES), len(model["role_aliases"]))

    def test_route_model_loader_rejects_unknown_seed_skill(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        model["role_seeds"]["ai_engineer"].append("Imaginary Skill")

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "route_model.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "unknown skills"):
                module.load_route_model(path)

    def test_route_model_loader_rejects_missing_role_weight(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        model["skills"][0]["roles"].pop("ai_engineer")

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "route_model.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "roles must cover every supported role"):
                module.load_route_model(path)

    def test_route_model_loader_rejects_missing_evidence_refs(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        model["skills"][0].pop("evidence_refs")

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "route_model.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "missing fields"):
                module.load_route_model(path)

    def test_route_model_loader_rejects_unknown_evidence_ref(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        model["skills"][0]["evidence_refs"].append("imaginary_source")

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "route_model.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "unknown evidence refs"):
                module.load_route_model(path)

    def test_route_model_loader_rejects_missing_evidence_metadata(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        model["evidence_source_metadata"].pop("repo_screening")

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "route_model.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "missing sources"):
                module.load_route_model(path)

    def test_route_model_loader_rejects_invalid_evidence_metadata_date(self):
        module = load_score_route_module()
        model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
        model["evidence_source_metadata"]["repo_screening"]["reviewed_on"] = "June 2026"

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "route_model.json"
            path.write_text(json.dumps(model), encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "reviewed_on must use YYYY-MM-DD"):
                module.load_route_model(path)

    def test_route_model_loader_rejects_out_of_range_weights(self):
        module = load_score_route_module()

        invalid_cases = [
            ("impact", "impact must be <= 5", lambda model: model["skills"][0].update({"impact": 8})),
            (
                "role_weight",
                "weight must be between 0 and 5",
                lambda model: model["skills"][0]["roles"].update({"ai_engineer": 8}),
            ),
        ]

        for case_name, message, mutate in invalid_cases:
            with self.subTest(case=case_name):
                model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
                mutate(model)
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "route_model.json"
                    path.write_text(json.dumps(model), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, message):
                        module.load_route_model(path)

    def test_route_model_loader_rejects_suspicious_weight_patterns(self):
        module = load_score_route_module()

        def set_roles(skill, value):
            skill["roles"] = {role: value for role in skill["roles"]}

        invalid_cases = [
            (
                "all_low_non_defer",
                "must have at least one role relevance >= 3",
                lambda model: set_roles(model["skills"][0], 2.5),
            ),
            (
                "high_defer",
                "defer skill CUDA fundamentals must not have role relevance > 3",
                lambda model: model["skills"][16]["roles"].update({"backend_ai_engineer": 4.0}),
            ),
            (
                "flat_project",
                "role relevance is suspiciously flat for project stage",
                lambda model: set_roles(model["skills"][4], 3.5),
            ),
            (
                "all_high_interview",
                "role relevance is suspiciously high for every role",
                lambda model: set_roles(model["skills"][2], 4.0),
            ),
            (
                "fake_productivity_not_defer",
                "with fake_productivity tag must use defer stage",
                lambda model: model["skills"][17].update({"stage": "interview"}),
            ),
        ]

        for case_name, message, mutate in invalid_cases:
            with self.subTest(case=case_name):
                model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
                mutate(model)
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "route_model.json"
                    path.write_text(json.dumps(model), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, message):
                        module.load_route_model(path)

    def test_route_model_loader_rejects_seed_alignment_mistakes(self):
        module = load_score_route_module()

        invalid_cases = [
            (
                "low_seed_relevance",
                "role_seeds.llm_algorithm_intern skill Git \\+ GitHub workflow relevance must be >= 3",
                lambda model: model["skills"][0]["roles"].update({"llm_algorithm_intern": 2.0}),
            ),
            (
                "defer_seed",
                "role_seeds.ai_engineer cannot use defer skill: CUDA fundamentals",
                lambda model: model["role_seeds"]["ai_engineer"].append("CUDA fundamentals"),
            ),
            (
                "fake_productivity_seed",
                "role_seeds.ai_engineer cannot use fake_productivity skill: Deep theory proofs",
                lambda model: model["role_seeds"]["ai_engineer"].append("Deep theory proofs"),
            ),
        ]

        for case_name, message, mutate in invalid_cases:
            with self.subTest(case=case_name):
                model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
                mutate(model)
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "route_model.json"
                    path.write_text(json.dumps(model), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, message):
                        module.load_route_model(path)

    def test_route_model_loader_rejects_seed_coverage_mistakes(self):
        module = load_score_route_module()

        invalid_cases = [
            (
                "missing_screening",
                "role_seeds.ai_product_manager must include a screening seed",
                lambda model: model["role_seeds"]["ai_product_manager"].remove("Resume rewrite around proof"),
            ),
            (
                "missing_application",
                "role_seeds.ai_engineer must include an application seed",
                lambda model: model["role_seeds"]["ai_engineer"].remove("Application system + outreach"),
            ),
            (
                "missing_project_or_interview",
                "role_seeds.ai_product_manager must include a project or interview seed",
                lambda model: model["role_seeds"].update(
                    {"ai_product_manager": ["Resume rewrite around proof", "Application system + outreach"]}
                ),
            ),
            (
                "low_evidence_diversity",
                "role_seeds.ai_product_manager must reference at least 5 evidence sources",
                lambda model: model["role_seeds"].update(
                    {
                        "ai_product_manager": [
                            "Product case study for AI PM",
                            "Resume rewrite around proof",
                            "Application system + outreach",
                        ]
                    }
                ),
            ),
            (
                "duplicate_seed",
                "role_seeds.ai_engineer has duplicate skills",
                lambda model: model["role_seeds"]["ai_engineer"].append("Git + GitHub workflow"),
            ),
        ]

        for case_name, message, mutate in invalid_cases:
            with self.subTest(case=case_name):
                model = json.loads(ROUTE_MODEL.read_text(encoding="utf-8"))
                mutate(model)
                with tempfile.TemporaryDirectory() as tmpdir:
                    path = Path(tmpdir) / "route_model.json"
                    path.write_text(json.dumps(model), encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, message):
                        module.load_route_model(path)


if __name__ == "__main__":
    unittest.main()

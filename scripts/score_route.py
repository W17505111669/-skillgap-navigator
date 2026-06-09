#!/usr/bin/env python3
"""Generate a high-ROI career route for SkillGap Navigator.

This script is deterministic on purpose. Codex should use it as a baseline,
then adapt the final answer with job descriptions, resume text, and user
context. Keep this file ASCII-only so it remains portable across terminals.
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROUTE_MODEL_PATH = Path(__file__).resolve().parents[1] / "assets" / "route_model.json"
PROGRESS_SIGNAL_MODEL_PATH = Path(__file__).resolve().parents[1] / "assets" / "progress_signal_model.json"
PROGRESS_PHRASE_MATRIX_PATH = Path(__file__).resolve().parents[1] / "assets" / "progress_phrase_matrix.json"
PROGRESS_UPDATE_CORPUS_PATH = Path(__file__).resolve().parents[1] / "assets" / "progress_update_corpus.json"
MARKDOWN_ZH_CN_PATH = Path(__file__).resolve().parents[1] / "assets" / "markdown_zh_CN.json"

FULL_AUDIT_P1_LIMIT = 10
FULL_AUDIT_DEFER_LIMIT = 8
COMPACT_AUDIT_P1_LIMIT = 8
COMPACT_AUDIT_DEFER_LIMIT = 6


REQUIRED_FIELDS = (
    "target_role",
    "weekly_study_time",
    "timeline",
    "resume_status",
    "coding_level",
)


RECOMMENDED_FIELDS = (
    "university",
    "major",
    "year",
    "gpa_level",
    "target_company_level",
    "current_skills",
    "current_projects",
    "weak_areas",
    "math_level",
    "english_level",
)


@dataclass(frozen=True)
class Skill:
    name: str
    hours: int
    impact: float
    roles: dict[str, float]
    tags: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    stage: str
    why: str
    first_action: str
    proof: str
    regret: str


def validate_route_model(model: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    allowed_stages = {"screening", "interview", "project", "application", "defer"}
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

    if model.get("schema_version") != 1:
        errors.append("schema_version must be 1")

    role_labels = model.get("role_labels")
    if not isinstance(role_labels, dict) or not role_labels:
        errors.append("role_labels must be a non-empty object")
        supported_roles: set[str] = set()
    else:
        supported_roles = {str(role) for role in role_labels}

    role_aliases = model.get("role_aliases")
    if not isinstance(role_aliases, dict):
        errors.append("role_aliases must be an object")
    elif supported_roles:
        unknown_alias_targets = sorted(
            {str(role) for role in role_aliases.values()} - supported_roles
        )
        if unknown_alias_targets:
            errors.append(f"role_aliases reference unknown roles: {unknown_alias_targets}")

    evidence_sources = model.get("evidence_sources")
    if not isinstance(evidence_sources, dict) or not evidence_sources:
        errors.append("evidence_sources must be a non-empty object")
        evidence_ids: set[str] = set()
    else:
        evidence_ids = {str(source) for source in evidence_sources}
        for source, description in evidence_sources.items():
            if not str(source).strip() or not str(description).strip():
                errors.append("evidence_sources keys and descriptions must be non-empty")

    evidence_source_metadata = model.get("evidence_source_metadata")
    if not isinstance(evidence_source_metadata, dict) or not evidence_source_metadata:
        errors.append("evidence_source_metadata must be a non-empty object")
    else:
        metadata_ids = {str(source) for source in evidence_source_metadata}
        if evidence_ids:
            missing_metadata = sorted(evidence_ids - metadata_ids)
            extra_metadata = sorted(metadata_ids - evidence_ids)
            if missing_metadata:
                errors.append(f"evidence_source_metadata missing sources: {missing_metadata}")
            if extra_metadata:
                errors.append(f"evidence_source_metadata has unknown sources: {extra_metadata}")
        for source, metadata in evidence_source_metadata.items():
            if not isinstance(metadata, dict):
                errors.append(f"evidence_source_metadata.{source} must be an object")
                continue
            missing_fields = sorted(required_metadata_fields - set(metadata))
            if missing_fields:
                errors.append(f"evidence_source_metadata.{source} missing fields: {missing_fields}")
            for field in required_metadata_fields:
                if field in metadata and not str(metadata[field]).strip():
                    errors.append(f"evidence_source_metadata.{source}.{field} must be non-empty")
            source_type = str(metadata.get("source_type", ""))
            if source_type and source_type not in allowed_source_types:
                errors.append(f"evidence_source_metadata.{source}.source_type is invalid: {source_type}")
            reviewed_on = str(metadata.get("reviewed_on", ""))
            if reviewed_on and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", reviewed_on):
                errors.append(f"evidence_source_metadata.{source}.reviewed_on must use YYYY-MM-DD")

    skills = model.get("skills")
    if not isinstance(skills, list) or not skills:
        errors.append("skills must be a non-empty list")
        skill_names: set[str] = set()
        skill_by_name: dict[str, dict[str, Any]] = {}
    else:
        skill_names = set()
        skill_by_name = {}
        for index, skill in enumerate(skills):
            if not isinstance(skill, dict):
                errors.append(f"skills[{index}] must be an object")
                continue
            name = str(skill.get("name", f"index {index}"))
            missing_fields = sorted(required_skill_fields - set(skill))
            if missing_fields:
                errors.append(f"skill {name} missing fields: {missing_fields}")
            if name in skill_names:
                errors.append(f"duplicate skill name: {name}")
            skill_names.add(name)
            skill_by_name[name] = skill
            try:
                hours = float(skill.get("hours", 0) or 0)
            except (TypeError, ValueError):
                hours = 0.0
            try:
                impact = float(skill.get("impact", 0) or 0)
            except (TypeError, ValueError):
                impact = 0.0
            if hours <= 0:
                errors.append(f"skill {name} hours must be positive")
            if impact <= 0:
                errors.append(f"skill {name} impact must be positive")
            elif impact > 5:
                errors.append(f"skill {name} impact must be <= 5")
            stage = str(skill.get("stage", ""))
            if stage not in allowed_stages:
                errors.append(f"skill {name} has invalid stage: {skill.get('stage')}")
            tags = skill.get("tags")
            if not isinstance(tags, list):
                errors.append(f"skill {name} tags must be a list")
                tag_set: set[str] = set()
            else:
                tag_set = {str(tag) for tag in tags}
            evidence_refs = skill.get("evidence_refs")
            if not isinstance(evidence_refs, list) or not evidence_refs:
                errors.append(f"skill {name} evidence_refs must be a non-empty list")
            else:
                unknown_refs = sorted({str(ref) for ref in evidence_refs} - evidence_ids)
                if unknown_refs:
                    errors.append(f"skill {name} references unknown evidence refs: {unknown_refs}")
            roles = skill.get("roles")
            if not isinstance(roles, dict):
                errors.append(f"skill {name} roles must be an object")
            elif supported_roles and set(roles) != supported_roles:
                errors.append(f"skill {name} roles must cover every supported role")
            elif isinstance(roles, dict):
                role_values: list[float] = []
                for role, weight in roles.items():
                    try:
                        role_weight = float(weight)
                    except (TypeError, ValueError):
                        errors.append(f"skill {name} role {role} weight must be numeric")
                        continue
                    if role_weight < 0 or role_weight > 5:
                        errors.append(f"skill {name} role {role} weight must be between 0 and 5")
                    role_values.append(role_weight)
                if len(role_values) == len(roles):
                    max_role_weight = max(role_values)
                    min_role_weight = min(role_values)
                    spread = max_role_weight - min_role_weight
                    average_role_weight = sum(role_values) / len(role_values)
                    if stage != "defer" and max_role_weight < 3:
                        errors.append(f"skill {name} must have at least one role relevance >= 3")
                    if stage == "defer" and max_role_weight > 3:
                        errors.append(f"defer skill {name} must not have role relevance > 3")
                    if stage == "defer" and average_role_weight > 2.5:
                        errors.append(f"defer skill {name} average role relevance must be <= 2.5")
                    if stage in {"project", "interview"} and spread < 0.75:
                        errors.append(f"skill {name} role relevance is suspiciously flat for {stage} stage")
                    if stage in {"project", "interview"} and min_role_weight >= 4:
                        errors.append(f"skill {name} role relevance is suspiciously high for every role")
                    if "fake_productivity" in tag_set and stage != "defer":
                        errors.append(f"skill {name} with fake_productivity tag must use defer stage")

    for field in ("project_playbooks", "role_seeds"):
        value = model.get(field)
        if not isinstance(value, dict):
            errors.append(f"{field} must be an object")
            continue
        if supported_roles and set(value) != supported_roles:
            errors.append(f"{field} must cover every supported role")
        for role, items in value.items():
            if not isinstance(items, list) or not items:
                errors.append(f"{field}.{role} must be a non-empty list")

    role_seeds = model.get("role_seeds")
    if isinstance(role_seeds, dict) and skill_names:
        for role, seed_skills in role_seeds.items():
            if not isinstance(seed_skills, list):
                continue
            seed_names = [str(skill) for skill in seed_skills]
            duplicate_seeds = sorted({seed for seed in seed_names if seed_names.count(seed) > 1})
            if duplicate_seeds:
                errors.append(f"role_seeds.{role} has duplicate skills: {duplicate_seeds}")
            unknown_seeds = sorted({str(skill) for skill in seed_skills} - skill_names)
            if unknown_seeds:
                errors.append(f"role_seeds.{role} reference unknown skills: {unknown_seeds}")
            seed_stages: set[str] = set()
            seed_evidence_refs: set[str] = set()
            for seed_skill in seed_skills:
                seed_name = str(seed_skill)
                seed = skill_by_name.get(seed_name)
                if not seed:
                    continue
                seed_stage = str(seed.get("stage", ""))
                seed_stages.add(seed_stage)
                if seed_stage == "defer":
                    errors.append(f"role_seeds.{role} cannot use defer skill: {seed_name}")
                seed_tags = seed.get("tags")
                if isinstance(seed_tags, list) and "fake_productivity" in {str(tag) for tag in seed_tags}:
                    errors.append(f"role_seeds.{role} cannot use fake_productivity skill: {seed_name}")
                seed_refs = seed.get("evidence_refs")
                if isinstance(seed_refs, list):
                    seed_evidence_refs.update(str(ref) for ref in seed_refs)
                seed_roles = seed.get("roles")
                if isinstance(seed_roles, dict) and role in seed_roles:
                    try:
                        seed_relevance = float(seed_roles[role])
                    except (TypeError, ValueError):
                        errors.append(f"role_seeds.{role} skill {seed_name} relevance must be numeric")
                        continue
                    if seed_relevance < 3:
                        errors.append(f"role_seeds.{role} skill {seed_name} relevance must be >= 3")
            if "screening" not in seed_stages:
                errors.append(f"role_seeds.{role} must include a screening seed")
            if "application" not in seed_stages:
                errors.append(f"role_seeds.{role} must include an application seed")
            if not seed_stages.intersection({"project", "interview"}):
                errors.append(f"role_seeds.{role} must include a project or interview seed")
            if len(seed_evidence_refs) < 5:
                errors.append(f"role_seeds.{role} must reference at least 5 evidence sources")

    return errors


def load_route_model(path: Path = ROUTE_MODEL_PATH) -> dict[str, Any]:
    try:
        model = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"route model file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"route model file is invalid JSON: {path}: {exc}") from exc
    errors = validate_route_model(model)
    if errors:
        raise RuntimeError(f"route model validation failed: {'; '.join(errors)}")
    return model


def validate_progress_signal_model(model: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    marker_fields = ("behind_markers", "cuda_markers", "chinese_negation_prefixes")
    regex_fields = ("english_negation_prefix_pattern", "chinese_negation_prefix_pattern")
    valid_group_languages = {"en", "zh"}
    valid_group_intents = {"progress_status", "time_pressure", "compute_detour", "negation_prefix"}

    if model.get("schema_version") != 1:
        errors.append("schema_version must be 1")

    for field in marker_fields:
        values = model.get(field)
        if not isinstance(values, list) or not values:
            errors.append(f"{field} must be a non-empty list")
            continue
        normalized_values: list[str] = []
        for index, value in enumerate(values):
            marker = str(value)
            if not marker.strip():
                errors.append(f"{field}[{index}] must be non-empty")
            if marker != marker.lower():
                errors.append(f"{field}[{index}] must be lowercase: {marker}")
            normalized_values.append(marker)
        duplicates = sorted({marker for marker in normalized_values if normalized_values.count(marker) > 1})
        if duplicates:
            errors.append(f"{field} has duplicate markers: {duplicates}")

    progress_marker_values: set[str] = set()
    for field in ("behind_markers", "cuda_markers"):
        values = model.get(field)
        if isinstance(values, list):
            progress_marker_values.update(str(value) for value in values)

    false_positive_suffix_patterns = model.get("false_positive_suffix_patterns")
    if not isinstance(false_positive_suffix_patterns, dict) or not false_positive_suffix_patterns:
        errors.append("false_positive_suffix_patterns must be a non-empty object")
    else:
        for marker, patterns in false_positive_suffix_patterns.items():
            marker_text = str(marker)
            if not marker_text.strip():
                errors.append("false_positive_suffix_patterns marker must be non-empty")
            if marker_text != marker_text.lower():
                errors.append(f"false_positive_suffix_patterns marker must be lowercase: {marker_text}")
            if marker_text not in progress_marker_values:
                errors.append(f"false_positive_suffix_patterns marker is unknown: {marker_text}")
            if not isinstance(patterns, list) or not patterns:
                errors.append(
                    f"false_positive_suffix_patterns[{marker_text!r}] must be a non-empty list"
                )
                continue
            for pattern_index, value in enumerate(patterns):
                pattern = str(value)
                if not pattern.strip():
                    errors.append(
                        f"false_positive_suffix_patterns[{marker_text!r}][{pattern_index}] must be non-empty"
                    )
                    continue
                try:
                    re.compile(pattern)
                except re.error as exc:
                    errors.append(
                        f"false_positive_suffix_patterns[{marker_text!r}][{pattern_index}] is invalid regex: {exc}"
                    )

    marker_groups = model.get("marker_groups")
    grouped_markers: dict[str, list[str]] = {field: [] for field in marker_fields}
    if not isinstance(marker_groups, list) or not marker_groups:
        errors.append("marker_groups must be a non-empty list")
    else:
        group_keys: set[tuple[str, str, str]] = set()
        for group_index, group in enumerate(marker_groups):
            if not isinstance(group, dict):
                errors.append(f"marker_groups[{group_index}] must be an object")
                continue

            field = group.get("field")
            language = group.get("language")
            intent = group.get("intent")
            markers = group.get("markers")
            examples = group.get("examples")

            if field not in marker_fields:
                errors.append(f"marker_groups[{group_index}].field is invalid: {field}")
            if language not in valid_group_languages:
                errors.append(f"marker_groups[{group_index}].language is invalid: {language}")
            if intent not in valid_group_intents:
                errors.append(f"marker_groups[{group_index}].intent is invalid: {intent}")

            if isinstance(field, str) and isinstance(language, str) and isinstance(intent, str):
                group_key = (field, language, intent)
                if group_key in group_keys:
                    errors.append(f"marker_groups has duplicate group: {group_key}")
                group_keys.add(group_key)

            if not isinstance(markers, list) or not markers:
                errors.append(f"marker_groups[{group_index}].markers must be a non-empty list")
                continue

            group_marker_values: list[str] = []
            for marker_index, value in enumerate(markers):
                marker = str(value)
                if not marker.strip():
                    errors.append(f"marker_groups[{group_index}].markers[{marker_index}] must be non-empty")
                if marker != marker.lower():
                    errors.append(
                        f"marker_groups[{group_index}].markers[{marker_index}] must be lowercase: {marker}"
                    )
                group_marker_values.append(marker)
                if field in marker_fields:
                    grouped_markers[str(field)].append(marker)

            group_duplicates = sorted(
                {marker for marker in group_marker_values if group_marker_values.count(marker) > 1}
            )
            if group_duplicates:
                errors.append(f"marker_groups[{group_index}].markers has duplicate markers: {group_duplicates}")

            if not isinstance(examples, list) or not examples:
                errors.append(f"marker_groups[{group_index}].examples must be a non-empty list")
                continue
            for example_index, value in enumerate(examples):
                example = str(value).strip().lower()
                if not example:
                    errors.append(f"marker_groups[{group_index}].examples[{example_index}] must be non-empty")
                    continue
                if not any(marker in example for marker in group_marker_values):
                    errors.append(
                        f"marker_groups[{group_index}].examples[{example_index}] must contain a group marker"
                    )

    for field in marker_fields:
        values = model.get(field)
        if not isinstance(values, list):
            continue
        expected = Counter(str(value) for value in values)
        actual = Counter(grouped_markers[field])
        if actual != expected:
            missing = sorted((expected - actual).elements())
            extra = sorted((actual - expected).elements())
            errors.append(f"marker_groups do not match {field}: missing={missing}, extra={extra}")

    for field in regex_fields:
        pattern = model.get(field)
        if not isinstance(pattern, str) or not pattern.strip():
            errors.append(f"{field} must be a non-empty string")
            continue
        try:
            re.compile(pattern)
        except re.error as exc:
            errors.append(f"{field} is invalid regex: {exc}")

    return errors


def load_progress_signal_model(path: Path = PROGRESS_SIGNAL_MODEL_PATH) -> dict[str, Any]:
    try:
        model = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"progress signal model file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"progress signal model file is invalid JSON: {path}: {exc}") from exc
    errors = validate_progress_signal_model(model)
    if errors:
        raise RuntimeError(f"progress signal model validation failed: {'; '.join(errors)}")
    return model


def expected_progress_signal_family(behind: bool, cuda_detour: bool) -> str:
    if behind and cuda_detour:
        return "behind_and_cuda"
    if behind:
        return "behind"
    if cuda_detour:
        return "cuda_detour"
    return "clean"


def progress_phrase_taxonomy_values(matrix: dict[str, Any]) -> tuple[set[str], set[str]]:
    taxonomy = matrix.get("taxonomy", {})
    if not isinstance(taxonomy, dict):
        return set(), set()
    languages = taxonomy.get("languages", [])
    signal_families = taxonomy.get("signal_families", [])
    language_values = {str(value) for value in languages if isinstance(value, str) and value.strip()}
    signal_family_values = {
        str(value) for value in signal_families if isinstance(value, str) and value.strip()
    }
    return language_values, signal_family_values


def progress_phrase_taxonomy_list(matrix: dict[str, Any], key: str) -> list[str]:
    taxonomy = matrix.get("taxonomy", {})
    if not isinstance(taxonomy, dict):
        return []
    values = taxonomy.get(key, [])
    if not isinstance(values, list):
        return []
    return [str(value) for value in values if isinstance(value, str) and value.strip()]


def validate_progress_phrase_taxonomy(matrix: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    taxonomy = matrix.get("taxonomy")
    if not isinstance(taxonomy, dict):
        return ["taxonomy must be an object"]

    taxonomy_specs = (
        ("languages", {"en", "zh"}),
        ("signal_families", {"behind", "behind_and_cuda", "clean", "cuda_detour"}),
    )
    for key, required_values in taxonomy_specs:
        values = taxonomy.get(key)
        if not isinstance(values, list) or not values:
            errors.append(f"taxonomy.{key} must be a non-empty list")
            continue

        seen_values: set[str] = set()
        for value_index, value in enumerate(values):
            if not isinstance(value, str) or not value.strip():
                errors.append(f"taxonomy.{key}[{value_index}] must be a non-empty string")
                continue
            if value not in required_values:
                errors.append(f"taxonomy.{key}[{value_index}] is unsupported: {value}")
            if value in seen_values:
                errors.append(f"taxonomy.{key}[{value_index}] is duplicate: {value}")
            seen_values.add(value)

        missing_values = sorted(required_values - seen_values)
        if missing_values:
            errors.append(f"taxonomy.{key} missing required value(s): {', '.join(missing_values)}")

    return errors


def validate_progress_phrase_coverage_targets(
    coverage_targets: Any, valid_languages: set[str], valid_signal_families: set[str]
) -> list[str]:
    errors: list[str] = []
    if not isinstance(coverage_targets, dict):
        return ["coverage_targets must be an object"]

    target_specs = (
        ("languages", valid_languages),
        ("signal_families", valid_signal_families),
    )
    for target_key, valid_values in target_specs:
        targets = coverage_targets.get(target_key)
        if not isinstance(targets, list) or not targets:
            errors.append(f"coverage_targets.{target_key} must be a non-empty list")
            continue

        seen_values: set[str] = set()
        for target_index, target in enumerate(targets):
            if not isinstance(target, dict):
                errors.append(f"coverage_targets.{target_key}[{target_index}] must be an object")
                continue

            value = target.get("value")
            if value not in valid_values:
                errors.append(f"coverage_targets.{target_key}[{target_index}].value is invalid: {value}")
            elif value in seen_values:
                errors.append(f"coverage_targets.{target_key}[{target_index}].value is duplicate: {value}")
            else:
                seen_values.add(value)

            minimum_phrases = target.get("minimum_phrases")
            if not isinstance(minimum_phrases, int) or isinstance(minimum_phrases, bool):
                errors.append(
                    f"coverage_targets.{target_key}[{target_index}].minimum_phrases must be an integer"
                )
            elif minimum_phrases < 1:
                errors.append(
                    f"coverage_targets.{target_key}[{target_index}].minimum_phrases must be at least 1"
                )

        missing_targets = sorted(valid_values - seen_values)
        if missing_targets:
            errors.append(f"coverage_targets.{target_key} missing target(s): {', '.join(missing_targets)}")

    return errors


def validate_progress_phrase_matrix(matrix: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if matrix.get("schema_version") != 1:
        errors.append("schema_version must be 1")

    errors.extend(validate_progress_phrase_taxonomy(matrix))
    valid_languages, valid_signal_families = progress_phrase_taxonomy_values(matrix)

    templates = matrix.get("templates")
    if not isinstance(templates, dict):
        errors.append("templates must be an object")
        templates = {}
    for language in sorted(valid_languages):
        template = templates.get(language)
        if not isinstance(template, str) or not template.strip():
            errors.append(f"templates.{language} must be a non-empty string")
        elif "{phrase}" not in template:
            errors.append(f"templates.{language} must contain {{phrase}}")

    errors.extend(
        validate_progress_phrase_coverage_targets(
            matrix.get("coverage_targets"), valid_languages, valid_signal_families
        )
    )

    cases = matrix.get("cases")
    if not isinstance(cases, list) or not cases:
        errors.append("cases must be a non-empty list")
        return errors

    seen_names: set[str] = set()
    seen_phrases: set[str] = set()
    behind_cases = 0
    cuda_cases = 0
    clean_cases = 0
    for case_index, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"cases[{case_index}] must be an object")
            continue

        name = case.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"cases[{case_index}].name must be a non-empty string")
        elif not re.fullmatch(r"[a-z0-9_]+", name):
            errors.append(f"cases[{case_index}].name must be lowercase snake_case")
        elif name in seen_names:
            errors.append(f"cases[{case_index}].name is duplicate: {name}")
        else:
            seen_names.add(name)

        language = case.get("language")
        if language not in valid_languages:
            errors.append(f"cases[{case_index}].language is invalid: {language}")

        signal_family = case.get("signal_family")
        if signal_family not in valid_signal_families:
            errors.append(f"cases[{case_index}].signal_family is invalid: {signal_family}")

        phrases = case.get("phrases")
        if not isinstance(phrases, list) or not phrases:
            errors.append(f"cases[{case_index}].phrases must be a non-empty list")
        else:
            for phrase_index, phrase in enumerate(phrases):
                phrase_text = str(phrase)
                if not phrase_text.strip():
                    errors.append(f"cases[{case_index}].phrases[{phrase_index}] must be non-empty")
                elif phrase_text in seen_phrases:
                    errors.append(f"cases[{case_index}].phrases[{phrase_index}] is duplicate: {phrase_text}")
                else:
                    seen_phrases.add(phrase_text)

        expected_signals = case.get("expected_signals")
        if not isinstance(expected_signals, dict):
            errors.append(f"cases[{case_index}].expected_signals must be an object")
            continue
        signal_values: dict[str, bool] = {}
        for signal in ("present", "behind", "cuda_detour"):
            value = expected_signals.get(signal)
            if not isinstance(value, bool):
                errors.append(f"cases[{case_index}].expected_signals.{signal} must be boolean")
            else:
                signal_values[signal] = value
        if signal_values.get("present") is not True:
            errors.append(f"cases[{case_index}].expected_signals.present must be true")
        if signal_family in valid_signal_families and {"behind", "cuda_detour"}.issubset(signal_values):
            expected_family = expected_progress_signal_family(
                signal_values["behind"], signal_values["cuda_detour"]
            )
            if signal_family != expected_family:
                errors.append(f"cases[{case_index}].signal_family must match expected signals: {expected_family}")

        if signal_values.get("behind"):
            behind_cases += 1
        if signal_values.get("cuda_detour"):
            cuda_cases += 1
        if "behind" in signal_values and "cuda_detour" in signal_values:
            if not signal_values["behind"] and not signal_values["cuda_detour"]:
                clean_cases += 1

    if behind_cases == 0:
        errors.append("cases must include at least one behind=true case")
    if cuda_cases == 0:
        errors.append("cases must include at least one cuda_detour=true case")
    if clean_cases == 0:
        errors.append("cases must include at least one clean case")

    return errors


def load_progress_phrase_matrix(path: Path = PROGRESS_PHRASE_MATRIX_PATH) -> dict[str, Any]:
    try:
        matrix = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"progress phrase matrix file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"progress phrase matrix file is invalid JSON: {path}: {exc}") from exc
    errors = validate_progress_phrase_matrix(matrix)
    if errors:
        raise RuntimeError(f"progress phrase matrix validation failed: {'; '.join(errors)}")
    return matrix


def validate_progress_update_corpus(corpus: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    valid_warning_codes = {"progress_update:route_correction", "progress_update:cuda_detour"}
    valid_languages = {"en", "zh"}
    valid_case_types = {
        "boundary_suffix_clean",
        "clean_false_positive",
        "false_positive_with_multi_signal",
        "false_positive_with_true_positive",
        "marker_before_negation_clean",
        "negated_clean",
        "negation_with_cuda_detour",
        "negation_with_true_positive",
    }
    valid_signal_families = {"behind", "behind_and_cuda", "clean", "cuda_detour"}

    if corpus.get("schema_version") != 1:
        errors.append("schema_version must be 1")

    cases = corpus.get("cases")
    if not isinstance(cases, list) or not cases:
        errors.append("cases must be a non-empty list")
        return errors

    seen_names: set[str] = set()
    behind_cases = 0
    cuda_cases = 0
    clean_cases = 0
    for case_index, case in enumerate(cases):
        if not isinstance(case, dict):
            errors.append(f"cases[{case_index}] must be an object")
            continue

        name = case.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"cases[{case_index}].name must be a non-empty string")
        elif not re.fullmatch(r"[a-z0-9_]+", name):
            errors.append(f"cases[{case_index}].name must be lowercase snake_case")
        elif name in seen_names:
            errors.append(f"cases[{case_index}].name is duplicate: {name}")
        else:
            seen_names.add(name)

        language = case.get("language")
        if language not in valid_languages:
            errors.append(f"cases[{case_index}].language is invalid: {language}")

        case_type = case.get("case_type")
        if case_type not in valid_case_types:
            errors.append(f"cases[{case_index}].case_type is invalid: {case_type}")

        signal_family = case.get("signal_family")
        if signal_family not in valid_signal_families:
            errors.append(f"cases[{case_index}].signal_family is invalid: {signal_family}")

        progress_update = case.get("progress_update")
        if not isinstance(progress_update, str) or len(progress_update) < 40:
            errors.append(f"cases[{case_index}].progress_update must be at least 40 characters")

        expected_signals = case.get("expected_signals")
        if not isinstance(expected_signals, dict):
            errors.append(f"cases[{case_index}].expected_signals must be an object")
            continue
        signal_values: dict[str, bool] = {}
        for signal in ("present", "behind", "cuda_detour"):
            value = expected_signals.get(signal)
            if not isinstance(value, bool):
                errors.append(f"cases[{case_index}].expected_signals.{signal} must be boolean")
            else:
                signal_values[signal] = value
        if signal_values.get("present") is not True:
            errors.append(f"cases[{case_index}].expected_signals.present must be true")

        expected_warning_codes = case.get("expected_warning_codes")
        if not isinstance(expected_warning_codes, list):
            errors.append(f"cases[{case_index}].expected_warning_codes must be a list")
            continue
        normalized_codes: list[str] = []
        for code_index, code in enumerate(expected_warning_codes):
            code_text = str(code)
            normalized_codes.append(code_text)
            if code_text not in valid_warning_codes:
                errors.append(f"cases[{case_index}].expected_warning_codes[{code_index}] is invalid: {code_text}")
        duplicate_codes = sorted({code for code in normalized_codes if normalized_codes.count(code) > 1})
        if duplicate_codes:
            errors.append(f"cases[{case_index}].expected_warning_codes has duplicates: {duplicate_codes}")

        if "behind" in signal_values:
            has_route_code = "progress_update:route_correction" in normalized_codes
            if signal_values["behind"] != has_route_code:
                errors.append(f"cases[{case_index}] route warning code must match expected_signals.behind")
        if "cuda_detour" in signal_values:
            has_cuda_code = "progress_update:cuda_detour" in normalized_codes
            if signal_values["cuda_detour"] != has_cuda_code:
                errors.append(f"cases[{case_index}] cuda warning code must match expected_signals.cuda_detour")
        if signal_family in valid_signal_families and {"behind", "cuda_detour"}.issubset(signal_values):
            expected_family = expected_progress_signal_family(signal_values["behind"], signal_values["cuda_detour"])
            if signal_family != expected_family:
                errors.append(f"cases[{case_index}].signal_family must match expected signals: {expected_family}")

        if signal_values.get("behind"):
            behind_cases += 1
        if signal_values.get("cuda_detour"):
            cuda_cases += 1
        if "behind" in signal_values and "cuda_detour" in signal_values:
            if not signal_values["behind"] and not signal_values["cuda_detour"]:
                clean_cases += 1

    if behind_cases == 0:
        errors.append("cases must include at least one behind=true case")
    if cuda_cases == 0:
        errors.append("cases must include at least one cuda_detour=true case")
    if clean_cases == 0:
        errors.append("cases must include at least one clean case")

    return errors


def load_progress_update_corpus(path: Path = PROGRESS_UPDATE_CORPUS_PATH) -> dict[str, Any]:
    try:
        corpus = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError as exc:
        raise RuntimeError(f"progress update corpus file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"progress update corpus file is invalid JSON: {path}: {exc}") from exc
    errors = validate_progress_update_corpus(corpus)
    if errors:
        raise RuntimeError(f"progress update corpus validation failed: {'; '.join(errors)}")
    return corpus


def compile_progress_false_positive_suffix_patterns(model: dict[str, Any]) -> dict[str, tuple[re.Pattern[str], ...]]:
    compiled: dict[str, tuple[re.Pattern[str], ...]] = {}
    for marker, patterns in model["false_positive_suffix_patterns"].items():
        compiled[str(marker)] = tuple(re.compile(str(pattern)) for pattern in patterns)
    return compiled


def build_skills(model: dict[str, Any]) -> tuple[Skill, ...]:
    skills: list[Skill] = []
    for entry in model.get("skills", []):
        skills.append(
            Skill(
                name=str(entry["name"]),
                hours=int(entry["hours"]),
                impact=float(entry["impact"]),
                roles={str(role): float(weight) for role, weight in entry["roles"].items()},
                tags=tuple(str(tag) for tag in entry.get("tags", [])),
                evidence_refs=tuple(str(ref) for ref in entry.get("evidence_refs", [])),
                stage=str(entry["stage"]),
                why=str(entry["why"]),
                first_action=str(entry["first_action"]),
                proof=str(entry["proof"]),
                regret=str(entry["regret"]),
            )
        )
    return tuple(skills)


def normalize_role_text(role: str) -> str:
    text = (role or "").strip().lower().replace("-", " ")
    return re.sub(r"\s+", " ", text)


_ROUTE_MODEL = load_route_model()
_PROGRESS_SIGNAL_MODEL = load_progress_signal_model()
ROLE_ALIASES = {normalize_role_text(str(alias)): str(role) for alias, role in _ROUTE_MODEL["role_aliases"].items()}
ROLE_ALIAS_SUBSTRING_MATCHES = sorted(ROLE_ALIASES.items(), key=lambda item: len(item[0]), reverse=True)
ROLE_LABELS = {str(role): str(label) for role, label in _ROUTE_MODEL["role_labels"].items()}
PROJECT_PLAYBOOKS = {
    str(role): [str(item) for item in playbooks]
    for role, playbooks in _ROUTE_MODEL["project_playbooks"].items()
}
ROLE_SEEDS = {
    str(role): [str(skill) for skill in skills]
    for role, skills in _ROUTE_MODEL["role_seeds"].items()
}
SKILLS = build_skills(_ROUTE_MODEL)
LIST_SEPARATOR_PATTERN = r"[,;\n\u3001\uff0c\uff1b]+"
INCOMPLETE_MARKERS = (
    "unfinished",
    "not finished",
    "incomplete",
    "wip",
    "draft",
    "\u672a\u5b8c\u6210",
    "\u6ca1\u505a\u5b8c",
)
PROOF_SENSITIVE_SKILLS = {
    "One RAG project with evaluation",
    "Backend API for AI app",
    "Product case study for AI PM",
    "Model fine-tuning with LoRA",
    "Resume rewrite around proof",
}
SKILL_ALIASES = {
    "Git + GitHub workflow": ("git", "github"),
    "Linux + CLI basics": ("linux", "shell", "cli", "bash"),
    "Python fluency": ("python",),
    "DS&A interview basics": ("leetcode", "algorithm", "data structure", "dsa"),
    "PyTorch fundamentals": ("pytorch", "torch"),
    "HuggingFace transformers": ("huggingface", "transformers"),
    "Transformer fundamentals": ("transformer", "attention"),
    "One RAG project with evaluation": ("rag", "retrieval augmented"),
    "Model fine-tuning with LoRA": ("lora", "fine-tuning", "finetuning"),
    "Resume rewrite around proof": ("resume", "cv"),
    "Application system + outreach": ("application", "outreach", "referral"),
    "SQL + data analysis basics": ("sql",),
    "Statistics + experiment thinking": ("statistics", "a/b", "experiment"),
    "Backend API for AI app": ("fastapi", "ai service", "ai backend", "llm api", "model api", "rag backend"),
    "Product case study for AI PM": ("case study", "prd", "product"),
    "English technical communication": ("english", "presentation", "communication"),
    "CUDA fundamentals": ("cuda",),
    "Deep theory proofs": ("proof", "theory", "papers"),
}
CHINESE_NUMERAL_VALUES = {
    "\u96f6": 0,
    "\u4e00": 1,
    "\u4e8c": 2,
    "\u4e24": 2,
    "\u4e09": 3,
    "\u56db": 4,
    "\u4e94": 5,
    "\u516d": 6,
    "\u4e03": 7,
    "\u516b": 8,
    "\u4e5d": 9,
}
CHINESE_TEN = "\u5341"
TIMELINE_NUMBER_PATTERN = r"\d+|[\u96f6\u4e00\u4e8c\u4e24\u4e09\u56db\u4e94\u516d\u4e03\u516b\u4e5d\u5341]+"
TIMELINE_URGENT_MARKERS = ("short", "urgent", "asap", "\u77ed\u671f", "\u7d27\u6025", "\u5c3d\u5feb")
PROGRESS_BEHIND_MARKERS = tuple(str(marker) for marker in _PROGRESS_SIGNAL_MODEL["behind_markers"])
PROGRESS_CUDA_MARKERS = tuple(str(marker) for marker in _PROGRESS_SIGNAL_MODEL["cuda_markers"])
PROGRESS_NEGATION_PREFIX_PATTERN = re.compile(str(_PROGRESS_SIGNAL_MODEL["english_negation_prefix_pattern"]))
PROGRESS_CHINESE_NEGATION_PREFIXES = tuple(
    str(prefix) for prefix in _PROGRESS_SIGNAL_MODEL["chinese_negation_prefixes"]
)
PROGRESS_CHINESE_NEGATION_PREFIX_PATTERN = re.compile(
    str(_PROGRESS_SIGNAL_MODEL["chinese_negation_prefix_pattern"])
)
PROGRESS_ROUTE_CORRECTION_WARNING = "progress update: route correction likely needed"
PROGRESS_CUDA_DETOUR_WARNING = (
    "progress update: CUDA/GPU detour should be pruned unless the target role explicitly needs it"
)
PROGRESS_ROUTE_CORRECTION_WARNING_CODE = "progress_update:route_correction"
PROGRESS_CUDA_DETOUR_WARNING_CODE = "progress_update:cuda_detour"
PROGRESS_ASCII_MARKER_CHARACTER_PATTERN = re.compile(r"[a-z0-9]")
PROGRESS_SHORT_ASCII_MARKER_MAX_LENGTH = 4
PROGRESS_LANGUAGE_DISTRIBUTION_WARNING_SHARE = 0.75
PROGRESS_INTENT_DISTRIBUTION_WARNING_SHARE = 0.70
PROGRESS_PHRASE_LANGUAGE_DISTRIBUTION_WARNING_SHARE = 0.75
PROGRESS_PHRASE_SIGNAL_FAMILY_DISTRIBUTION_WARNING_SHARE = 0.70
PROGRESS_CORPUS_LANGUAGE_DISTRIBUTION_WARNING_SHARE = 0.75
PROGRESS_CORPUS_SIGNAL_FAMILY_DISTRIBUTION_WARNING_SHARE = 0.70
PROGRESS_FALSE_POSITIVE_SUFFIX_PATTERNS = compile_progress_false_positive_suffix_patterns(_PROGRESS_SIGNAL_MODEL)


def canonical_role(role: str) -> str:
    text = normalize_role_text(role)
    if text in ROLE_ALIASES:
        return ROLE_ALIASES[text]
    for alias, canonical in ROLE_ALIAS_SUBSTRING_MATCHES:
        if alias in text:
            return canonical
    return "ai_engineer"


def as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [part.strip() for part in re.split(LIST_SEPARATOR_PATTERN, value) if part.strip()]
    return [str(value).strip()]


def parse_timeline_number(token: str) -> int | None:
    token = token.strip()
    if not token:
        return None
    try:
        value = int(token)
        return value if value > 0 else None
    except ValueError:
        pass

    if CHINESE_TEN in token:
        tens_text, ones_text = token.split(CHINESE_TEN, 1)
        tens = 1 if not tens_text else CHINESE_NUMERAL_VALUES.get(tens_text)
        ones = 0 if not ones_text else CHINESE_NUMERAL_VALUES.get(ones_text)
        if tens is None or ones is None:
            return None
        value = tens * 10 + ones
        return value if value > 0 else None

    if len(token) == 1:
        value = CHINESE_NUMERAL_VALUES.get(token)
        return value if value and value > 0 else None
    return None


def parse_timeline_unit(text: str, unit_pattern: str, multiplier: int, ceil_days: bool = False) -> int | None:
    match = re.search(rf"({TIMELINE_NUMBER_PATTERN})\s*{unit_pattern}", text)
    if not match:
        return None
    value = parse_timeline_number(match.group(1))
    if value is None:
        return None
    if ceil_days:
        return max(1, math.ceil(value / 7))
    return max(1, value * multiplier)


def parse_weeks(timeline: Any) -> int:
    text = str(timeline or "").lower()
    if not text:
        return 8
    day_weeks = parse_timeline_unit(text, r"(?:day|days|(?:\u4e2a\s*)?(?:\u5929|\u65e5))", 1, True)
    if day_weeks is not None:
        return day_weeks
    week_weeks = parse_timeline_unit(text, r"(?:week|weeks|(?:\u4e2a\s*)?(?:\u5468|\u661f\u671f|\u793c\u62dc))", 1)
    if week_weeks is not None:
        return week_weeks
    month_weeks = parse_timeline_unit(text, r"(?:month|months|(?:\u4e2a\s*)?\u6708)", 4)
    if month_weeks is not None:
        return month_weeks
    year_weeks = parse_timeline_unit(text, r"(?:year|years|(?:\u4e2a\s*)?\u5e74)", 52)
    if year_weeks is not None:
        return year_weeks
    if any(marker in text for marker in TIMELINE_URGENT_MARKERS):
        return 4
    return 8


def coerce_weekly_hours(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        hours = float(value)
        return hours if hours > 0 else None
    if isinstance(value, str):
        numbers = [float(match) for match in re.findall(r"\d+(?:\.\d+)?", value)]
        if not numbers:
            return None
        hours = min(numbers) if re.search(r"\d\s*(-|to)\s*\d", value.lower()) else numbers[0]
        return hours if hours > 0 else None
    return None


def parse_weekly_hours(value: Any, default: float = 8.0) -> float:
    parsed = coerce_weekly_hours(value)
    return parsed if parsed is not None else default


def progress_marker_is_negated(text: str, marker_start: int) -> bool:
    english_prefix = text[max(0, marker_start - 40) : marker_start]
    if PROGRESS_NEGATION_PREFIX_PATTERN.search(english_prefix):
        return True
    chinese_prefix = text[max(0, marker_start - 8) : marker_start]
    return any(chinese_prefix.endswith(prefix) for prefix in PROGRESS_CHINESE_NEGATION_PREFIXES) or bool(
        PROGRESS_CHINESE_NEGATION_PREFIX_PATTERN.search(chinese_prefix)
    )


def progress_marker_indices(text: str, marker: str) -> list[int]:
    if PROGRESS_ASCII_MARKER_CHARACTER_PATTERN.search(marker):
        pattern = re.compile(r"(?<![a-z0-9])" + re.escape(marker) + r"(?![a-z0-9])")
        return [match.start() for match in pattern.finditer(text)]

    indices: list[int] = []
    start = 0
    while True:
        index = text.find(marker, start)
        if index == -1:
            break
        indices.append(index)
        start = index + len(marker)
    return indices


def progress_marker_has_false_positive_context(text: str, marker: str, marker_start: int) -> bool:
    suffix = text[marker_start + len(marker) : marker_start + len(marker) + 40]
    return any(pattern.match(suffix) for pattern in PROGRESS_FALSE_POSITIVE_SUFFIX_PATTERNS.get(marker, ()))


def has_progress_marker(text: str, markers: tuple[str, ...]) -> bool:
    for marker in markers:
        for index in progress_marker_indices(text, marker):
            if not progress_marker_is_negated(text, index) and not progress_marker_has_false_positive_context(
                text, marker, index
            ):
                return True
    return False


def progress_update_signals(profile: dict[str, Any]) -> dict[str, bool]:
    progress = str(profile.get("progress_update", "")).strip().lower()
    return {
        "present": bool(progress),
        "behind": has_progress_marker(progress, PROGRESS_BEHIND_MARKERS),
        "cuda_detour": has_progress_marker(progress, PROGRESS_CUDA_MARKERS),
    }


def field_is_missing(profile: dict[str, Any], field: str) -> bool:
    if field not in profile:
        return True
    value = profile.get(field)
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, list):
        return False
    return False


def profile_contract(profile: dict[str, Any]) -> dict[str, Any]:
    missing_required = [field for field in REQUIRED_FIELDS if field_is_missing(profile, field)]
    missing_recommended = [field for field in RECOMMENDED_FIELDS if field_is_missing(profile, field)]
    invalid_fields: list[str] = []
    assumptions: list[str] = []
    if "target_role" in missing_required:
        assumptions.append("Defaulted target role to AI Engineer for scoring.")
    if "timeline" in missing_required:
        assumptions.append("Defaulted timeline to 8 weeks.")
    if "weekly_study_time" in missing_required:
        assumptions.append("Defaulted weekly study time to 8 hours.")
    elif coerce_weekly_hours(profile.get("weekly_study_time")) is None:
        invalid_fields.append("weekly_study_time")
        assumptions.append("Defaulted invalid weekly study time to 8 hours.")
    confidence = "High"
    if missing_required or invalid_fields:
        confidence = "Low"
    elif len(missing_recommended) >= 5:
        confidence = "Medium"
    return {
        "missing_required": missing_required,
        "missing_recommended": missing_recommended,
        "invalid_fields": invalid_fields,
        "assumptions": assumptions,
        "confidence": confidence,
    }


def profile_flags(profile: dict[str, Any]) -> list[str]:
    flags: list[str] = []
    if not as_list(profile.get("current_projects")):
        flags.append("no_project_proof")
    resume = str(profile.get("resume_status", "")).lower()
    if any(token in resume for token in ("weak", "empty", "generic")):
        flags.append("resume_screening_risk")
    coding = str(profile.get("coding_level", "")).lower()
    if any(token in coding for token in ("weak", "beginner")):
        flags.append("coding_foundation_risk")
    english = str(profile.get("english_level", "")).lower()
    if any(token in english for token in ("weak", "poor")):
        flags.append("communication_risk")
    if parse_weeks(profile.get("timeline")) <= 6:
        flags.append("short_timeline")
    if parse_weekly_hours(profile.get("weekly_study_time")) < 8:
        flags.append("low_weekly_capacity")
    return flags


def has_skill(skill: Skill, current_items: list[str]) -> bool:
    aliases = SKILL_ALIASES.get(skill.name, ())
    if not aliases:
        return False
    for item in current_items:
        text = str(item).lower()
        if not any(alias in text for alias in aliases):
            continue
        if skill.name in PROOF_SENSITIVE_SKILLS and any(marker in text for marker in INCOMPLETE_MARKERS):
            continue
        return True
    return False


def effort_adjustment(profile: dict[str, Any]) -> float:
    coding = str(profile.get("coding_level", "")).lower()
    if any(token in coding for token in ("weak", "beginner")):
        return 1.25
    if any(token in coding for token in ("strong", "advanced")):
        return 0.85
    return 1.0


def urgency_multiplier(profile: dict[str, Any]) -> float:
    weeks = parse_weeks(profile.get("timeline"))
    if weeks <= 8:
        return 1.15
    if weeks >= 24:
        return 0.95
    return 1.0


def company_multiplier(skill: Skill, profile: dict[str, Any]) -> float:
    target = str(profile.get("target_company_level", "")).lower()
    if any(token in target for token in ("top", "big tech", "faang", "tier 1")):
        if "interview" in skill.tags or "screening" in skill.tags:
            return 1.12
    if "startup" in target:
        if "project" in skill.tags:
            return 1.12
    return 1.0


def weak_area_boost(skill: Skill, profile: dict[str, Any]) -> float:
    weak_text = " ".join(as_list(profile.get("weak_areas"))).lower()
    if not weak_text:
        return 1.0
    keywords = set(skill.name.lower().replace("+", " ").split()) | set(skill.tags)
    return 1.2 if any(keyword in weak_text for keyword in keywords if len(keyword) > 2) else 1.0


def roi_label(score: float) -> str:
    if score >= 7.0:
        return "Very High"
    if score >= 4.0:
        return "High"
    if score >= 2.0:
        return "Medium"
    return "Low"


def score_skill(skill: Skill, role: str, profile: dict[str, Any]) -> dict[str, Any]:
    current = as_list(profile.get("current_skills")) + as_list(profile.get("current_projects"))
    already_has = has_skill(skill, current)
    relevance = skill.roles.get(role, 1.0)
    adjusted_hours = max(1.0, skill.hours * effort_adjustment(profile))
    raw_roi = (
        skill.impact
        * relevance
        * weak_area_boost(skill, profile)
        * urgency_multiplier(profile)
        * company_multiplier(skill, profile)
    ) / math.sqrt(adjusted_hours)

    resume = str(profile.get("resume_status", "")).lower()
    english = str(profile.get("english_level", "")).lower()
    if already_has:
        raw_roi *= 0.25
    if "resume" in skill.tags and any(token in resume for token in ("weak", "empty", "generic")):
        raw_roi *= 1.25
    if "foundation" in skill.tags and any(token in resume for token in ("weak", "empty")):
        raw_roi *= 1.1
    if "communication" in skill.tags and any(token in english for token in ("weak", "poor")):
        raw_roi *= 1.25

    if already_has:
        priority = "Maintain"
    elif relevance >= 4.0 and raw_roi >= 3.2:
        priority = "P1"
    elif raw_roi >= 2.2:
        priority = "P2"
    elif raw_roi >= 1.2:
        priority = "P3"
    else:
        priority = "P4"

    if skill.hours >= 35 and relevance <= 2.5:
        priority = "P4"

    return {
        "skill": skill.name,
        "hours": int(round(adjusted_hours)),
        "hiring_roi": round(raw_roi, 2),
        "hiring_roi_label": roi_label(raw_roi),
        "priority": priority,
        "already_has": already_has,
        "stage": skill.stage,
        "why": skill.why,
        "first_action": skill.first_action,
        "proof": skill.proof,
        "regret": skill.regret,
        "tags": list(skill.tags),
        "evidence_refs": list(skill.evidence_refs),
        "relevance": relevance,
    }


def classify(results: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    missing = [row for row in results if not row["already_has"]]
    critical = [row for row in missing if row["relevance"] >= 4.5 and row["priority"] in {"P1", "P2"}]
    high_roi = [row for row in missing if row["priority"] in {"P1", "P2"}]
    low_roi = [row for row in missing if row["priority"] == "P4"]
    fake_productivity = [row for row in missing if "fake_productivity" in row["tags"] or row["skill"] == "CUDA fundamentals"]
    return {
        "critical_missing": sorted(critical, key=lambda row: (-row["relevance"], -row["hiring_roi"])),
        "high_roi": sorted(high_roi, key=lambda row: (row["priority"], -row["hiring_roi"])),
        "low_roi": sorted(low_roi, key=lambda row: (-row["hours"], row["hiring_roi"])),
        "fake_productivity": sorted(fake_productivity, key=lambda row: row["hiring_roi"]),
    }


def route_capacity(profile: dict[str, Any]) -> dict[str, Any]:
    weeks = parse_weeks(profile.get("timeline"))
    weekly = parse_weekly_hours(profile.get("weekly_study_time"))
    usable_hours = round(weeks * weekly * 0.85, 1)
    return {"weeks": weeks, "weekly_hours": weekly, "usable_hours": usable_hours}


def build_route(profile: dict[str, Any], results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    role = canonical_role(str(profile.get("target_role", "")))
    current_projects = as_list(profile.get("current_projects"))
    cap = route_capacity(profile)["usable_hours"]
    by_name = {row["skill"]: row for row in results}
    route: list[dict[str, Any]] = []
    used = 0.0

    for skill_name in ROLE_SEEDS.get(role, ROLE_SEEDS["ai_engineer"]):
        row = by_name.get(skill_name)
        if not row or row["already_has"]:
            continue
        if row["priority"] in {"P1", "P2", "P3"}:
            route.append(row)
            used += row["hours"]
        if len(route) >= 7:
            break

    if not current_projects and not any(row["stage"] == "project" for row in route):
        project_candidates = [
            row for row in results if row["stage"] == "project" and row["priority"] in {"P1", "P2"} and not row["already_has"]
        ]
        if project_candidates:
            route.insert(min(3, len(route)), project_candidates[0])

    for row in sorted(results, key=lambda item: (item["priority"], -item["hiring_roi"])):
        if row["priority"] not in {"P1", "P2"} or row["already_has"]:
            continue
        if any(existing["skill"] == row["skill"] for existing in route):
            continue
        if used + row["hours"] <= cap or len(route) < 5:
            route.append(row)
            used += row["hours"]
        if len(route) >= 7:
            break
    return prune_route(route[:7], profile)


def prune_route(route: list[dict[str, Any]], profile: dict[str, Any]) -> list[dict[str, Any]]:
    """Cut lower-leverage items until the route mostly fits capacity.

    Keep at least one project item, resume conversion, and the earliest
    screening basics. This is the part that keeps the skill from becoming
    "everything is important" advice.
    """

    if not route:
        return route
    weekly = max(parse_weekly_hours(profile.get("weekly_study_time")), 1.0)
    weeks = parse_weeks(profile.get("timeline"))
    hard_budget = weekly * weeks * 1.05
    protected = {"Resume rewrite around proof"}
    if not as_list(profile.get("current_projects")):
        project_rows = [row for row in route if row["stage"] == "project"]
        if project_rows:
            protected.add(project_rows[0]["skill"])
    if route:
        protected.add(route[0]["skill"])

    cut_order = {
        "CUDA fundamentals": 0,
        "Deep theory proofs": 1,
        "Model fine-tuning with LoRA": 2,
        "Transformer fundamentals": 3,
        "Application system + outreach": 4,
        "DS&A interview basics": 5,
        "Linux + CLI basics": 6,
        "English technical communication": 7,
    }
    pruned = list(route)
    while len(pruned) > 4 and sum(row["hours"] for row in pruned) > hard_budget:
        candidates = [row for row in pruned if row["skill"] not in protected]
        if not candidates:
            break
        remove = sorted(candidates, key=lambda row: (cut_order.get(row["skill"], 20), row["hiring_roi"]))[0]
        pruned.remove(remove)
    return pruned


def current_diagnosis(profile: dict[str, Any], role: str, route: list[dict[str, Any]]) -> list[str]:
    cap = route_capacity(profile)
    flags = profile_flags(profile)
    lines = [
        f"Target route: {ROLE_LABELS.get(role, role)} in about {cap['weeks']} week(s) with {cap['weekly_hours']} study hour(s)/week.",
        f"Usable route capacity after buffer: about {cap['usable_hours']} hour(s).",
    ]
    if "no_project_proof" in flags:
        lines.append("Main blocker: no inspectable project proof, so learning must immediately produce a visible artifact.")
    if "resume_screening_risk" in flags:
        lines.append("Resume risk: rewrite around shipped proof early; do not wait until the end.")
    if "short_timeline" in flags:
        lines.append("Timeline risk: this route must cut P3/P4 tasks instead of compressing everything.")
    if route:
        lines.append(f"First move: {route[0]['skill']} because it creates the fastest route signal right now.")
    return lines


def route_summary(route: list[dict[str, Any]], profile: dict[str, Any]) -> dict[str, Any]:
    total_hours = sum(row["hours"] for row in route)
    cap = route_capacity(profile)
    readiness_weeks = math.ceil(total_hours / max(cap["weekly_hours"], 1.0))
    stage_counts: dict[str, int] = {}
    for row in route:
        stage_counts[row["stage"]] = stage_counts.get(row["stage"], 0) + 1
    return {
        "total_route_hours": total_hours,
        "estimated_readiness_weeks": readiness_weeks,
        "available_weeks": cap["weeks"],
        "fits_calendar": readiness_weeks <= cap["weeks"],
        "fits_buffer": total_hours <= cap["usable_hours"],
        "capacity_ok": readiness_weeks <= cap["weeks"],
        "stage_counts": stage_counts,
    }


def weekly_plan(profile: dict[str, Any], route: list[dict[str, Any]]) -> list[dict[str, str]]:
    weeks = min(parse_weeks(profile.get("timeline")), 12)
    weekly_hours = int(parse_weekly_hours(profile.get("weekly_study_time")))
    if not route:
        return []

    plan: list[dict[str, str]] = []
    route_index = 0
    for week in range(1, weeks + 1):
        primary = route[min(route_index, len(route) - 1)]
        secondary = route[min(route_index + 1, len(route) - 1)]
        focus = primary["skill"] if primary == secondary else f"{primary['skill']} + {secondary['skill']}"
        deliverable = primary["proof"]
        if week == 1:
            deliverable = f"{primary['first_action']} Proof: {primary['proof']}"
        elif week >= max(2, weeks - 1):
            deliverable = "Resume/application/interview loop using the strongest project proof."
        plan.append({"week": str(week), "hours": str(weekly_hours), "focus": focus, "deliverable": deliverable})
        if week % 2 == 0 and route_index < len(route) - 1:
            route_index += 1
    return plan


def route_correction(profile: dict[str, Any], results: list[dict[str, Any]], route: list[dict[str, Any]]) -> dict[str, Any]:
    progress_signals = progress_update_signals(profile)
    behind = progress_signals["behind"]
    low_now = [row for row in results if row["priority"] == "P4"]
    keep = [row["skill"] for row in route[:4]]
    cut = [row["skill"] for row in low_now[:4]]
    if progress_signals["cuda_detour"] and "CUDA fundamentals" not in cut:
        cut.insert(0, "CUDA fundamentals")
    if behind:
        next_7_days = [
            "Freeze new courses; work only on the current project, resume bullets, and applications.",
            "Cut every P3/P4 item until one visible artifact is shipped.",
            "Reduce project scope before reducing README, evaluation, demo, or resume proof quality.",
        ]
    else:
        next_7_days = [
            "Start the first P1 task and define a visible proof artifact before studying.",
            "Reserve at least one session for resume or application conversion.",
            "Review route weekly and cut low-ROI tasks when progress slips.",
        ]
    return {"behind": behind, "keep": keep, "cut": cut, "next_7_days": next_7_days}


def warning_messages(profile: dict[str, Any], results: list[dict[str, Any]], route: list[dict[str, Any]]) -> list[str]:
    messages: list[str] = []
    low_names = {row["skill"] for row in results if row["priority"] == "P4"}
    if "CUDA fundamentals" in low_names:
        messages.append("Do not start with CUDA unless the target posting explicitly asks for GPU kernels or systems optimization.")
    if "Deep theory proofs" in low_names:
        messages.append("Do not spend the first month only on theory notes; create project and interview proof in parallel.")
    flags = profile_flags(profile)
    if "resume_screening_risk" in flags:
        messages.append("A weak or generic resume is a routing blocker; rewrite bullets around shipped proof before adding more courses.")
    if "no_project_proof" in flags:
        messages.append("No project evidence means applications will look abstract; ship one scoped project before broad applications.")
    if "communication_risk" in flags:
        messages.append("Weak English communication can waste interviews; practice project explanations weekly.")
    summary = route_summary(route, profile)
    if not summary["fits_calendar"]:
        messages.append(
            f"Timeline mismatch: the minimum route needs about {summary['estimated_readiness_weeks']} focused week(s) at current hours, so scope must be cut or weekly hours increased."
        )
    elif not summary["fits_buffer"]:
        messages.append(
            "Buffer risk: the minimum route fits the calendar but leaves little slack for bugs, interviews, exams, or missed days."
        )
    return messages


def regret_items(results: list[dict[str, Any]], limit: int = 5) -> list[str]:
    candidates = [
        row for row in results if row["priority"] in {"P1", "P2"} and not row["already_has"] and row["regret"]
    ]
    candidates.sort(key=lambda row: (-row["hiring_roi"], row["hours"]))
    return [f"{row['skill']}: {row['regret']}" for row in candidates[:limit]]


def validation_errors(contract: dict[str, Any]) -> list[str]:
    return [
        *(f"missing required field: {field}" for field in contract["missing_required"]),
        *(f"invalid field: {field}" for field in contract["invalid_fields"]),
    ]


def validation_error_codes(contract: dict[str, Any]) -> list[str]:
    return [
        *(f"missing_required:{field}" for field in contract["missing_required"]),
        *(f"invalid_field:{field}" for field in contract["invalid_fields"]),
    ]


def validation_warnings(
    contract: dict[str, Any],
    flags: list[str],
    progress_signals: dict[str, bool],
) -> list[str]:
    return [
        *(f"missing recommended field: {field}" for field in contract["missing_recommended"]),
        *(f"profile flag: {flag}" for flag in flags),
        *([PROGRESS_ROUTE_CORRECTION_WARNING] if progress_signals["behind"] else []),
        *([PROGRESS_CUDA_DETOUR_WARNING] if progress_signals["cuda_detour"] else []),
    ]


def validation_warning_codes(
    contract: dict[str, Any],
    flags: list[str],
    progress_signals: dict[str, bool],
) -> list[str]:
    return [
        *(f"missing_recommended:{field}" for field in contract["missing_recommended"]),
        *(f"profile_flag:{flag}" for flag in flags),
        *([PROGRESS_ROUTE_CORRECTION_WARNING_CODE] if progress_signals["behind"] else []),
        *([PROGRESS_CUDA_DETOUR_WARNING_CODE] if progress_signals["cuda_detour"] else []),
    ]


def analyze(profile: dict[str, Any]) -> dict[str, Any]:
    role = canonical_role(str(profile.get("target_role", "")))
    results = [score_skill(skill, role, profile) for skill in SKILLS]
    results.sort(key=lambda row: (row["priority"], -row["hiring_roi"]))
    groups = classify(results)
    route = build_route(profile, results)
    return {
        "evidence_sources": _ROUTE_MODEL["evidence_sources"],
        "evidence_source_metadata": _ROUTE_MODEL["evidence_source_metadata"],
        "input_contract": profile_contract(profile),
        "profile_flags": profile_flags(profile),
        "target_role_key": role,
        "target_role_label": ROLE_LABELS.get(role, role),
        "capacity": route_capacity(profile),
        "route_summary": route_summary(route, profile),
        "roi_table": results,
        "critical_missing": groups["critical_missing"],
        "high_roi": groups["high_roi"],
        "low_roi": groups["low_roi"],
        "fake_productivity": groups["fake_productivity"],
        "minimum_offer_path": route,
        "current_diagnosis": current_diagnosis(profile, role, route),
        "weekly_plan": weekly_plan(profile, route),
        "route_correction": route_correction(profile, results, route),
        "project_suggestions": PROJECT_PLAYBOOKS.get(role, PROJECT_PLAYBOOKS["ai_engineer"]),
        "warnings": warning_messages(profile, results, route),
        "regret_prevention": regret_items(results),
    }


def validate_profile(profile: dict[str, Any]) -> dict[str, Any]:
    contract = profile_contract(profile)
    role = canonical_role(str(profile.get("target_role", "")))
    cap = route_capacity(profile)
    flags = profile_flags(profile)
    progress_signals = progress_update_signals(profile)
    valid = not contract["missing_required"] and not contract["invalid_fields"]
    return {
        "validation_schema_version": 2,
        "valid": valid,
        "target_role_key": role,
        "target_role_label": ROLE_LABELS.get(role, role),
        "input_contract": contract,
        "profile_flags": flags,
        "progress_update_signals": progress_signals,
        "capacity": cap,
        "error_codes": validation_error_codes(contract),
        "errors": validation_errors(contract),
        "warning_codes": validation_warning_codes(contract, flags, progress_signals),
        "warnings": validation_warnings(contract, flags, progress_signals),
    }


def table_row(values: list[Any]) -> str:
    return "| " + " | ".join(str(value) for value in values) + " |"


def markdown_locale(language: str) -> dict[str, Any]:
    if language != "zh":
        return {}
    return json.loads(MARKDOWN_ZH_CN_PATH.read_text(encoding="utf-8"))


def locale_get(labels: dict[str, Any], section: str, key: str, fallback: str = "") -> str:
    value = labels.get(section, {}).get(key, fallback)
    return str(value)


def translate_skill_name(skill_name: str, labels: dict[str, Any]) -> str:
    return str(labels.get("skill_names", {}).get(skill_name, skill_name))


def translate_skill_field(skill_name: str, field: str, fallback: str, labels: dict[str, Any]) -> str:
    return str(labels.get("skill_details", {}).get(skill_name, {}).get(field, fallback))


def translate_focus_text(text: str, labels: dict[str, Any]) -> str:
    translated = str(text)
    for skill_name in sorted(labels.get("skill_names", {}), key=len, reverse=True):
        translated = translated.replace(skill_name, translate_skill_name(skill_name, labels))
    return translated


def translate_deliverable(text: str, labels: dict[str, Any], rows: list[dict[str, Any]]) -> str:
    translated = translate_focus_text(text, labels)
    for row in rows:
        skill_name = str(row.get("skill", ""))
        details = labels.get("skill_details", {}).get(skill_name, {})
        if not skill_name or not isinstance(details, dict):
            continue
        for field in ("first_action", "proof", "why", "regret"):
            source = row.get(field)
            if isinstance(source, str) and source:
                translated = translated.replace(source, str(details.get(field, source)))
    for skill_name in labels.get("skill_details", {}):
        translated = translated.replace(
            f"{skill_name} Proof:",
            f"{translate_skill_name(skill_name, labels)} {locale_get(labels, 'fixed', 'deliverable_prefix', 'Proof:')}",
        )
    if translated.startswith("Resume/application/interview loop"):
        return locale_get(labels, "fixed", "resume_application_loop", translated)
    return translated.replace("Proof:", locale_get(labels, "fixed", "deliverable_prefix", "Proof:"))


def chinese_warning_messages(profile: dict[str, Any], analysis: dict[str, Any], labels: dict[str, Any]) -> list[str]:
    messages: list[str] = []
    low_names = {row["skill"] for row in analysis["roi_table"] if row["priority"] == "P4"}
    flags = set(analysis["profile_flags"])
    warnings = labels.get("warnings", {})
    if "CUDA fundamentals" in low_names and warnings.get("cuda"):
        messages.append(str(warnings["cuda"]))
    if "Deep theory proofs" in low_names and warnings.get("theory"):
        messages.append(str(warnings["theory"]))
    if "resume_screening_risk" in flags and warnings.get("resume"):
        messages.append(str(warnings["resume"]))
    if "no_project_proof" in flags and warnings.get("project"):
        messages.append(str(warnings["project"]))
    if "communication_risk" in flags and warnings.get("communication"):
        messages.append(str(warnings["communication"]))
    summary = analysis["route_summary"]
    if not summary["fits_calendar"] and warnings.get("timeline"):
        messages.append(str(warnings["timeline"]).format(weeks=summary["estimated_readiness_weeks"]))
    elif not summary["fits_buffer"] and warnings.get("buffer"):
        messages.append(str(warnings["buffer"]))
    return messages


def chinese_markdown_report(profile: dict[str, Any], analysis: dict[str, Any], labels: dict[str, Any]) -> str:
    route = analysis["minimum_offer_path"]
    contract = analysis["input_contract"]
    summary = analysis["route_summary"]
    cap = analysis["capacity"]
    fixed = labels.get("fixed", {})
    sections = labels["sections"]
    role_label = labels.get("role_labels", {}).get(analysis["target_role_key"], analysis["target_role_label"])
    lines = [
        f"# {labels['title']}",
        "",
        f"## 1. {sections[0]}",
        f"- {fixed['target_route'].format(role=role_label, weeks=cap['weeks'], weekly_hours=cap['weekly_hours'])}",
        f"- {fixed['usable_capacity'].format(usable_hours=cap['usable_hours'])}",
    ]
    flags = set(analysis["profile_flags"])
    if "no_project_proof" in flags:
        lines.append(f"- {fixed['main_blocker_no_project']}")
    if "resume_screening_risk" in flags:
        lines.append(f"- {fixed['resume_risk']}")
    if "short_timeline" in flags:
        lines.append(f"- {fixed['timeline_risk']}")
    if route:
        lines.append(f"- {fixed['first_move'].format(skill=translate_skill_name(route[0]['skill'], labels))}")
    lines.append(f"- {fixed['route_confidence'].format(confidence=contract['confidence'])}")
    if contract["assumptions"]:
        lines.extend(f"- {fixed['assumption'].format(item=item)}" for item in contract["assumptions"])
    if contract["missing_recommended"]:
        lines.append(f"- {fixed['missing_context'].format(items=', '.join(contract['missing_recommended'][:6]))}")

    lines.extend(
        [
            "",
            f"## 2. {sections[1]}",
            table_row(labels["table_headers"]["radar"]),
            table_row(["---", "---", "---:", "---", "---", "---"]),
        ]
    )
    for label, rows in (
        ("Critical missing", analysis["critical_missing"][:6]),
        ("High ROI", analysis["high_roi"][:8]),
        ("Low ROI now", analysis["low_roi"][:5]),
    ):
        for row in rows:
            lines.append(
                table_row(
                    [
                        labels["categories"].get(label, label),
                        translate_skill_name(row["skill"], labels),
                        row["hours"],
                        labels["roi_labels"].get(row["hiring_roi_label"], row["hiring_roi_label"]),
                        labels["priority_labels"].get(row["priority"], row["priority"]),
                        translate_skill_field(row["skill"], "proof", row["proof"], labels),
                    ]
                )
            )

    lines.extend(
        [
            "",
            f"## 3. {sections[2]}",
            table_row(labels["table_headers"]["sequence"]),
            table_row(["---", "---", "---", "---:", "---", "---", "---"]),
        ]
    )
    for row in route:
        lines.append(
            table_row(
                [
                    labels["priority_labels"].get(row["priority"], row["priority"]),
                    labels["stage_labels"].get(row["stage"], row["stage"]),
                    translate_skill_name(row["skill"], labels),
                    row["hours"],
                    labels["roi_labels"].get(row["hiring_roi_label"], row["hiring_roi_label"]),
                    translate_skill_field(row["skill"], "first_action", row["first_action"], labels),
                    translate_skill_field(row["skill"], "why", row["why"], labels),
                ]
            )
        )

    lines.extend(["", f"## 4. {sections[3]}"])
    for index, row in enumerate(route, start=1):
        lines.append(
            f"{index}. {translate_skill_name(row['skill'], labels)}: {fixed['produce']} {translate_skill_field(row['skill'], 'proof', row['proof'], labels)}"
        )
    lines.append(
        fixed["estimated_readiness"].format(
            weeks=summary["estimated_readiness_weeks"],
            hours=summary["total_route_hours"],
        )
    )

    lines.extend(
        [
            "",
            f"## 5. {sections[4]}",
            table_row(labels["table_headers"]["weekly"]),
            table_row(["---:", "---:", "---", "---"]),
        ]
    )
    for row in analysis["weekly_plan"]:
        lines.append(
            table_row(
                [
                    row["week"],
                    row["hours"],
                    translate_focus_text(row["focus"], labels),
                    translate_deliverable(row["deliverable"], labels, analysis["roi_table"]),
                ]
            )
        )

    lines.extend(["", f"## 6. {sections[5]}"])
    for message in chinese_warning_messages(profile, analysis, labels):
        lines.append(f"- {message}")
    for row in analysis["fake_productivity"][:3]:
        lines.append(f"- {translate_skill_name(row['skill'], labels)}: {translate_skill_field(row['skill'], 'why', row['why'], labels)}")

    lines.extend(["", f"## 7. {sections[6]}"])
    playbooks = labels.get("project_playbooks", {}).get(analysis["target_role_key"], [])
    for suggestion in playbooks or analysis["project_suggestions"]:
        lines.append(f"- {suggestion}")

    lines.extend(["", f"## 8. {sections[7]}"])
    for row in [item.split(": ", 1) for item in analysis["regret_prevention"]]:
        skill_name = row[0]
        fallback = row[1] if len(row) > 1 else ""
        lines.append(f"- {translate_skill_name(skill_name, labels)}: {translate_skill_field(skill_name, 'regret', fallback, labels)}")

    correction = analysis["route_correction"]
    keep = ", ".join(translate_skill_name(skill, labels) for skill in correction["keep"])
    cut = ", ".join(translate_skill_name(skill, labels) for skill in correction["cut"])
    next_items = labels["next_7_days"]["behind" if correction["behind"] else "normal"]
    lines.extend(["", f"## 9. {sections[8]}"])
    lines.append(f"- {fixed['behind_detected'].format(value=fixed['yes'] if correction['behind'] else fixed['no'])}")
    lines.append(f"- {fixed['keep'].format(items=keep or fixed['default_keep'])}")
    lines.append(f"- {fixed['cut'].format(items=cut or fixed['default_cut'])}")
    for item in next_items:
        lines.append(f"- {item}")

    return "\n".join(lines) + "\n"


def markdown_report(profile: dict[str, Any], analysis: dict[str, Any], language: str = "en") -> str:
    if language == "zh":
        return chinese_markdown_report(profile, analysis, markdown_locale(language))
    route = analysis["minimum_offer_path"]
    contract = analysis["input_contract"]
    summary = analysis["route_summary"]
    lines = [
        "# SkillGap Navigator Route",
        "",
        "## 1. Current Diagnosis",
    ]
    lines.extend(f"- {item}" for item in analysis["current_diagnosis"])
    lines.append(f"- Route confidence: {contract['confidence']}.")
    if contract["assumptions"]:
        lines.extend(f"- Assumption: {item}" for item in contract["assumptions"])
    if contract["missing_recommended"]:
        lines.append(f"- Missing context that would improve accuracy: {', '.join(contract['missing_recommended'][:6])}.")

    lines.extend(
        [
            "",
            "## 2. Skill Gap Radar",
            table_row(["Category", "Skill", "Hours", "ROI", "Priority", "Proof"]),
            table_row(["---", "---", "---:", "---", "---", "---"]),
        ]
    )
    for label, rows in (
        ("Critical missing", analysis["critical_missing"][:6]),
        ("High ROI", analysis["high_roi"][:8]),
        ("Low ROI now", analysis["low_roi"][:5]),
    ):
        for row in rows:
            lines.append(table_row([label, row["skill"], row["hours"], row["hiring_roi_label"], row["priority"], row["proof"]]))

    lines.extend(
        [
            "",
            "## 3. High ROI Learning Sequence",
            table_row(["Priority", "Stage", "Skill", "Hours", "Hiring ROI", "First action", "Why"]),
            table_row(["---", "---", "---", "---:", "---", "---", "---"]),
        ]
    )
    for row in route:
        lines.append(table_row([row["priority"], row["stage"], row["skill"], row["hours"], row["hiring_roi_label"], row["first_action"], row["why"]]))

    lines.extend(["", "## 4. Minimum Internship Path"])
    for index, row in enumerate(route, start=1):
        lines.append(f"{index}. {row['skill']}: produce {row['proof']}")
    lines.append(
        f"Estimated readiness: about {summary['estimated_readiness_weeks']} focused week(s) for {summary['total_route_hours']} route hour(s)."
    )

    lines.extend(
        [
            "",
            "## 5. Weekly Plan",
            table_row(["Week", "Hours", "Focus", "Deliverable"]),
            table_row(["---:", "---:", "---", "---"]),
        ]
    )
    for row in analysis["weekly_plan"]:
        lines.append(table_row([row["week"], row["hours"], row["focus"], row["deliverable"]]))

    lines.extend(["", "## 6. Avoid These Time Wasters"])
    for message in analysis["warnings"]:
        lines.append(f"- {message}")
    for row in analysis["fake_productivity"][:3]:
        lines.append(f"- {row['skill']}: {row['why']}")

    lines.extend(["", "## 7. Resume Project Suggestions"])
    for suggestion in analysis["project_suggestions"]:
        lines.append(f"- {suggestion}")

    lines.extend(["", "## 8. Risk Warnings"])
    for item in analysis["regret_prevention"]:
        lines.append(f"- {item}")

    correction = analysis["route_correction"]
    lines.extend(["", "## 9. Weekly Adjustment Strategy"])
    lines.append(f"- Behind schedule detected: {correction['behind']}")
    lines.append(f"- Keep: {', '.join(correction['keep']) or 'the top P1 route items'}")
    lines.append(f"- Cut or defer: {', '.join(correction['cut']) or 'P3/P4 tasks'}")
    for item in correction["next_7_days"]:
        lines.append(f"- {item}")

    return "\n".join(lines) + "\n"


def evidence_summary(row: dict[str, Any], evidence_sources: dict[str, str]) -> str:
    refs = row.get("evidence_refs", [])
    if not refs:
        return "No evidence refs attached."
    return "; ".join(f"{ref}: {evidence_sources.get(ref, 'missing evidence source')}" for ref in refs)


def audit_item(row: dict[str, Any], evidence_sources: dict[str, str]) -> dict[str, Any]:
    refs = [str(ref) for ref in row.get("evidence_refs", [])]
    return {
        "skill": row["skill"],
        "priority": row["priority"],
        "stage": row["stage"],
        "hours": row["hours"],
        "hiring_roi": row["hiring_roi"],
        "hiring_roi_label": row["hiring_roi_label"],
        "relevance": row["relevance"],
        "why": row["why"],
        "proof": row["proof"],
        "evidence_refs": refs,
        "evidence_rationales": {ref: evidence_sources.get(ref, "") for ref in refs},
    }


def compact_audit_item(row: dict[str, Any]) -> dict[str, Any]:
    refs = [str(ref) for ref in row.get("evidence_refs", [])]
    return {
        "skill": row["skill"],
        "priority": row["priority"],
        "stage": row["stage"],
        "hours": row["hours"],
        "hiring_roi_label": row["hiring_roi_label"],
        "relevance": row["relevance"],
        "evidence_refs": refs,
        "evidence_ref_count": len(refs),
    }


def audit_decision_rows(analysis: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    route = analysis["minimum_offer_path"]
    p1_rows = [row for row in analysis["roi_table"] if row["priority"] == "P1" and not row["already_has"]]
    defer_rows = [row for row in analysis["roi_table"] if row["priority"] == "P4" and not row["already_has"]]
    return route, p1_rows, defer_rows


def audit_payload(profile: dict[str, Any], analysis: dict[str, Any]) -> dict[str, Any]:
    evidence_sources = analysis["evidence_sources"]
    evidence_source_metadata = analysis["evidence_source_metadata"]
    route, p1_rows, defer_rows = audit_decision_rows(analysis)
    return {
        "audit_schema_version": 2,
        "target_role_key": analysis["target_role_key"],
        "target_role_label": analysis["target_role_label"],
        "evidence_source_metadata": evidence_source_metadata,
        "counts": {
            "evidence_sources": len(evidence_sources),
            "skills_scored": len(analysis["roi_table"]),
            "minimum_path_items": len(route),
            "p1_decisions": len(p1_rows),
            "defer_decisions": len(defer_rows),
            "warnings": len(analysis["warnings"]),
        },
        "route_summary": analysis["route_summary"],
        "minimum_path": [audit_item(row, evidence_sources) for row in route],
        "p1_decisions": [audit_item(row, evidence_sources) for row in p1_rows],
        "defer_decisions": [audit_item(row, evidence_sources) for row in defer_rows],
        "route_correction": analysis["route_correction"],
        "warnings": analysis["warnings"],
    }


def compact_audit_payload(profile: dict[str, Any], analysis: dict[str, Any]) -> dict[str, Any]:
    route, p1_rows, defer_rows = audit_decision_rows(analysis)
    top_p1_checks = [compact_audit_item(row) for row in p1_rows[:COMPACT_AUDIT_P1_LIMIT]]
    defer_checks = [compact_audit_item(row) for row in defer_rows[:COMPACT_AUDIT_DEFER_LIMIT]]
    return {
        "compact_audit_schema_version": 1,
        "target_role_key": analysis["target_role_key"],
        "target_role_label": analysis["target_role_label"],
        "counts": {
            "evidence_sources": len(analysis["evidence_sources"]),
            "skills_scored": len(analysis["roi_table"]),
            "minimum_path_items": len(route),
            "p1_decisions_available": len(p1_rows),
            "p1_checks_returned": len(top_p1_checks),
            "defer_decisions_available": len(defer_rows),
            "defer_checks_returned": len(defer_checks),
            "warnings": len(analysis["warnings"]),
        },
        "route_summary": analysis["route_summary"],
        "minimum_path": [compact_audit_item(row) for row in route],
        "top_p1_checks": top_p1_checks,
        "defer_checks": defer_checks,
        "route_correction": analysis["route_correction"],
        "warnings": analysis["warnings"],
    }


def audit_report(profile: dict[str, Any], analysis: dict[str, Any]) -> str:
    evidence_sources = analysis["evidence_sources"]
    evidence_source_metadata = analysis["evidence_source_metadata"]
    route, p1_rows, defer_rows = audit_decision_rows(analysis)
    lines = [
        "# SkillGap Navigator Audit",
        "",
        "## Route Model Evidence",
        f"- Target role: {analysis['target_role_label']} ({analysis['target_role_key']}).",
        f"- Evidence sources loaded: {len(evidence_sources)}.",
        f"- Evidence metadata records loaded: {len(evidence_source_metadata)}.",
        f"- Skills scored: {len(analysis['roi_table'])}.",
        f"- Minimum path items: {len(route)}.",
        "",
        "## Minimum Path Evidence",
        table_row(["Skill", "Priority", "ROI", "Evidence refs", "Evidence rationale"]),
        table_row(["---", "---", "---", "---", "---"]),
    ]
    for row in route:
        lines.append(
            table_row(
                [
                    row["skill"],
                    row["priority"],
                    row["hiring_roi_label"],
                    ", ".join(row.get("evidence_refs", [])),
                    evidence_summary(row, evidence_sources),
                ]
            )
        )

    lines.extend(
        [
            "",
            "## P1 Decision Audit",
            table_row(["Skill", "Relevance", "Hours", "Why", "Evidence refs"]),
            table_row(["---", "---:", "---:", "---", "---"]),
        ]
    )
    for row in p1_rows[:FULL_AUDIT_P1_LIMIT]:
        lines.append(
            table_row(
                [
                    row["skill"],
                    row["relevance"],
                    row["hours"],
                    row["why"],
                    ", ".join(row.get("evidence_refs", [])),
                ]
            )
        )

    lines.extend(
        [
            "",
            "## Defer Decision Audit",
            table_row(["Skill", "Priority", "Relevance", "Hours", "Why", "Evidence rationale"]),
            table_row(["---", "---", "---:", "---:", "---", "---"]),
        ]
    )
    for row in defer_rows[:FULL_AUDIT_DEFER_LIMIT]:
        lines.append(
            table_row(
                [
                    row["skill"],
                    row["priority"],
                    row["relevance"],
                    row["hours"],
                    row["why"],
                    evidence_summary(row, evidence_sources),
                ]
            )
        )
    if not defer_rows:
        lines.append("- No P4 items for this profile.")

    lines.extend(
        [
            "",
            "## Route Risks",
        ]
    )
    for warning in analysis["warnings"]:
        lines.append(f"- {warning}")

    return "\n".join(lines) + "\n"


def compact_audit_report(profile: dict[str, Any], analysis: dict[str, Any]) -> str:
    route, p1_rows, defer_rows = audit_decision_rows(analysis)
    lines = [
        "# SkillGap Navigator Compact Audit",
        f"- Target role: {analysis['target_role_label']} ({analysis['target_role_key']}).",
        f"- Evidence sources: {len(analysis['evidence_sources'])}.",
        f"- Evidence metadata records: {len(analysis['evidence_source_metadata'])}.",
        f"- Skills scored: {len(analysis['roi_table'])}.",
        f"- Minimum path items: {len(route)}.",
        "",
        "## Minimum Path",
    ]
    for row in route:
        lines.append(
            f"- {row['skill']} [{row['priority']}, {row['hiring_roi_label']}]: refs={', '.join(row.get('evidence_refs', []))}"
        )

    lines.extend(["", "## Top P1 Checks"])
    for row in p1_rows[:COMPACT_AUDIT_P1_LIMIT]:
        lines.append(
            f"- {row['skill']}: relevance={row['relevance']}, hours={row['hours']}, refs={', '.join(row.get('evidence_refs', []))}"
        )

    lines.extend(["", "## Defer Checks"])
    if defer_rows:
        for row in defer_rows[:COMPACT_AUDIT_DEFER_LIMIT]:
            lines.append(
                f"- {row['skill']}: relevance={row['relevance']}, hours={row['hours']}, refs={', '.join(row.get('evidence_refs', []))}"
            )
    else:
        lines.append("- No P4 items for this profile.")

    lines.extend(["", "## Risk Count", f"- Warnings: {len(analysis['warnings'])}."])
    return "\n".join(lines) + "\n"


def progress_marker_risk_rows(model: dict[str, Any]) -> list[dict[str, Any]]:
    marker_fields = ("behind_markers", "cuda_markers")
    markers_by_field = {
        field: [str(marker) for marker in model.get(field, []) if str(marker).strip()]
        for field in marker_fields
    }
    all_markers = [
        (field, marker)
        for field, markers in markers_by_field.items()
        for marker in markers
    ]
    rows: list[dict[str, Any]] = []

    for field, marker in all_markers:
        risk_codes: list[str] = []
        if PROGRESS_ASCII_MARKER_CHARACTER_PATTERN.search(marker):
            compact_marker = re.sub(r"[^a-z0-9]", "", marker)
            tokens = [token for token in re.split(r"[^a-z0-9]+", marker) if token]
            if len(tokens) == 1 and len(compact_marker) <= PROGRESS_SHORT_ASCII_MARKER_MAX_LENGTH:
                risk_codes.append("short_ascii_single_token")

        for other_field, other_marker in all_markers:
            if (field, marker) == (other_field, other_marker):
                continue
            if marker in other_marker:
                risk_codes.append("substring_of_another_marker")
                break

        if risk_codes:
            rows.append(
                {
                    "field": field,
                    "marker": marker,
                    "risk_codes": sorted(set(risk_codes)),
                }
            )

    return rows


def progress_marker_overlap_rows(model: dict[str, Any]) -> list[dict[str, Any]]:
    marker_fields = ("behind_markers", "cuda_markers")
    progress_markers = [
        (field, str(marker))
        for field in marker_fields
        for marker in model.get(field, [])
        if str(marker).strip()
    ]
    negation_prefixes = [
        str(prefix)
        for prefix in model.get("chinese_negation_prefixes", [])
        if str(prefix).strip()
    ]
    rows: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str, str, str, int]] = set()

    for prefix in negation_prefixes:
        for negated_field, negated_marker in progress_markers:
            if PROGRESS_ASCII_MARKER_CHARACTER_PATTERN.search(negated_marker):
                continue
            sample = prefix + negated_marker
            for overlap_field, overlap_marker in progress_markers:
                if PROGRESS_ASCII_MARKER_CHARACTER_PATTERN.search(overlap_marker):
                    continue
                for overlap_start in progress_marker_indices(sample, overlap_marker):
                    if overlap_marker == negated_marker and overlap_start == len(prefix):
                        continue
                    if progress_marker_is_negated(sample, overlap_start):
                        continue
                    key = (
                        prefix,
                        negated_field,
                        negated_marker,
                        overlap_field,
                        overlap_marker,
                        overlap_start,
                    )
                    if key in seen:
                        continue
                    seen.add(key)
                    rows.append(
                        {
                            "negation_prefix": prefix,
                            "negated_field": negated_field,
                            "negated_marker": negated_marker,
                            "overlap_field": overlap_field,
                            "overlap_marker": overlap_marker,
                            "sample": sample,
                            "overlap_start": overlap_start,
                            "risk_code": "chinese_negation_prefix_creates_marker",
                        }
                    )
                    break

    return rows


def progress_distribution_warning_rows(
    language_counts: Counter[str], intent_counts: Counter[str]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    distribution_specs = (
        (
            "language",
            language_counts,
            PROGRESS_LANGUAGE_DISTRIBUTION_WARNING_SHARE,
            "marker_distribution:language_dominance",
        ),
        (
            "intent",
            intent_counts,
            PROGRESS_INTENT_DISTRIBUTION_WARNING_SHARE,
            "marker_distribution:intent_dominance",
        ),
    )

    for dimension, counts, threshold, warning_code in distribution_specs:
        total = sum(count for key, count in counts.items() if key)
        if total <= 0:
            continue
        for value in sorted(key for key in counts if key):
            count = counts[value]
            share = count / total
            if share >= threshold:
                rows.append(
                    {
                        "dimension": dimension,
                        "value": value,
                        "count": count,
                        "total": total,
                        "share": round(share, 3),
                        "threshold": threshold,
                        "warning_code": warning_code,
                    }
                )

    return rows


def progress_update_corpus_distribution_warning_rows(
    language_counts: Counter[str], signal_family_counts: Counter[str]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    distribution_specs = (
        (
            "language",
            language_counts,
            PROGRESS_CORPUS_LANGUAGE_DISTRIBUTION_WARNING_SHARE,
            "corpus_distribution:language_dominance",
        ),
        (
            "signal_family",
            signal_family_counts,
            PROGRESS_CORPUS_SIGNAL_FAMILY_DISTRIBUTION_WARNING_SHARE,
            "corpus_distribution:signal_family_dominance",
        ),
    )

    for dimension, counts, threshold, warning_code in distribution_specs:
        total = sum(count for key, count in counts.items() if key)
        if total <= 0:
            continue
        for value in sorted(key for key in counts if key):
            count = counts[value]
            share = count / total
            if share >= threshold:
                rows.append(
                    {
                        "dimension": dimension,
                        "value": value,
                        "count": count,
                        "total": total,
                        "share": round(share, 3),
                        "threshold": threshold,
                        "warning_code": warning_code,
                    }
                )

    return rows


def progress_phrase_matrix_distribution_warning_rows(
    language_counts: Counter[str], signal_family_counts: Counter[str]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    distribution_specs = (
        (
            "language",
            language_counts,
            PROGRESS_PHRASE_LANGUAGE_DISTRIBUTION_WARNING_SHARE,
            "phrase_matrix_distribution:language_dominance",
        ),
        (
            "signal_family",
            signal_family_counts,
            PROGRESS_PHRASE_SIGNAL_FAMILY_DISTRIBUTION_WARNING_SHARE,
            "phrase_matrix_distribution:signal_family_dominance",
        ),
    )

    for dimension, counts, threshold, warning_code in distribution_specs:
        total = sum(count for key, count in counts.items() if key)
        if total <= 0:
            continue
        for value in sorted(key for key in counts if key):
            count = counts[value]
            share = count / total
            if share >= threshold:
                rows.append(
                    {
                        "dimension": dimension,
                        "value": value,
                        "count": count,
                        "total": total,
                        "share": round(share, 3),
                        "threshold": threshold,
                        "warning_code": warning_code,
                    }
                )

    return rows


def progress_phrase_matrix_coverage_target_rows(
    coverage_targets: dict[str, Any], language_counts: Counter[str], signal_family_counts: Counter[str]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    coverage_specs = (
        (
            "language",
            "languages",
            language_counts,
            "phrase_matrix_coverage:language_minimum",
        ),
        (
            "signal_family",
            "signal_families",
            signal_family_counts,
            "phrase_matrix_coverage:signal_family_minimum",
        ),
    )

    for dimension, target_key, counts, target_code in coverage_specs:
        targets = coverage_targets.get(target_key, [])
        if not isinstance(targets, list):
            continue
        for target in targets:
            if not isinstance(target, dict):
                continue
            value = str(target.get("value", ""))
            minimum_value = target.get("minimum_phrases", 0)
            minimum = minimum_value if isinstance(minimum_value, int) and not isinstance(minimum_value, bool) else 0
            count = counts.get(value, 0)
            missing_count = max(0, minimum - count)
            rows.append(
                {
                    "dimension": dimension,
                    "value": value,
                    "count": count,
                    "minimum": minimum,
                    "missing_count": missing_count,
                    "status": "pass" if missing_count == 0 else "fail",
                    "target_code": target_code,
                }
            )

    return rows


def progress_false_positive_filter_rows(model: dict[str, Any]) -> list[dict[str, Any]]:
    filters = model.get("false_positive_suffix_patterns", {})
    if not isinstance(filters, dict):
        return []

    rows: list[dict[str, Any]] = []
    for marker in sorted(filters):
        patterns = filters[marker]
        pattern_values = [str(pattern) for pattern in patterns] if isinstance(patterns, list) else []
        rows.append(
            {
                "marker": str(marker),
                "pattern_count": len(pattern_values),
                "patterns": pattern_values,
            }
        )
    return rows


def progress_signal_health_payload(model: dict[str, Any]) -> dict[str, Any]:
    errors = validate_progress_signal_model(model)
    marker_language_counts: Counter[str] = Counter()
    marker_intent_counts: Counter[str] = Counter()
    marker_field_counts: Counter[str] = Counter()
    marker_example_count = 0
    marker_groups = model.get("marker_groups", [])
    if isinstance(marker_groups, list):
        for group in marker_groups:
            if not isinstance(group, dict):
                continue
            markers = group.get("markers", [])
            if not isinstance(markers, list):
                continue
            marker_count = len(markers)
            marker_language_counts[str(group.get("language", ""))] += marker_count
            marker_intent_counts[str(group.get("intent", ""))] += marker_count
            marker_field_counts[str(group.get("field", ""))] += marker_count
            examples = group.get("examples", [])
            if isinstance(examples, list):
                marker_example_count += len(examples)
    marker_risks = progress_marker_risk_rows(model)
    distribution_warnings = progress_distribution_warning_rows(marker_language_counts, marker_intent_counts)
    false_positive_filters = progress_false_positive_filter_rows(model)
    false_positive_suffix_patterns = model.get("false_positive_suffix_patterns", {})
    marker_overlaps = progress_marker_overlap_rows(model)
    false_positive_marker_count = (
        len(false_positive_suffix_patterns) if isinstance(false_positive_suffix_patterns, dict) else 0
    )
    false_positive_pattern_count = 0
    if isinstance(false_positive_suffix_patterns, dict):
        false_positive_pattern_count = sum(
            len(patterns) for patterns in false_positive_suffix_patterns.values() if isinstance(patterns, list)
        )

    return {
        "schema_version": model.get("schema_version"),
        "validation_status": "pass" if not errors else "fail",
        "validation_errors": errors,
        "behind_marker_count": len(model.get("behind_markers", [])),
        "cuda_marker_count": len(model.get("cuda_markers", [])),
        "chinese_negation_prefix_count": len(model.get("chinese_negation_prefixes", [])),
        "marker_group_count": len(marker_groups) if isinstance(marker_groups, list) else 0,
        "marker_example_count": marker_example_count,
        "false_positive_marker_count": false_positive_marker_count,
        "false_positive_pattern_count": false_positive_pattern_count,
        "false_positive_filters": false_positive_filters,
        "marker_language_counts": {key: marker_language_counts[key] for key in sorted(marker_language_counts) if key},
        "marker_intent_counts": {key: marker_intent_counts[key] for key in sorted(marker_intent_counts) if key},
        "marker_field_counts": {key: marker_field_counts[key] for key in sorted(marker_field_counts) if key},
        "marker_risk_count": len(marker_risks),
        "marker_risks": marker_risks,
        "marker_overlap_count": len(marker_overlaps),
        "marker_overlaps": marker_overlaps,
        "distribution_warning_count": len(distribution_warnings),
        "distribution_warnings": distribution_warnings,
        "has_english_negation_pattern": bool(model.get("english_negation_prefix_pattern")),
        "has_chinese_negation_pattern": bool(model.get("chinese_negation_prefix_pattern")),
    }


def progress_phrase_matrix_health_payload(matrix: dict[str, Any]) -> dict[str, Any]:
    errors = validate_progress_phrase_matrix(matrix)
    templates = matrix.get("templates", {})
    coverage_target_config = matrix.get("coverage_targets", {})
    taxonomy_languages = progress_phrase_taxonomy_list(matrix, "languages")
    taxonomy_signal_families = progress_phrase_taxonomy_list(matrix, "signal_families")
    cases = matrix.get("cases", [])
    phrase_rows: list[dict[str, Any]] = []
    rendered_signal_mismatches: list[dict[str, Any]] = []
    language_counts: Counter[str] = Counter()
    signal_family_counts: Counter[str] = Counter()
    phrase_count = 0
    rendered_phrase_count = 0

    if not isinstance(templates, dict):
        templates = {}
    if isinstance(cases, list):
        for case in cases:
            if not isinstance(case, dict):
                continue
            language = str(case.get("language", ""))
            signal_family = str(case.get("signal_family", ""))
            phrases = case.get("phrases", [])
            expected_signals = case.get("expected_signals", {})
            if not isinstance(phrases, list):
                phrases = []
            if not isinstance(expected_signals, dict):
                expected_signals = {}
            phrase_values = [str(phrase) for phrase in phrases if str(phrase).strip()]
            phrase_count += len(phrase_values)
            if language:
                language_counts[language] += len(phrase_values)
            if signal_family:
                signal_family_counts[signal_family] += len(phrase_values)
            behind = bool(expected_signals.get("behind"))
            cuda_detour = bool(expected_signals.get("cuda_detour"))
            phrase_rows.append(
                {
                    "name": str(case.get("name", "")),
                    "language": language,
                    "signal_family": signal_family,
                    "phrase_count": len(phrase_values),
                    "behind": behind,
                    "cuda_detour": cuda_detour,
                }
            )
            template = templates.get(language)
            if not isinstance(template, str) or "{phrase}" not in template:
                continue
            for phrase in phrase_values:
                try:
                    progress_update = template.format(phrase=phrase)
                except (KeyError, ValueError) as exc:
                    rendered_signal_mismatches.append(
                        {
                            "case": str(case.get("name", "")),
                            "phrase": phrase,
                            "reason": f"template format failed: {exc}",
                            "expected_signals": {
                                "present": bool(expected_signals.get("present")),
                                "behind": behind,
                                "cuda_detour": cuda_detour,
                            },
                            "actual_signals": {
                                "present": False,
                                "behind": False,
                                "cuda_detour": False,
                            },
                        }
                    )
                    continue
                rendered_phrase_count += 1
                actual_signals = progress_update_signals({"progress_update": progress_update})
                expected_signal_row = {
                    "present": bool(expected_signals.get("present")),
                    "behind": behind,
                    "cuda_detour": cuda_detour,
                }
                if actual_signals != expected_signal_row:
                    rendered_signal_mismatches.append(
                        {
                            "case": str(case.get("name", "")),
                            "phrase": phrase,
                            "reason": "signal mismatch",
                            "expected_signals": expected_signal_row,
                            "actual_signals": actual_signals,
                        }
                    )

    distribution_warnings = progress_phrase_matrix_distribution_warning_rows(language_counts, signal_family_counts)
    coverage_targets = progress_phrase_matrix_coverage_target_rows(
        coverage_target_config if isinstance(coverage_target_config, dict) else {},
        language_counts,
        signal_family_counts,
    )
    coverage_gaps = [row for row in coverage_targets if row["status"] != "pass"]
    return {
        "schema_version": matrix.get("schema_version"),
        "validation_status": "pass" if not errors and not rendered_signal_mismatches else "fail",
        "validation_errors": errors,
        "case_count": len(phrase_rows),
        "phrase_count": phrase_count,
        "rendered_phrase_count": rendered_phrase_count,
        "taxonomy_language_count": len(taxonomy_languages),
        "taxonomy_languages": taxonomy_languages,
        "taxonomy_signal_family_count": len(taxonomy_signal_families),
        "taxonomy_signal_families": taxonomy_signal_families,
        "language_counts": {key: language_counts[key] for key in sorted(language_counts) if key},
        "signal_family_counts": {
            key: signal_family_counts[key] for key in sorted(signal_family_counts) if key
        },
        "coverage_target_count": len(coverage_targets),
        "coverage_gap_count": len(coverage_gaps),
        "coverage_targets": coverage_targets,
        "coverage_gaps": coverage_gaps,
        "distribution_warning_count": len(distribution_warnings),
        "distribution_warnings": distribution_warnings,
        "rendered_signal_mismatch_count": len(rendered_signal_mismatches),
        "rendered_signal_mismatches": rendered_signal_mismatches,
        "case_rows": phrase_rows,
    }


def progress_update_corpus_health_payload(corpus: dict[str, Any]) -> dict[str, Any]:
    errors = validate_progress_update_corpus(corpus)
    cases = corpus.get("cases", [])
    case_rows: list[dict[str, Any]] = []
    warning_code_counts: Counter[str] = Counter()
    language_counts: Counter[str] = Counter()
    case_type_counts: Counter[str] = Counter()
    signal_family_counts: Counter[str] = Counter()
    behind_case_count = 0
    cuda_detour_case_count = 0
    clean_case_count = 0

    if isinstance(cases, list):
        for case in cases:
            if not isinstance(case, dict):
                continue
            expected_signals = case.get("expected_signals", {})
            expected_warning_codes = case.get("expected_warning_codes", [])
            if not isinstance(expected_signals, dict):
                expected_signals = {}
            if not isinstance(expected_warning_codes, list):
                expected_warning_codes = []

            behind = bool(expected_signals.get("behind"))
            cuda_detour = bool(expected_signals.get("cuda_detour"))
            if behind:
                behind_case_count += 1
            if cuda_detour:
                cuda_detour_case_count += 1
            if not behind and not cuda_detour:
                clean_case_count += 1

            warning_codes = [str(code) for code in expected_warning_codes]
            warning_code_counts.update(warning_codes)
            language = str(case.get("language", ""))
            case_type = str(case.get("case_type", ""))
            signal_family = str(case.get("signal_family", ""))
            if language:
                language_counts[language] += 1
            if case_type:
                case_type_counts[case_type] += 1
            if signal_family:
                signal_family_counts[signal_family] += 1
            progress_update = str(case.get("progress_update", ""))
            case_rows.append(
                {
                    "name": str(case.get("name", "")),
                    "language": language,
                    "case_type": case_type,
                    "signal_family": signal_family,
                    "text_length": len(progress_update),
                    "behind": behind,
                    "cuda_detour": cuda_detour,
                    "expected_warning_codes": warning_codes,
                }
            )

    fixed_warning_codes = ("progress_update:cuda_detour", "progress_update:route_correction")
    distribution_warnings = progress_update_corpus_distribution_warning_rows(language_counts, signal_family_counts)
    return {
        "schema_version": corpus.get("schema_version"),
        "validation_status": "pass" if not errors else "fail",
        "validation_errors": errors,
        "case_count": len(case_rows),
        "behind_case_count": behind_case_count,
        "cuda_detour_case_count": cuda_detour_case_count,
        "clean_case_count": clean_case_count,
        "warning_code_counts": {code: warning_code_counts.get(code, 0) for code in fixed_warning_codes},
        "language_counts": {key: language_counts[key] for key in sorted(language_counts) if key},
        "case_type_counts": {key: case_type_counts[key] for key in sorted(case_type_counts) if key},
        "signal_family_counts": {key: signal_family_counts[key] for key in sorted(signal_family_counts) if key},
        "distribution_warning_count": len(distribution_warnings),
        "distribution_warnings": distribution_warnings,
        "case_rows": case_rows,
    }


def progress_taxonomy_alignment_health_payload(
    progress_phrase_matrix: dict[str, Any], progress_update_corpus: dict[str, Any]
) -> dict[str, Any]:
    phrase_languages = progress_phrase_taxonomy_list(progress_phrase_matrix, "languages")
    phrase_signal_families = progress_phrase_taxonomy_list(progress_phrase_matrix, "signal_families")
    corpus_language_values: set[str] = set()
    corpus_signal_family_values: set[str] = set()
    cases = progress_update_corpus.get("cases", [])
    if isinstance(cases, list):
        for case in cases:
            if not isinstance(case, dict):
                continue
            language = case.get("language")
            signal_family = case.get("signal_family")
            if isinstance(language, str) and language.strip():
                corpus_language_values.add(language)
            if isinstance(signal_family, str) and signal_family.strip():
                corpus_signal_family_values.add(signal_family)

    corpus_languages = sorted(corpus_language_values)
    corpus_signal_families = sorted(corpus_signal_family_values)
    phrase_language_set = set(phrase_languages)
    phrase_signal_family_set = set(phrase_signal_families)
    corpus_language_set = set(corpus_languages)
    corpus_signal_family_set = set(corpus_signal_families)

    missing_corpus_languages = sorted(phrase_language_set - corpus_language_set)
    extra_corpus_languages = sorted(corpus_language_set - phrase_language_set)
    missing_corpus_signal_families = sorted(phrase_signal_family_set - corpus_signal_family_set)
    extra_corpus_signal_families = sorted(corpus_signal_family_set - phrase_signal_family_set)
    validation_errors = [
        *(f"corpus missing phrase taxonomy language: {language}" for language in missing_corpus_languages),
        *(f"corpus has language outside phrase taxonomy: {language}" for language in extra_corpus_languages),
        *(
            f"corpus missing phrase taxonomy signal_family: {signal_family}"
            for signal_family in missing_corpus_signal_families
        ),
        *(
            f"corpus has signal_family outside phrase taxonomy: {signal_family}"
            for signal_family in extra_corpus_signal_families
        ),
    ]

    return {
        "validation_status": "pass" if not validation_errors else "fail",
        "validation_errors": validation_errors,
        "alignment_gap_count": len(validation_errors),
        "phrase_language_count": len(phrase_languages),
        "phrase_languages": phrase_languages,
        "corpus_language_count": len(corpus_languages),
        "corpus_languages": corpus_languages,
        "missing_corpus_languages": missing_corpus_languages,
        "extra_corpus_languages": extra_corpus_languages,
        "phrase_signal_family_count": len(phrase_signal_families),
        "phrase_signal_families": phrase_signal_families,
        "corpus_signal_family_count": len(corpus_signal_families),
        "corpus_signal_families": corpus_signal_families,
        "missing_corpus_signal_families": missing_corpus_signal_families,
        "extra_corpus_signal_families": extra_corpus_signal_families,
    }


def route_model_health_payload(
    model: dict[str, Any],
    progress_signal_model: dict[str, Any] = _PROGRESS_SIGNAL_MODEL,
    progress_phrase_matrix: dict[str, Any] | None = None,
    progress_update_corpus: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if progress_phrase_matrix is None:
        progress_phrase_matrix = load_progress_phrase_matrix()
    if progress_update_corpus is None:
        progress_update_corpus = load_progress_update_corpus()
    errors = validate_route_model(model)
    skills = model["skills"]
    role_labels = model["role_labels"]
    role_seeds = model["role_seeds"]
    evidence_metadata = model["evidence_source_metadata"]

    stage_counts: dict[str, int] = {}
    for skill in skills:
        stage = str(skill["stage"])
        stage_counts[stage] = stage_counts.get(stage, 0) + 1

    source_type_counts: dict[str, int] = {}
    for metadata in evidence_metadata.values():
        source_type = str(metadata["source_type"])
        source_type_counts[source_type] = source_type_counts.get(source_type, 0) + 1

    skill_by_name = {str(skill["name"]): skill for skill in skills}
    role_seed_coverage: list[dict[str, Any]] = []
    for role in sorted(role_labels):
        seeds = [str(seed) for seed in role_seeds[role]]
        stages: set[str] = set()
        evidence_refs: set[str] = set()
        for seed in seeds:
            skill = skill_by_name[seed]
            stages.add(str(skill["stage"]))
            evidence_refs.update(str(ref) for ref in skill.get("evidence_refs", []))
        role_seed_coverage.append(
            {
                "role": role,
                "seed_count": len(seeds),
                "stages": sorted(stages),
                "evidence_ref_count": len(evidence_refs),
                "evidence_refs": sorted(evidence_refs),
                "has_screening": "screening" in stages,
                "has_proof": bool(stages.intersection({"project", "interview"})),
                "has_application": "application" in stages,
            }
        )

    deferred_skills = []
    for skill in skills:
        if str(skill["stage"]) != "defer":
            continue
        deferred_skills.append(
            {
                "skill": str(skill["name"]),
                "impact": float(skill["impact"]),
                "max_role_relevance": max(float(value) for value in skill["roles"].values()),
                "evidence_refs": [str(ref) for ref in skill["evidence_refs"]],
            }
        )

    progress_signal_health = progress_signal_health_payload(progress_signal_model)
    progress_phrase_matrix_health = progress_phrase_matrix_health_payload(progress_phrase_matrix)
    progress_update_corpus_health = progress_update_corpus_health_payload(progress_update_corpus)
    progress_taxonomy_alignment_health = progress_taxonomy_alignment_health_payload(
        progress_phrase_matrix, progress_update_corpus
    )
    aggregate_errors = list(errors)
    component_health = (
        ("progress_signal_health", progress_signal_health),
        ("progress_phrase_matrix_health", progress_phrase_matrix_health),
        ("progress_update_corpus_health", progress_update_corpus_health),
        ("progress_taxonomy_alignment_health", progress_taxonomy_alignment_health),
    )
    gate_failure_metadata = {
        "route_model": {
            "severity": "critical",
            "owner_hint": "route_model",
            "affected_paths": ["assets/route_model.json"],
            "affected_refs": ["assets/route_model.json#/"],
            "affected_ref_asset": "assets/route_model.json",
            "remediation_action_code": "route_model:fix_contract",
            "remediation_summary": "Fix route model validation errors before publishing model health.",
        },
        "progress_signal_health": {
            "severity": "critical",
            "owner_hint": "progress_signal_model",
            "affected_paths": ["assets/progress_signal_model.json"],
            "affected_refs": ["assets/progress_signal_model.json#/"],
            "affected_ref_asset": "assets/progress_signal_model.json",
            "remediation_action_code": "progress_signal_model:fix_contract",
            "remediation_summary": "Fix progress signal model validation errors or marker drift.",
        },
        "progress_phrase_matrix_health": {
            "severity": "high",
            "owner_hint": "progress_phrase_matrix",
            "affected_paths": ["assets/progress_phrase_matrix.json"],
            "affected_refs": ["assets/progress_phrase_matrix.json#/cases"],
            "affected_ref_asset": "assets/progress_phrase_matrix.json",
            "remediation_action_code": "progress_phrase_matrix:fix_contract",
            "remediation_summary": "Fix phrase matrix cases, templates, taxonomy, or coverage.",
        },
        "progress_update_corpus_health": {
            "severity": "high",
            "owner_hint": "progress_update_corpus",
            "affected_paths": ["assets/progress_update_corpus.json"],
            "affected_refs": ["assets/progress_update_corpus.json#/cases"],
            "affected_ref_asset": "assets/progress_update_corpus.json",
            "remediation_action_code": "progress_update_corpus:fix_contract",
            "remediation_summary": "Fix corpus cases, expected signals, or warning codes.",
        },
        "progress_taxonomy_alignment_health": {
            "severity": "high",
            "owner_hint": "taxonomy_alignment",
            "affected_paths": ["assets/progress_phrase_matrix.json", "assets/progress_update_corpus.json"],
            "affected_refs": [
                "assets/progress_phrase_matrix.json#/taxonomy",
                "assets/progress_update_corpus.json#/cases",
            ],
            "remediation_action_code": "taxonomy_alignment:sync_taxonomy",
            "remediation_summary": "Align phrase matrix taxonomy with corpus case taxonomy.",
        },
    }
    gate_failure_ref_roots = {
        "route_model": {
            "schema_version",
            "role_aliases",
            "role_labels",
            "evidence_sources",
            "evidence_source_metadata",
            "skills",
            "project_playbooks",
            "role_seeds",
        },
        "progress_signal_health": {
            "schema_version",
            "behind_markers",
            "cuda_markers",
            "chinese_negation_prefixes",
            "marker_groups",
            "false_positive_suffix_patterns",
            "english_negation_prefix_pattern",
            "chinese_negation_prefix_pattern",
        },
        "progress_phrase_matrix_health": {
            "schema_version",
            "templates",
            "taxonomy",
            "coverage_targets",
            "cases",
        },
        "progress_update_corpus_health": {
            "schema_version",
            "cases",
        },
    }

    def validation_error_json_pointer(error: str, allowed_roots: set[str]) -> str | None:
        prefix = error.split(" ", 1)[0]
        if not re.fullmatch(
            r"[A-Za-z_][A-Za-z0-9_]*(?:\[[0-9]+\])?(?:\.[A-Za-z_][A-Za-z0-9_]*(?:\[[0-9]+\])?)*",
            prefix,
        ):
            return None
        pointer_parts: list[str] = []
        for segment in prefix.split("."):
            match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)(?:\[([0-9]+)\])?", segment)
            if not match:
                return None
            key, index = match.groups()
            if not pointer_parts and key not in allowed_roots:
                return None
            pointer_parts.append(key)
            if index is not None:
                pointer_parts.append(index)
            if key == "cases" and index is not None:
                return "/" + "/".join(pointer_parts)
        return "/" + "/".join(pointer_parts)

    def health_gate_affected_refs(component_name: str, component_errors: list[str]) -> list[str]:
        metadata = gate_failure_metadata[component_name]
        asset_path = metadata.get("affected_ref_asset")
        allowed_roots = gate_failure_ref_roots.get(component_name, set())
        refs: list[str] = []
        if isinstance(asset_path, str) and allowed_roots:
            for error in component_errors:
                pointer = validation_error_json_pointer(error, allowed_roots)
                if pointer is not None:
                    refs.append(f"{asset_path}#{pointer}")
        if not refs:
            refs = list(metadata["affected_refs"])
        deduped_refs: list[str] = []
        for ref in refs:
            if ref not in deduped_refs:
                deduped_refs.append(ref)
        return deduped_refs

    def health_gate_affected_case_names(
        component_name: str, affected_refs: list[str], health: dict[str, Any] | None
    ) -> list[str]:
        metadata = gate_failure_metadata[component_name]
        asset_path = metadata.get("affected_ref_asset")
        case_rows = health.get("case_rows", []) if isinstance(health, dict) else []
        if not isinstance(asset_path, str) or not isinstance(case_rows, list):
            return []
        ref_prefix = f"{asset_path}#/cases/"
        case_names: list[str] = []
        for ref in affected_refs:
            if not ref.startswith(ref_prefix):
                continue
            suffix = ref[len(ref_prefix) :]
            if not re.fullmatch(r"[0-9]+", suffix):
                continue
            index = int(suffix)
            if index >= len(case_rows) or not isinstance(case_rows[index], dict):
                continue
            name = str(case_rows[index].get("name", "")).strip()
            if name and name not in case_names:
                case_names.append(name)
        return case_names

    def health_gate_remediation_actions(component_name: str, affected_refs: list[str]) -> list[dict[str, str]]:
        metadata = gate_failure_metadata[component_name]
        action_code = str(metadata["remediation_action_code"])
        summary = str(metadata["remediation_summary"])
        return [
            {
                "action_code": action_code,
                "target_ref": ref,
                "summary": summary,
            }
            for ref in affected_refs
        ]

    def health_gate_failure_row(
        component_name: str, component_errors: list[str], health: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        metadata = gate_failure_metadata[component_name]
        affected_refs = health_gate_affected_refs(component_name, component_errors)
        return {
            "component": component_name,
            "validation_status": "fail",
            "severity": metadata["severity"],
            "owner_hint": metadata["owner_hint"],
            "affected_paths": metadata["affected_paths"],
            "affected_refs": affected_refs,
            "affected_case_names": health_gate_affected_case_names(component_name, affected_refs, health),
            "remediation_actions": health_gate_remediation_actions(component_name, affected_refs),
            "error_count": len(component_errors),
            "errors": component_errors,
        }

    health_gate_failures: list[dict[str, Any]] = []
    if errors:
        health_gate_failures.append(health_gate_failure_row("route_model", errors))
    for component_name, health in component_health:
        if health.get("validation_status") == "pass":
            continue
        component_errors = health.get("validation_errors", [])
        if not isinstance(component_errors, list):
            component_errors = []
        error_count = len(component_errors)
        aggregate_errors.append(f"{component_name} validation failed with {error_count} error(s)")
        health_gate_failures.append(
            health_gate_failure_row(component_name, [str(error) for error in component_errors], health)
        )

    return {
        "model_health_schema_version": 1,
        "validation_status": "pass" if not aggregate_errors else "fail",
        "validation_errors": aggregate_errors,
        "health_gate_failures": health_gate_failures,
        "counts": {
            "roles": len(role_labels),
            "skills": len(skills),
            "evidence_sources": len(model["evidence_sources"]),
            "evidence_metadata_records": len(evidence_metadata),
            "role_aliases": len(model["role_aliases"]),
        },
        "stage_counts": {stage: stage_counts.get(stage, 0) for stage in ("screening", "interview", "project", "application", "defer")},
        "evidence_source_type_counts": {source_type: source_type_counts[source_type] for source_type in sorted(source_type_counts)},
        "role_seed_coverage": role_seed_coverage,
        "deferred_skills": deferred_skills,
        "progress_signal_health": progress_signal_health,
        "progress_phrase_matrix_health": progress_phrase_matrix_health,
        "progress_update_corpus_health": progress_update_corpus_health,
        "progress_taxonomy_alignment_health": progress_taxonomy_alignment_health,
    }


def route_model_health_report(
    model: dict[str, Any],
    progress_signal_model: dict[str, Any] = _PROGRESS_SIGNAL_MODEL,
    progress_phrase_matrix: dict[str, Any] | None = None,
    progress_update_corpus: dict[str, Any] | None = None,
) -> str:
    payload = route_model_health_payload(model, progress_signal_model, progress_phrase_matrix, progress_update_corpus)
    lines = [
        "# SkillGap Navigator Route Model Health",
        "",
        "## Summary",
        f"- Validation status: {payload['validation_status']}.",
        f"- Roles: {payload['counts']['roles']}.",
        f"- Skills: {payload['counts']['skills']}.",
        f"- Evidence sources: {payload['counts']['evidence_sources']}.",
        f"- Evidence metadata records: {payload['counts']['evidence_metadata_records']}.",
        f"- Role aliases: {payload['counts']['role_aliases']}.",
        f"- Health gate failures: {len(payload['health_gate_failures'])}.",
    ]
    if payload["validation_errors"]:
        lines.append("- Validation errors:")
        for error in payload["validation_errors"]:
            lines.append(f"  - {error}")

    lines.extend(["", "## Stage Coverage", table_row(["Stage", "Skills"]), table_row(["---", "---:"])])
    for stage in ("screening", "interview", "project", "application", "defer"):
        lines.append(table_row([stage, payload["stage_counts"].get(stage, 0)]))

    lines.extend(["", "## Evidence Source Types", table_row(["Source type", "Count"]), table_row(["---", "---:"])])
    for source_type, count in payload["evidence_source_type_counts"].items():
        lines.append(table_row([source_type, count]))

    lines.extend(
        [
            "",
            "## Role Seed Coverage",
            table_row(["Role", "Seeds", "Stages", "Evidence refs", "Screening", "Proof", "Application"]),
            table_row(["---", "---:", "---", "---:", "---", "---", "---"]),
        ]
    )
    for row in payload["role_seed_coverage"]:
        lines.append(
            table_row(
                [
                    row["role"],
                    row["seed_count"],
                    ", ".join(row["stages"]),
                    row["evidence_ref_count"],
                    "yes" if row["has_screening"] else "no",
                    "yes" if row["has_proof"] else "no",
                    "yes" if row["has_application"] else "no",
                ]
            )
        )

    lines.extend(["", "## Deferred Skills"])
    if not payload["deferred_skills"]:
        lines.append("- No defer-stage skills.")
    else:
        for skill in payload["deferred_skills"]:
            lines.append(
                f"- {skill['skill']}: impact={skill['impact']}, max_role_relevance={skill['max_role_relevance']:.1f}, refs={', '.join(skill['evidence_refs'])}"
            )

    progress_signal_health = payload["progress_signal_health"]
    marker_language_counts = ", ".join(
        f"{language}={count}" for language, count in progress_signal_health["marker_language_counts"].items()
    )
    marker_intent_counts = ", ".join(
        f"{intent}={count}" for intent, count in progress_signal_health["marker_intent_counts"].items()
    )
    lines.extend(
        [
            "",
            "## Progress Signal Model",
            f"- Validation status: {progress_signal_health['validation_status']}.",
            f"- Schema version: {progress_signal_health['schema_version']}.",
            f"- Behind markers: {progress_signal_health['behind_marker_count']}.",
            f"- CUDA/GPU markers: {progress_signal_health['cuda_marker_count']}.",
            f"- Chinese negation prefixes: {progress_signal_health['chinese_negation_prefix_count']}.",
            f"- Marker groups: {progress_signal_health['marker_group_count']}.",
            f"- Marker examples: {progress_signal_health['marker_example_count']}.",
            f"- False-positive markers: {progress_signal_health['false_positive_marker_count']}.",
            f"- False-positive suffix patterns: {progress_signal_health['false_positive_pattern_count']}.",
            f"- Marker languages: {marker_language_counts}.",
            f"- Marker intents: {marker_intent_counts}.",
            f"- Marker risks: {progress_signal_health['marker_risk_count']}.",
            f"- Marker overlaps: {progress_signal_health['marker_overlap_count']}.",
            f"- Distribution warnings: {progress_signal_health['distribution_warning_count']}.",
            f"- English negation pattern: {'yes' if progress_signal_health['has_english_negation_pattern'] else 'no'}.",
            f"- Chinese negation pattern: {'yes' if progress_signal_health['has_chinese_negation_pattern'] else 'no'}.",
        ]
    )
    for row in progress_signal_health["false_positive_filters"]:
        lines.append(f"  - false-positive:{row['marker']} ({row['pattern_count']}): {', '.join(row['patterns'])}")
    for row in progress_signal_health["marker_risks"]:
        lines.append(f"  - {row['field']}:{row['marker']} [{', '.join(row['risk_codes'])}]")
    for row in progress_signal_health["marker_overlaps"]:
        lines.append(
            f"  - overlap:{row['negation_prefix']}+{row['negated_marker']} -> {row['overlap_field']}:{row['overlap_marker']} at {row['overlap_start']} [{row['risk_code']}]"
        )
    for row in progress_signal_health["distribution_warnings"]:
        lines.append(
            f"  - {row['dimension']}:{row['value']} share={row['share']:.3f}, threshold={row['threshold']:.2f} [{row['warning_code']}]"
        )
    if progress_signal_health["validation_errors"]:
        lines.append("- Validation errors:")
        for error in progress_signal_health["validation_errors"]:
            lines.append(f"  - {error}")

    phrase_matrix_health = payload["progress_phrase_matrix_health"]
    phrase_language_counts = ", ".join(
        f"{language}={count}" for language, count in phrase_matrix_health["language_counts"].items()
    )
    phrase_signal_family_counts = ", ".join(
        f"{signal_family}={count}"
        for signal_family, count in phrase_matrix_health["signal_family_counts"].items()
    )
    lines.extend(
        [
            "",
            "## Progress Phrase Matrix",
            f"- Validation status: {phrase_matrix_health['validation_status']}.",
            f"- Schema version: {phrase_matrix_health['schema_version']}.",
            f"- Matrix cases: {phrase_matrix_health['case_count']}.",
            f"- Matrix phrases: {phrase_matrix_health['phrase_count']}.",
            f"- Rendered phrases: {phrase_matrix_health['rendered_phrase_count']}.",
            f"- Taxonomy languages: {', '.join(phrase_matrix_health['taxonomy_languages'])}.",
            f"- Taxonomy signal families: {', '.join(phrase_matrix_health['taxonomy_signal_families'])}.",
            f"- Languages: {phrase_language_counts}.",
            f"- Signal families: {phrase_signal_family_counts}.",
            f"- Coverage targets: {phrase_matrix_health['coverage_target_count']}.",
            f"- Coverage gaps: {phrase_matrix_health['coverage_gap_count']}.",
            f"- Distribution warnings: {phrase_matrix_health['distribution_warning_count']}.",
            f"- Rendered signal mismatches: {phrase_matrix_health['rendered_signal_mismatch_count']}.",
        ]
    )
    for row in phrase_matrix_health["coverage_gaps"]:
        lines.append(
            f"  - {row['dimension']}:{row['value']} count={row['count']}, minimum={row['minimum']}, missing={row['missing_count']} [{row['target_code']}]"
        )
    for row in phrase_matrix_health["distribution_warnings"]:
        lines.append(
            f"  - {row['dimension']}:{row['value']} share={row['share']:.3f}, threshold={row['threshold']:.2f} [{row['warning_code']}]"
        )
    for row in phrase_matrix_health["case_rows"]:
        labels = []
        if row["behind"]:
            labels.append("behind")
        if row["cuda_detour"]:
            labels.append("cuda_detour")
        if not labels:
            labels.append("clean")
        lines.append(
            f"  - {row['name']}: {', '.join(labels)}; language={row['language']}; family={row['signal_family']}; phrases={row['phrase_count']}"
        )
    for row in phrase_matrix_health["rendered_signal_mismatches"]:
        lines.append(f"  - mismatch:{row['case']} phrase={row['phrase']} [{row['reason']}]")
    if phrase_matrix_health["validation_errors"]:
        lines.append("- Phrase matrix validation errors:")
        for error in phrase_matrix_health["validation_errors"]:
            lines.append(f"  - {error}")

    corpus_health = payload["progress_update_corpus_health"]
    warning_code_counts = ", ".join(
        f"{code}={count}" for code, count in corpus_health["warning_code_counts"].items()
    )
    corpus_language_counts = ", ".join(
        f"{language}={count}" for language, count in corpus_health["language_counts"].items()
    )
    corpus_case_type_counts = ", ".join(
        f"{case_type}={count}" for case_type, count in corpus_health["case_type_counts"].items()
    )
    corpus_signal_family_counts = ", ".join(
        f"{signal_family}={count}" for signal_family, count in corpus_health["signal_family_counts"].items()
    )
    lines.extend(
        [
            "",
            "## Progress Update Corpus",
            f"- Validation status: {corpus_health['validation_status']}.",
            f"- Schema version: {corpus_health['schema_version']}.",
            f"- Corpus cases: {corpus_health['case_count']}.",
            f"- Behind cases: {corpus_health['behind_case_count']}.",
            f"- CUDA/GPU detour cases: {corpus_health['cuda_detour_case_count']}.",
            f"- Clean cases: {corpus_health['clean_case_count']}.",
            f"- Warning codes: {warning_code_counts}.",
            f"- Languages: {corpus_language_counts}.",
            f"- Case types: {corpus_case_type_counts}.",
            f"- Signal families: {corpus_signal_family_counts}.",
            f"- Distribution warnings: {corpus_health['distribution_warning_count']}.",
        ]
    )
    for row in corpus_health["distribution_warnings"]:
        lines.append(
            f"  - {row['dimension']}:{row['value']} share={row['share']:.3f}, threshold={row['threshold']:.2f} [{row['warning_code']}]"
        )
    for row in corpus_health["case_rows"]:
        labels = []
        if row["behind"]:
            labels.append("behind")
        if row["cuda_detour"]:
            labels.append("cuda_detour")
        if not labels:
            labels.append("clean")
        lines.append(
            f"  - {row['name']}: {', '.join(labels)}; language={row['language']}; type={row['case_type']}; family={row['signal_family']}; len={row['text_length']}; warnings={', '.join(row['expected_warning_codes']) or 'none'}"
        )
    if corpus_health["validation_errors"]:
        lines.append("- Corpus validation errors:")
        for error in corpus_health["validation_errors"]:
            lines.append(f"  - {error}")

    taxonomy_alignment_health = payload["progress_taxonomy_alignment_health"]
    lines.extend(
        [
            "",
            "## Progress Taxonomy Alignment",
            f"- Validation status: {taxonomy_alignment_health['validation_status']}.",
            f"- Alignment gaps: {taxonomy_alignment_health['alignment_gap_count']}.",
            f"- Phrase languages: {', '.join(taxonomy_alignment_health['phrase_languages']) or 'none'}.",
            f"- Corpus languages: {', '.join(taxonomy_alignment_health['corpus_languages']) or 'none'}.",
            f"- Missing corpus languages: {', '.join(taxonomy_alignment_health['missing_corpus_languages']) or 'none'}.",
            f"- Extra corpus languages: {', '.join(taxonomy_alignment_health['extra_corpus_languages']) or 'none'}.",
            f"- Phrase signal families: {', '.join(taxonomy_alignment_health['phrase_signal_families']) or 'none'}.",
            f"- Corpus signal families: {', '.join(taxonomy_alignment_health['corpus_signal_families']) or 'none'}.",
            f"- Missing corpus signal families: {', '.join(taxonomy_alignment_health['missing_corpus_signal_families']) or 'none'}.",
            f"- Extra corpus signal families: {', '.join(taxonomy_alignment_health['extra_corpus_signal_families']) or 'none'}.",
        ]
    )
    if taxonomy_alignment_health["validation_errors"]:
        lines.append("- Taxonomy alignment validation errors:")
        for error in taxonomy_alignment_health["validation_errors"]:
            lines.append(f"  - {error}")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Path to a JSON profile file.")
    parser.add_argument("--format", choices=("json", "markdown", "audit", "audit-json", "model-audit", "model-audit-json"), default="json")
    parser.add_argument("--language", choices=("en", "zh"), default="en", help="Language for Markdown route output.")
    parser.add_argument("--audit-style", choices=("full", "compact"), default="full", help="Audit output style when --format audit or audit-json is used.")
    parser.add_argument("--validate-only", action="store_true", help="Validate profile input and exit before route generation.")
    args = parser.parse_args()

    if args.format == "model-audit":
        print(route_model_health_report(_ROUTE_MODEL))
        return 0
    if args.format == "model-audit-json":
        print(json.dumps(route_model_health_payload(_ROUTE_MODEL), indent=2, ensure_ascii=False))
        return 0
    if not args.input:
        parser.error("--input is required unless --format model-audit or model-audit-json is used.")

    profile = json.loads(Path(args.input).read_text(encoding="utf-8-sig"))
    if args.validate_only:
        validation = validate_profile(profile)
        print(json.dumps(validation, indent=2, ensure_ascii=False))
        return 0 if validation["valid"] else 2
    result = analyze(profile)
    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.format == "audit-json":
        payload = compact_audit_payload(profile, result) if args.audit_style == "compact" else audit_payload(profile, result)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    elif args.format == "markdown":
        print(markdown_report(profile, result, args.language))
    elif args.audit_style == "compact":
        print(compact_audit_report(profile, result))
    else:
        print(audit_report(profile, result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

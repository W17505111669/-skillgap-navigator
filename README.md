# SkillGap Navigator

SkillGap Navigator is a Codex Skill for students who need the highest-ROI path from their current state to a target internship or entry-level job.

It is not a generic study planner. It answers:

> What should I learn first for maximum career return?

## Differentiation

Before implementation, a public scan found a similar community skill:

- SkillsMP lists `career-plan`, which focuses on career position analysis, skill gaps, and learning/job-search roadmaps.
- The official `openai/skills` repository did not show a career-route skill in the checked terms.

SkillGap Navigator differs by acting as a route optimizer:

- It ranks skills by hiring impact per estimated hour.
- It explicitly marks low-ROI skills as "do not learn now."
- It generates the minimum offer path instead of a full ideal roadmap.
- It dynamically reroutes when the student falls behind.
- It predicts regret points such as delaying Git, Linux, resume proof, English speaking, or applications.
- It ships a deterministic CLI baseline that generates the full nine-section report.
- It reports input confidence, route capacity, stage coverage, and timeline mismatch.

Sources:

- https://skillsmp.com/skills/zws33-career-bot-claude-skills-career-plan-skill-md
- https://github.com/zws33/career-bot/tree/main/.claude/skills/career-plan
- https://github.com/openai/skills

## Repository Structure

```text
skillgap-navigator/
  SKILL.md
  README.md
  README.zh-CN.md
  CHANGELOG.md
  agents/
    openai.yaml
  assets/
    audit_schema.json
    compact_audit_schema.json
    intake_template.json
    markdown_zh_CN.json
    model_health_schema.json
    output_template.md
    output_template.zh-CN.md
    profile_schema.json
    progress_phrase_matrix.json
    progress_phrase_matrix_schema.json
    progress_signal_model.json
    progress_signal_model_schema.json
    progress_update_corpus.json
    progress_update_corpus_schema.json
    progress_update_template.json
    route_model.json
    route_model_schema.json
    validation_schema.json
  examples/
    ai-pm-student.json
    backend-ai-student.json
    chinese-reroute-student.json
    weak-ai-student.json
    weak-ai-student-output.md
    fall-behind-update.json
  references/
    input_contract.md
    market_scan.md
    output_rubric.md
    project_playbooks.md
    route_mechanics.md
    role_signals.md
    roi_model.md
    validation_codes.md
  scripts/
    score_route.py
  tests/
    snapshots/
      ai-pm-student-compact-audit-json-lines.txt
      ai-pm-student-critical-lines.txt
      backend-ai-student-compact-audit-json-lines.txt
      backend-ai-student-critical-lines.txt
      chinese-reroute-compact-audit-json-lines.txt
      chinese-reroute-critical-lines.txt
      fall-behind-compact-audit-json-lines.txt
      fall-behind-critical-lines.txt
      weak-ai-student-compact-audit-json-lines.txt
      weak-ai-student-critical-lines.txt
    test_compact_audit_json_snapshot.py
    test_markdown_snapshot.py
    test_repository_contract.py
    test_score_route.py
```

## Inputs

The skill accepts structured student context:

- university
- major
- year
- GPA level
- target role
- target company level
- current skills
- current projects
- weak areas
- weekly study time
- timeline
- resume status
- coding level
- math level
- English level

See `assets/intake_template.json`.

`weekly_study_time` may be a number or text such as `10 hours/week`; invalid values default to 8 hours and lower route confidence. JSON inputs with UTF-8 BOM are supported.

`timeline` may be English or Chinese duration text such as `8 weeks`, `2 months`, `14天`, `三周`, `两个月`, `1年`, or `尽快`. Days round up to whole weeks, months count as 4 weeks, years count as 52 weeks, and urgent-short wording maps to 4 weeks.

`current_skills`, `current_projects`, and `weak_areas` may be arrays or delimited text. The scorer splits commas, semicolons, newlines, Chinese comma/semicolon punctuation, and enumeration commas, then evaluates unfinished project markers per item instead of globally.

`target_role` accepts canonical English labels and common English/Chinese aliases such as `AI产品经理`, `大模型算法实习生`, `大模型后端工程师`, and `机器学习工程师`.
When aliases overlap, the scorer prefers the longest matching alias before falling back to generic AI Engineer.

Machine-readable schema: `assets/profile_schema.json`.

The role aliases, skill matrix, evidence sources, evidence source metadata, role seeds, and project playbooks used by the deterministic scorer live in `assets/route_model.json`. Its machine-readable contract lives in `assets/route_model_schema.json`. Edit both contract and tests intentionally when adding a role, changing skill weights, or changing route-model shape. Skill `impact` and role relevance weights use a 0-5 scale; runtime validation and schema tests reject out-of-range values. Runtime validation also rejects suspicious weight patterns such as non-defer skills with no strong role fit, high-relevance defer skills, project/interview skills whose role relevance is implausibly flat, and role seeds that are weakly relevant, deferred, duplicated, tagged as fake productivity, missing screening/application/proof coverage, or missing evidence diversity.

Progress-update signal markers, negation patterns, and false-positive suffix filters live in `assets/progress_signal_model.json`. Its machine-readable contract lives in `assets/progress_signal_model_schema.json`. Edit both intentionally when changing route-correction signal detection. Marker groups in the asset classify markers by language and intent, and each group must include an example that contains one of its markers. Loader validation rejects group drift from the runtime marker arrays, example drift from grouped markers, unknown false-positive marker keys, and invalid false-positive regex. Tests execute group examples, short phrase taxonomy, phrase rows, and coverage targets from `assets/progress_phrase_matrix.json`, and long-form cases from `assets/progress_update_corpus.json` against `progress_update_signals()`; the phrase matrix and corpus are guarded by their schema files. The corpus includes English and Chinese rows for `negated_clean` statuses, marker-before-negation clean cases, idiomatic/boundary false positives, true delays, CUDA/GPU detours, and mixed reroute signals. English progress markers use alphanumeric boundary matching to avoid substring false positives such as `late` inside `latest`, and data-backed suffix filters ignore idioms such as `no time was wasted`, `behind the scenes`, and marker-before-negation phrases such as `GPU was not studied`, `显卡也没看`, or `CUDA 也没有用`. `model-audit-json` reports marker risks, Chinese negation-prefix marker overlaps, false-positive filter counts and pattern details, phrase-matrix taxonomy, phrase-vs-corpus taxonomy alignment, phrase-matrix runtime mismatch counts, phrase-matrix coverage gaps, phrase-matrix language/signal-family distribution warnings, corpus taxonomy distributions, and corpus distribution warnings; these are review warnings, not load failures.

JSON output includes top-level `evidence_sources`, `evidence_source_metadata`, and per-skill `evidence_refs` for route-model audit/debug workflows. Markdown output stays focused on the user-facing route.

## Core Modules

1. Skill Gap Scanner
2. ROI Learning Prioritizer
3. Minimum Offer Path
4. Dynamic Route Correction
5. Regret Prevention
6. Input Contract and Route Confidence
7. Capacity-Aware Weekly Planning

## Run the Deterministic Baseline

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format markdown
```

Generate the Chinese Markdown version:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format markdown --language zh
```

Route correction example:

```bash
python scripts/score_route.py --input assets/progress_update_template.json --format markdown
```

`progress_update` may use English or Chinese status text. Signals such as falling behind, unfinished work, blocked/stuck progress, delays, not enough time, or CUDA/GPU detours trigger route correction and low-ROI pruning.

Validate a profile without generating a route:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --validate-only
```

Validation output includes `progress_update_signals.present`, `progress_update_signals.behind`, and `progress_update_signals.cuda_detour`, plus warnings when rerouting is likely.
Validation output uses `validation_schema_version: 2` and includes stable `error_codes` and `warning_codes` alongside human-readable `errors` and `warnings`.
Validation JSON schema: `assets/validation_schema.json`.
Validation code reference: `references/validation_codes.md`.

Generate an audit report that explains route evidence and P1/P4 decisions:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format audit
```

For narrow terminals, use the compact audit style:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format audit --audit-style compact
```

For integrations, generate structured audit data:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json
```

For smaller integration summaries, combine structured audit output with compact style:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json --audit-style compact
```

Audit JSON schema: `assets/audit_schema.json`. Version 2 constrains the audit schema version, top-level payload shape, evidence source metadata, priority/stage/ROI-label enums, and allowed `stage_counts` keys.

Compact audit JSON schema: `assets/compact_audit_schema.json`. Version 1 omits evidence rationales and metadata while preserving role, route summary, minimum path, top P1 checks, defer checks, correction hints, and warning counts.

For maintainers, audit the route model without a student profile:

```bash
python scripts/score_route.py --format model-audit
python scripts/score_route.py --format model-audit-json
```

These report aggregate model-health validation status, stage coverage, evidence source types, role seed coverage, deferred skills, progress-signal model health, progress-update corpus health, and phrase-vs-corpus taxonomy alignment. The top-level model-health status fails when any sub-health gate fails. `model-audit-json` also includes `health_gate_failures`, a machine-readable list of failing gate components with severity, owner hints, affected asset paths, JSON-pointer-style affected refs, affected case names, remediation actions, error counts, and detailed errors. Case-index validation errors such as `cases[0]` produce case-level refs like `assets/progress_update_corpus.json#/cases/0` and `affected_case_names` entries when the referenced row has a stable name. Each remediation action includes an `action_code`, `target_ref`, and short `summary` so tooling can route the next repair step without parsing prose. Use `model-audit` for Markdown review and `model-audit-json` for tooling.

Model health JSON schema: `assets/model_health_schema.json`.

## Run Tests

```bash
python -m unittest discover -s tests
```

## Installation

Install or copy the `skillgap-navigator` folder into a Codex skills directory such as:

```text
~/.codex/skills/skillgap-navigator
```

Then invoke it with prompts such as:

- `Use $skillgap-navigator. I want an AI internship and only have 2 months.`
- `Use $skillgap-navigator. My resume is weak. What should I learn first?`
- `Use $skillgap-navigator. I fell behind. Re-plan my path.`

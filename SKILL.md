---
name: skillgap-navigator
description: Career SkillGap Navigator for students targeting AI, CS, data, backend AI, ML, LLM, data science, or AI product internships/jobs. Use when a user asks what to learn first, wants an AI internship, has a weak resume, few projects, average GPA, limited time, needs interview readiness, asks for the highest-ROI learning order, or says they only have 2 months. Produces a minimum offer path, not a generic study plan, by scanning gaps, ranking skills by hiring impact per hour, warning against low-ROI work, and dynamically rerouting when the user falls behind.
---

# SkillGap Navigator

## Overview

Act like Google Maps for career growth: identify the shortest realistic route from the student's current state to interview-ready for a target internship/job. Optimize for "what should be learned first for maximum hiring return," not for completeness or a generic 3-month roadmap.

This skill is especially for students with weak resumes, few projects, average GPA, little internship experience, and limited weekly study time.

Respond in the user's language unless they request another language.

## Intake

Accept structured input with these fields when available:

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

If the target role or timeline is missing, ask one concise clarifying question. Otherwise proceed and state assumptions. If inputs are messy prose, normalize them into the intake schema before analysis. Target roles may use English or Chinese aliases; normalize them through the route model before scoring. Timeline text may use English or Chinese day/week/month/year durations or urgent-short timeline wording. List fields may arrive as arrays or comma/semicolon/newline/Chinese-delimited text; normalize them before judging finished versus unfinished proof.

## Workflow

1. Read `references/role_signals.md` when the target role or company level needs role-specific calibration.
2. Read `references/roi_model.md` when you need scoring thresholds, fake productivity warnings, or route correction rules.
3. Read `references/input_contract.md` when user input is messy, incomplete, or resume-like.
4. Read `references/route_mechanics.md` when the output needs capacity, stage, route confidence, or replanning logic.
5. Read `references/project_playbooks.md` when project suggestions or resume bullets are needed.
6. Read `references/output_rubric.md` before finalizing a high-stakes route or when the output risks becoming generic.
7. Read `references/validation_codes.md` when an integration needs stable validation code handling.
8. Optionally validate structured input before route generation:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --validate-only
```

Validation output includes `progress_update_signals` so callers can see whether a profile is valid but should be routed through live correction.
Validation output uses `validation_schema_version: 2` and includes stable `error_codes` and `warning_codes` for integrations; keep human-readable `errors` and `warnings` for user-facing explanations.

9. When enough structured input is available, run `scripts/score_route.py` to generate a deterministic baseline:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format markdown
```

Use `--language zh` with Markdown output when the user requests a deterministic Chinese report:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format markdown --language zh
```

10. When you need to audit evidence sources, P1 choices, or P4 deferrals, run:

```bash
python scripts/score_route.py --input examples/weak-ai-student.json --format audit
```

Use `--audit-style compact` when terminal width makes the full audit table hard to read.
Use `--format audit-json` when an integration needs structured audit data instead of Markdown.
Use `--format audit-json --audit-style compact` when an integration needs a smaller structured summary.
Use `--format model-audit` or `--format model-audit-json` without `--input` when maintaining `assets/route_model.json`, `assets/progress_signal_model.json`, `assets/progress_phrase_matrix.json`, or `assets/progress_update_corpus.json`; review marker examples, false-positive filter details, marker-risk warnings, Chinese negation-prefix marker overlaps, phrase-matrix taxonomy, phrase-matrix runtime mismatches, phrase-matrix coverage targets/gaps, phrase-matrix distribution warnings, and corpus language/case-type/signal-family distribution before adding short, overlapping, English/Chinese marker-before-negation, or lopsided progress markers. Marker group examples, phrase matrix taxonomy, phrase matrix rows, phrase matrix coverage targets, and corpus rows are executable signal fixtures.

11. Improve the baseline with user-specific judgment, job descriptions, resume content, and local context. Keep the ranking logic visible.
12. Output the required sections in the exact order below.

## Core Modules

### 1. Skill Gap Scanner

Compare current level against target role requirements and produce:

- Critical missing skills: must-have filters for screening or interview survival.
- High ROI skills: best hiring impact per learning hour.
- Low ROI skills: valid skills that should not be learned now.
- Fake productivity warnings: learning that feels serious but does not move the user toward offers.

Prefer concrete tradeoffs:

Bad: "Learn CUDA first."

Good: "CUDA has low internship-filter ROI for this profile. Do PyTorch, HuggingFace, Git/Linux, and one RAG project first."

### 2. ROI Learning Prioritizer

Rank each skill by expected hiring impact divided by estimated effort:

`ROI = hiring impact * role relevance * student multiplier / sqrt(estimated hours)`

Use P1 to P4:

- P1: start this week, directly affects resume screen or interview readiness.
- P2: start after P1 or weave into the project.
- P3: useful only after the minimum path is moving.
- P4: defer; too slow, too advanced, or not screening-relevant now.

Always explain why each P1/P4 ranking was chosen.

### 3. Minimum Offer Path

Generate the shortest realistic path to interview-ready, not mastery. Every step must have visible proof: repo, resume bullet, demo, metric, mock interview result, application batch, or English practice artifact.

### 4. Dynamic Route Correction

If the user is behind schedule, cut lower-ROI or long-horizon work first. Do not simply compress all tasks. State what to skip, what to keep, and why.

Example: replace "learn CUDA" with "ship LoRA fine-tuning or RAG evaluation project" when the target is near-term LLM internship screening.

When a `progress_update` exists, treat it as a live rerouting event. English or Chinese signals for falling behind, blocked progress, delays, unfinished work, or CUDA/GPU detours should trigger pruning instead of a normal plan.

### 5. Regret Prevention

Predict what the user will regret delaying. Focus on foundation that blocks applications: Git, Linux/CLI, Python, DS&A basics, project evidence, resume clarity, English communication, and application volume.

## Output Contract

Use Markdown with these sections:

1. Current Diagnosis
2. Skill Gap Radar
3. High ROI Learning Sequence
4. Minimum Internship Path
5. Weekly Plan
6. Avoid These Time Wasters
7. Resume Project Suggestions
8. Risk Warnings
9. Weekly Adjustment Strategy

Keep every section actionable. Use tables for the radar and ROI sequence. Avoid unrealistic plans; cap work to the user's weekly study time and timeline. If the timeline is very short, prioritize resume proof, one project, interview drills, and applications.

For each weekly plan item, include a deliverable that can be inspected. If no inspectable deliverable exists, the plan is too vague.

## Guardrails

- Do not output a random course list.
- Do not recommend advanced theory before the user has screening proof.
- Do not suggest 8-hour daily plans unless the user already has that availability.
- Do not confuse "important in the field" with "highest ROI now."
- Do not optimize for perfection. Optimize for the next interview loop.
- Do include "do not learn now" guidance, because route pruning is part of the product.
- Do make tradeoffs explicit: what to learn, what to skip, what proof to produce, and what deadline to use.
- Do not recommend more than one major project unless the timeline and weekly hours support it.
- Do not let "read papers," "take course," or "learn theory" be the main deliverable; convert them into project, interview, or resume proof.
- Do not hide uncertainty. If a target company level implies harder interviews, state the risk and adjust.

## Bundled Resources

- `scripts/score_route.py`: deterministic ROI baseline and route correction helper.
- `references/input_contract.md`: schema, normalization rules, and confidence labels.
- `references/route_mechanics.md`: stage model, capacity rules, and replanning loop.
- `references/role_signals.md`: target-role signal map for AI/CS/data students.
- `references/roi_model.md`: scoring model, thresholds, and warning rules.
- `references/project_playbooks.md`: role-specific project patterns, resume bullets, and proof standards.
- `references/output_rubric.md`: final quality checklist to prevent generic planner behavior.
- `references/market_scan.md`: originality scan and differentiation notes.
- `references/validation_codes.md`: stable code reference for `--validate-only` integration handling.
- `assets/audit_schema.json`: machine-readable schema for structured audit output, including evidence metadata, priority/stage/ROI-label enums, and allowed stage-count keys.
- `assets/compact_audit_schema.json`: machine-readable schema for compact structured audit output.
- `assets/intake_template.json`: reusable structured intake template.
- `assets/model_health_schema.json`: machine-readable schema for `model-audit-json` output.
- `assets/markdown_zh_CN.json`: Chinese Markdown labels, skill translations, and localized fixed report text for `--language zh`.
- `assets/profile_schema.json`: machine-readable profile schema for integrations.
- `assets/progress_phrase_matrix.json`: short progress-signal taxonomy, phrase matrix rows, and coverage targets for clean, behind, CUDA-detour, and mixed signal combinations.
- `assets/progress_phrase_matrix_schema.json`: machine-readable progress phrase matrix contract.
- `assets/progress_signal_model.json`: progress-update markers, language/intent marker groups with examples, negation patterns, and false-positive suffix filters loaded by the deterministic scorer.
- `assets/progress_signal_model_schema.json`: machine-readable progress-signal model contract.
- `assets/progress_update_corpus.json`: long-form progress-update regression corpus with language, case-type, and signal-family taxonomy for mixed negation, false-positive, true-positive, and CUDA-detour cases.
- `assets/progress_update_corpus_schema.json`: machine-readable progress-update corpus contract.
- `assets/progress_update_template.json`: structured route-correction input.
- `assets/route_model.json`: role aliases, skill weights, evidence sources with metadata, role seeds, and project playbooks loaded by the deterministic scorer.
- `assets/route_model_schema.json`: machine-readable route-model contract for integrations and regression tests.
- `assets/validation_schema.json`: machine-readable schema for `--validate-only` output, including stable validation code fields.
- `assets/output_template.md`: output skeleton.
- `assets/output_template.zh-CN.md`: Chinese output skeleton.
- `examples/`: sample inputs and outputs for weak-resume student scenarios.

# Input Contract

Use this reference when a student gives messy prose, partial context, or a resume-like summary.

For machine-readable integrations, use `assets/profile_schema.json` as the profile shape reference, `scripts/score_route.py --validate-only` as the executable validator, and `assets/validation_schema.json` as the validation-output contract.

Validation output uses `validation_schema_version: 2`. Consume `error_codes` and `warning_codes` for stable automation decisions, and reserve human-readable `errors` and `warnings` for display text.

## Required Fields

- `target_role`
- `weekly_study_time`
- `timeline`
- `resume_status`
- `coding_level`

If one of these is missing, ask one concise question only when it changes the route materially. Otherwise proceed with a named assumption.

## Recommended Fields

- `university`
- `major`
- `year`
- `gpa_level`
- `target_company_level`
- `current_skills`
- `current_projects`
- `weak_areas`
- `math_level`
- `english_level`

These improve calibration but should not block output.

## Normalization Rules

- Convert paragraphs into the schema before analysis.
- Treat unfinished projects as weak proof, not completed proof.
- Treat average GPA as neutral unless the target company level makes GPA screening important.
- Treat weak resume plus no project as a screening emergency.
- Treat short timelines as a reason to cut scope, not to overload the schedule.
- Accept `weekly_study_time` as a number or natural-language text such as `10 hours/week` or `5-8 hours`.
- Accept `timeline` as English or Chinese duration text. Supported examples include `8 weeks`, `2 months`, `14天`, `三周`, `两个月`, `1年`, and `尽快`.
- Accept `current_skills`, `current_projects`, and `weak_areas` as arrays or delimited text. Split commas, semicolons, newlines, Chinese commas (`，`), Chinese semicolons (`；`), and enumeration commas (`、`).
- Treat unfinished project markers as applying to that specific project item only. A completed `FastAPI` project should still count even if another delimited item says `未完成 RAG project`.
- Accept `progress_update` in English or Chinese. Falling-behind, unfinished, blocked/stuck, delayed, not-enough-time, CUDA, GPU, and `显卡` detour signals should trigger route correction.
- Do not trigger route correction for explicitly negated progress signals such as `not behind`, `not stuck`, `did not use CUDA`, `no GPU detour`, or equivalent Chinese negation.
- Treat non-positive or non-parseable weekly study time as invalid; default to 8 hours only with an explicit assumption.
- Accept JSON files with UTF-8 BOM because Windows-created files may include one.
- In `--validate-only` output, inspect `progress_update_signals` before deciding whether to run a normal route or live route correction.
- In `--validate-only` output, prefer `warning_codes` such as `progress_update:route_correction` and `progress_update:cuda_detour` over matching warning text.

## Confidence Labels

- High: required fields are present and at least half the recommended fields are present.
- Medium: required fields are present but context is thin.
- Low: one or more required fields are missing and assumptions materially affect the route.
- Low: one or more required fields are invalid, such as unparseable weekly study time.

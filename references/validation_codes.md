# Validation Codes

Use this reference when an integration consumes `scripts/score_route.py --validate-only`.

Validation payloads use `validation_schema_version: 2`. Treat `error_codes` and `warning_codes` as the stable automation interface. Treat `errors` and `warnings` as display text that may change for clarity or localization.

## Error Codes

| Code shape | Source field | Meaning | Recommended action |
| --- | --- | --- | --- |
| `missing_required:<field>` | `input_contract.missing_required` | A required profile field is absent or blank. | Ask for the missing field when it changes the route materially; otherwise proceed only with a named assumption. |
| `invalid_field:<field>` | `input_contract.invalid_fields` | A provided value could not be parsed safely. | Ask for a corrected value or use the scorer's conservative fallback with an explicit assumption. |

Current required-field examples:

- `missing_required:target_role`
- `missing_required:weekly_study_time`
- `missing_required:timeline`
- `missing_required:resume_status`
- `missing_required:coding_level`

Current invalid-field example:

- `invalid_field:weekly_study_time`

## Warning Codes

| Code shape | Source field | Meaning | Recommended action |
| --- | --- | --- | --- |
| `missing_recommended:<field>` | `input_contract.missing_recommended` | Optional calibration context is absent. | Continue if the route is still clear; ask for the field only when it materially changes ranking. |
| `profile_flag:<flag>` | `profile_flags` | The profile has a known route risk. | Surface the risk in diagnosis and adjust plan priority. |
| `progress_update:<signal>` | `progress_update_signals` | A progress update changed routing conditions. | Run or present route correction instead of a normal static plan. |

Current recommended-field examples:

- `missing_recommended:university`
- `missing_recommended:major`
- `missing_recommended:year`
- `missing_recommended:gpa_level`
- `missing_recommended:target_company_level`
- `missing_recommended:current_skills`
- `missing_recommended:current_projects`
- `missing_recommended:weak_areas`
- `missing_recommended:math_level`
- `missing_recommended:english_level`

Current profile-flag codes:

- `profile_flag:no_project_proof`
- `profile_flag:resume_screening_risk`
- `profile_flag:coding_foundation_risk`
- `profile_flag:communication_risk`
- `profile_flag:short_timeline`
- `profile_flag:low_weekly_capacity`

Current progress-update codes:

- `progress_update:route_correction`
- `progress_update:cuda_detour`

## Compatibility Rules

- Do not parse English warning or error sentences in automation.
- Do not assume array order beyond displaying related messages together.
- Treat unknown future code prefixes as non-fatal warnings unless the validation schema version changes incompatibly.
- When adding a new validation code, update `assets/validation_schema.json`, this reference, and repository contract tests in the same change.

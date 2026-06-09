# Changelog

## 2026-06-09 Autonomous Engineering Pass 92

### What was wrong

- The skill instructed agents to respond in the user's language, but the deterministic Markdown CLI only rendered the report in English.
- Chinese users could provide Chinese role aliases, timelines, and progress updates, but the final deterministic route still used English section headings, table headers, fixed guidance, skill descriptions, and project suggestions.
- There was no Chinese README, Chinese output skeleton, or regression test ensuring the localized Markdown path stayed available.

### Why it mattered

- The deterministic CLI is the reusable baseline for the skill; if it is English-only, the skill cannot reliably deliver a complete Chinese version.
- Chinese output needs to preserve stable machine-readable JSON keys while localizing the human-facing route report.
- Localized output should be tested directly so future route or template changes do not silently regress to English headings.

### What changed

- Added `--language zh` for `--format markdown`.
- Added `assets/markdown_zh_CN.json` with Chinese report labels, table headers, priority/stage/ROI labels, skill names, skill explanations, project suggestions, warnings, and weekly adjustment text.
- Added `assets/output_template.zh-CN.md` as the Chinese report skeleton.
- Added `README.zh-CN.md` with Chinese usage, scope, output sections, and verification commands.
- Updated `SKILL.md` and `README.md` to document:
  - `python scripts/score_route.py --input examples/weak-ai-student.json --format markdown --language zh`
- Kept `scripts/score_route.py` ASCII-only by storing Chinese strings in JSON resources instead of Python literals.
- Added `test_markdown_output_can_render_chinese_version`.
- Added repository contract coverage for `assets/markdown_zh_CN.json`, `assets/output_template.zh-CN.md`, and `README.zh-CN.md`.

### Expected impact

- Users can now generate deterministic Chinese Markdown reports directly from the CLI.
- Existing English output remains the default and existing Markdown snapshot behavior is unchanged.
- The Chinese report localizes section headings, table headers, route diagnosis, skill names, skill descriptions, proof items, warnings, project suggestions, risk reminders, and weekly adjustment strategy.
- JSON schemas, action codes, evidence refs, and integration fields remain stable English machine keys.

### Risks

- The Chinese Markdown mode currently covers route Markdown only; audit Markdown and model-audit Markdown remain English.
- Skill names and fixed advice are localized through a JSON resource, so new skills must be added to `assets/markdown_zh_CN.json` to avoid fallback English text.
- Some technical nouns intentionally remain bilingual or English, such as README, commit, API, embedding, RAG, and ROI.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --input examples\weak-ai-student.json --format markdown --language zh`: rendered `# SkillGap Navigator 中文路线`, `## 1. 当前诊断`, and `## 9. 每周调整策略`.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 67 score-route tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 40 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 113 full tests passed.
- `python -B -m json.tool`: parsed all 21 JSON files under `assets/` and `examples/`.
- `python -B -m json.tool assets\markdown_zh_CN.json`: Chinese locale JSON parsed successfully.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 12 commands, including English Markdown, Chinese Markdown, Chinese reroute Markdown, audit, audit-json, compact audit, validate-only, backend audit-json, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Audit Markdown, compact audit Markdown, and model-audit Markdown do not yet have Chinese rendering modes.
- The Chinese locale must be kept in sync when route-model skills, playbooks, or fixed report fields change.
- The project does not yet include a stored Chinese example output snapshot file; the CLI generates Chinese output on demand and tests key anchors.

### Next priorities

- Add Chinese audit Markdown if the user wants maintainers to review evidence tables in Chinese.
- Add a stored Chinese example output snapshot if stable localized examples become part of the release artifact.
- Add repository checks that every route-model skill has a Chinese locale entry.

## 2026-06-09 Autonomous Engineering Pass 91

### What was wrong

- Pass 90 proved `affected_refs` resolve to real asset locations, but gate failures still only described where a problem lives.
- Tooling still had to infer the next repair action from component names, owner hints, and affected refs.
- The model-health schema did not provide a machine-readable action code for CI routing or repair automation.

### Why it mattered

- Location without an action is only half of a repair contract.
- Stable `action_code` values let downstream automation route failures without parsing prose or duplicating component-to-repair mappings.
- Pairing each action with the exact `target_ref` keeps repair instructions aligned with the already validated affected-ref surface.

### What changed

- Added required `remediation_actions` to every `health_gate_failures` row.
- Added one remediation action per affected ref with:
  - `action_code`
  - `target_ref`
  - `summary`
- Added action codes:
  - `route_model:fix_contract`
  - `progress_signal_model:fix_contract`
  - `progress_phrase_matrix:fix_contract`
  - `progress_update_corpus:fix_contract`
  - `taxonomy_alignment:sync_taxonomy`
- Extended `assets/model_health_schema.json` with `health_gate_remediation_action` and action-code enums.
- Updated score-route tests to assert exact remediation actions for route-model, progress-signal, corpus case-level, and taxonomy-alignment failures.
- Updated repository contract tests to ensure each remediation action target matches its failure's `affected_refs`.
- Updated README to document remediation actions in `model-audit-json`.

### Expected impact

- Synthetic corpus contract drift now reports a repairable row with `action_code="progress_update_corpus:fix_contract"` and `target_ref="assets/progress_update_corpus.json#/cases/0"`.
- Taxonomy drift now produces two remediation action targets, one for phrase taxonomy and one for corpus cases.
- Clean model-audit output remains unchanged at the top level: `validation_status=pass` and `health_gate_failures=[]`.
- Runtime route scoring behavior is unchanged; this pass only changes model-health failure metadata.

### Risks

- `remediation_actions` is now required by `assets/model_health_schema.json`; downstream schema consumers must accept the new field.
- Action summaries are intentionally short and generic; they do not yet include command-level repair instructions.
- Action codes cover current gate components only; future components must add enum entries and tests.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 66 score-route tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 39 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 111 full tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Synthetic corpus gate probe returned `remediation_actions=[{"action_code":"progress_update_corpus:fix_contract","target_ref":"assets/progress_update_corpus.json#/cases/0","summary":"Fix corpus cases, expected signals, or warning codes."}]`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Remediation actions identify repair category and target, but do not yet include command-level or patch-level instructions.
- Taxonomy-alignment drift still reports collection-level targets rather than specific case attribution.
- Action summaries are not localized.

### Next priorities

- Add optional `remediation_steps` or `suggested_checks` when a gate can provide deterministic next commands.
- Explore specific case attribution for taxonomy-alignment drift without creating misleading false precision.
- Add action-code documentation to a compact reference if the action list grows beyond the current schema enum.

## 2026-06-09 Autonomous Engineering Pass 90

### What was wrong

- Pass 89 added stable `affected_case_names`, but the repository still only checked `affected_refs` with schema regexes.
- A ref could have the right shape while pointing to a missing key, missing collection, or out-of-range case index.
- There was no regression test proving that generated gate-failure refs resolve against the actual assets shipped with the skill.

### Why it mattered

- Dead JSON-pointer refs would make CI output look actionable while sending repair automation to an invalid location.
- Shape-only validation is too weak for a model-health field whose main purpose is targeted repair.
- Synthetic gate failures should cover the same ref forms downstream tools will consume: root refs, top-level fields, collections, indexed cases, and taxonomy refs.

### What changed

- Added `REF_ASSETS` mapping in `tests/test_repository_contract.py` for model-health affected-ref assets.
- Added a local JSON Pointer resolver that checks object keys, list indexes, root pointers, and escaped pointer segments.
- Added `test_model_health_gate_failure_affected_refs_resolve_to_assets`.
- The new test builds synthetic failures for:
  - route-model root ref: `assets/route_model.json#/`
  - progress-signal field ref: `assets/progress_signal_model.json#/schema_version`
  - phrase-matrix collection ref: `assets/progress_phrase_matrix.json#/cases`
  - progress-corpus indexed case ref: `assets/progress_update_corpus.json#/cases/0`
  - taxonomy-alignment refs: `assets/progress_phrase_matrix.json#/taxonomy` and `assets/progress_update_corpus.json#/cases`
- Adjusted the phrase-matrix mismatch fixture from a duplicate phrase to `I am behind schedule` so the test covers the intended runtime-mismatch default ref instead of a duplicate-case validation error.

### Expected impact

- Future changes that emit well-shaped but non-resolving affected refs will fail repository contract tests.
- The model-health repair surface now has coverage for pointer existence, not only pointer shape.
- Runtime scoring behavior is unchanged; this pass only strengthens tests.
- Full test count increased from `110` to `111`.

### Risks

- The pointer-existence test uses synthetic in-memory failures, so it proves generated ref locations exist in current assets but not that every possible future validation error prefix is semantically ideal.
- The JSON Pointer resolver is intentionally test-local; runtime consumers still need their own resolver if they want to dereference refs.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- Initial targeted run caught an invalid fixture assumption: `I fell behind` was already present in the phrase matrix and produced `assets/progress_phrase_matrix.json#/cases/2` via duplicate validation instead of the intended default `#/cases` ref.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 39 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 66 score-route tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 111 full tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Gate failures still do not include machine-readable remediation actions.
- The pointer-existence test validates representative generated refs, not every theoretical validation error text the parser could see.
- Taxonomy-alignment drift still reports collection-level refs rather than specific case attribution.

### Next priorities

- Add remediation-action rows to gate failures so CI can suggest concrete repair steps.
- Expand affected-ref generation tests if new validation error prefixes are added.
- Explore specific case attribution for taxonomy-alignment drift without creating misleading false precision.

## 2026-06-09 Autonomous Engineering Pass 89

### What was wrong

- Pass 88 added case-level `affected_refs`, but the failure payload still only exposed numeric case indexes.
- Numeric indexes are enough for direct lookup, but they are fragile when fixtures are reordered or when a human reviews CI output.
- The model-health schema did not give consumers a stable case-name field to pair with indexed refs.

### Why it mattered

- Repair automation can open `assets/progress_update_corpus.json#/cases/0`, but a stable case name lets it verify that the intended row is still being repaired.
- CI summaries become easier to read because reviewers can see the case identity without opening the JSON fixture first.
- Adding case names to the same gate-failure row keeps the repair context local and avoids extra asset scans by downstream consumers.

### What changed

- Added `affected_case_names` to every `health_gate_failures` row.
- Derived case names from `case_rows[index].name` whenever an affected ref points at `#/cases/{index}`.
- Kept non-case failures explicit with `affected_case_names=[]`.
- Extended `assets/model_health_schema.json` so `affected_case_names` is required and constrained to non-empty strings when present.
- Updated score-route tests to assert empty case-name arrays for route-model, progress-signal, and taxonomy failures, plus the stable corpus case name for a synthetic case-level failure.
- Updated repository contract tests and README documentation for the new field.

### Expected impact

- Synthetic corpus contract drift now reports both `affected_refs=["assets/progress_update_corpus.json#/cases/0"]` and `affected_case_names=["idioms_then_unfinished_and_time_pressure"]`.
- Clean model-audit output remains unchanged at the top level: `validation_status=pass` and `health_gate_failures=[]`.
- Downstream tooling can cross-check case indexes against stable fixture names before applying repairs.
- Runtime route scoring behavior is unchanged; the change only affects model-health failure metadata.

### Risks

- `affected_case_names` depends on `case_rows` preserving the same order as the source `cases` array.
- Case names are still advisory metadata; the canonical machine target remains the affected ref.
- Taxonomy-alignment failures still do not expose specific case names because they currently report collection-level cross-asset drift.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 66 score-route tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 110 full tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Synthetic corpus gate probe returned `affected_case_names=["idioms_then_unfinished_and_time_pressure"]`, `affected_refs=["assets/progress_update_corpus.json#/cases/0"]`, `error_count=2`, and top-level `validation_status=fail`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- The affected-ref schema still validates pointer shape but not pointer existence in the current asset.
- Case-name metadata is only emitted for exact indexed case refs, not collection-level taxonomy drift.
- Model health still does not emit machine-readable remediation actions for each failure.

### Next priorities

- Add pointer-existence validation for current affected refs in repository contract tests.
- Add remediation-action rows to gate failures so CI can suggest the next repair command or asset edit.
- Explore specific case attribution for taxonomy-alignment drift without creating misleading false precision.

## 2026-06-09 Autonomous Engineering Pass 88

### What was wrong

- Pass 87 added JSON-pointer-style `affected_refs`, but repeated-array failures still pointed at coarse collections.
- Repair automation could see that `assets/progress_update_corpus.json#/cases` was involved, but not which corpus case needed inspection.
- The first Pass 88 implementation overcorrected by emitting both case-level and field-level refs for the same corpus error, which made a single case failure look like two independent repair targets.

### Why it mattered

- Case-level refs are precise enough for a repair loop to open the right fixture row without creating noisy field-level duplicates.
- Repeated corpus and phrase-matrix assets will keep growing; collection-level refs become less useful as case count increases.
- Stable ref granularity makes CI summaries, issue filing, and automated repair prompts easier to deduplicate.

### What changed

- Added validation-error parsing for gate failures that converts paths such as `schema_version` and `cases[0].signal_family` into JSON-pointer-style `affected_refs`.
- Collapsed `cases[index]` errors to case-level refs such as `assets/progress_update_corpus.json#/cases/0` instead of emitting both `#/cases/0` and `#/cases/0/signal_family`.
- Expanded `assets/model_health_schema.json` from a fixed affected-ref enum to a constrained pattern that accepts root, field, taxonomy, and indexed case refs.
- Added `test_model_health_gate_failures_include_case_level_refs` to lock the corpus case-index behavior.
- Updated repository contract coverage for the affected-ref pattern, including root refs, top-level fields, taxonomy arrays, and indexed cases.
- Updated README guidance so model-health consumers know that `cases[0]` validation errors produce `assets/progress_update_corpus.json#/cases/0`.

### Expected impact

- Synthetic corpus contract drift now reports a single repair target: `assets/progress_update_corpus.json#/cases/0`.
- Progress-signal schema failures now point to exact top-level fields such as `assets/progress_signal_model.json#/schema_version`.
- Current clean assets still report `validation_status=pass` and `health_gate_failures=[]`.
- Runtime route scoring behavior is unchanged; the change only affects model-health failure metadata.
- Test count increased from `109` to `110` with one additional regression test for case-level affected refs.

### Risks

- The parser intentionally normalizes `cases[index].field` to `cases/index`; consumers that want field-level refs will need a separate detail surface later.
- Error-to-ref mapping still depends on validation error text prefixes staying structured.
- Taxonomy-alignment failures still use component defaults because they compare two assets rather than one parsed validation path.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- Initial targeted run exposed the over-specific duplicate refs: `affected_refs` contained both `assets/progress_update_corpus.json#/cases/0` and `assets/progress_update_corpus.json#/cases/0/signal_family`.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 66 score-route tests passed after the normalization fix.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 110 full tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Synthetic corpus gate probe returned `affected_refs=["assets/progress_update_corpus.json#/cases/0"]`, `affected_paths=["assets/progress_update_corpus.json"]`, `error_count=2`, `severity=high`, and `owner_hint=progress_update_corpus`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Case-level refs do not include stable case names, only numeric indexes.
- The affected-ref schema validates pointer shape but does not verify that a pointer exists in the current asset.
- Model health still does not emit machine-readable remediation actions for each failure.

### Next priorities

- Add optional case-name metadata to gate failures so index-based refs can be cross-checked after fixture reordering.
- Add pointer-existence validation for current affected refs in repository contract tests.
- Continue tightening model-health output toward directly actionable remediation rows.

## 2026-06-09 Autonomous Engineering Pass 87

### What was wrong

- Pass 86 added `affected_paths`, but gate failures still only pointed to whole assets.
- Automation could open the right file, but not the relevant object, taxonomy block, or case collection.
- The model-health schema did not constrain JSON-pointer-style affected references.

### Why it mattered

- File-level repair hints are useful but still too broad for larger assets.
- JSON-pointer-style refs make CI summaries and repair prompts more precise without requiring each consumer to infer likely locations.
- Taxonomy alignment failures need to point at both the phrase-matrix taxonomy and corpus cases.

### What changed

- Added `affected_refs` to every `health_gate_failures` row.
- Added JSON-pointer-style refs:
  - `assets/route_model.json#/`
  - `assets/progress_signal_model.json#/`
  - `assets/progress_phrase_matrix.json#/cases`
  - `assets/progress_phrase_matrix.json#/taxonomy`
  - `assets/progress_update_corpus.json#/cases`
- Extended `assets/model_health_schema.json` so `affected_refs` is required, non-empty, and enum-constrained.
- Updated score-route tests to assert affected refs for route-model, progress-signal, and taxonomy-alignment failures.
- Updated repository contract tests to guard the affected-ref schema enum.
- Updated README to document JSON-pointer-style affected refs in model-health gate failures.

### Expected impact

- `health_gate_failures` now gives automation component, severity, owner hint, affected paths, affected refs, error count, and detailed errors in one row.
- Current clean assets still report `health_gate_failures=[]` and `validation_status=pass`.
- Synthetic progress-signal failure probe returns `affected_refs=["assets/progress_signal_model.json#/"]`.
- Runtime route scoring behavior is unchanged.
- Test count remains `109`, with stronger assertions on the same gate-failure paths.

### Risks

- `affected_refs` is now required by the model-health schema; downstream schema consumers must accept the new field.
- Refs are still coarse for repeated arrays: phrase and corpus failures point at the collection, not a specific case index.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 65 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 109 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: top-level `validation_status=pass`, `health_gate_failures=0`, schema version `1`.
- Synthetic progress-signal gate probe returned `affected_refs=["assets/progress_signal_model.json#/"]`, `affected_paths=["assets/progress_signal_model.json"]`, `severity=critical`, and `owner_hint=progress_signal_model`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- `affected_refs` does not yet identify exact repeated-array indexes or case names.
- Severity still has only two levels and no numeric priority.
- Model health still does not measure semantic quality or real-world frequency of corpus examples.

### Next priorities

- Consider deriving exact case-level affected refs when validation errors include case indexes.
- Add coverage-ratio checks if phrase/corpus taxonomy grows beyond the current language and signal-family set.
- Keep release-gate and zip verification after every audit-surface change.

## 2026-06-09 Autonomous Engineering Pass 86

### What was wrong

- Pass 85 added severity and owner hints to `health_gate_failures`, but failure rows still did not identify the exact asset paths to inspect.
- Automation could route a failure to the right surface, but still had to maintain its own component-to-file mapping before opening a targeted issue or repair task.
- The model-health schema did not constrain affected asset paths for gate failures.

### Why it mattered

- Gate failures should be actionable without duplicating path mapping logic in every consumer.
- Exact affected paths make CI summaries, dashboards, and repair scripts more direct.
- Taxonomy alignment failures can involve more than one asset, so the failure row needs to support multiple affected paths.

### What changed

- Added `affected_paths` to every `health_gate_failures` row in `model-audit-json`.
- Mapped failure components to affected assets:
  - `route_model` -> `assets/route_model.json`
  - `progress_signal_health` -> `assets/progress_signal_model.json`
  - `progress_phrase_matrix_health` -> `assets/progress_phrase_matrix.json`
  - `progress_update_corpus_health` -> `assets/progress_update_corpus.json`
  - `progress_taxonomy_alignment_health` -> both phrase matrix and corpus assets.
- Extended `assets/model_health_schema.json` so `affected_paths` is required, non-empty, and enum-constrained.
- Updated score-route tests to assert affected paths for route-model, progress-signal, and taxonomy-alignment failures.
- Updated repository contract tests to guard the affected-path schema enum.
- Updated README to document affected asset paths in model-health gate failures.

### Expected impact

- `health_gate_failures` now gives automation component, severity, owner hint, affected paths, error count, and detailed errors in one row.
- Current clean assets still report `health_gate_failures=[]` and `validation_status=pass`.
- Synthetic progress-signal failure probe returns `affected_paths=["assets/progress_signal_model.json"]`.
- Runtime route scoring behavior is unchanged.
- Test count remains `109`, with stronger assertions on the same gate-failure paths.

### Risks

- `affected_paths` is now required by the model-health schema; downstream schema consumers must accept the new field.
- Paths are asset-level, not JSON-pointer-level; exact row or key targeting remains a future improvement.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 65 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 109 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: top-level `validation_status=pass`, `health_gate_failures=0`, schema version `1`.
- Synthetic progress-signal gate probe returned `affected_paths=["assets/progress_signal_model.json"]`, `severity=critical`, `owner_hint=progress_signal_model`, and `error_count=1`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- `affected_paths` points to whole assets, not exact JSON pointers or case names.
- Severity still has only two levels and no numeric priority.
- Model health still does not measure semantic quality or real-world frequency of corpus examples.

### Next priorities

- Consider adding `affected_refs` or JSON-pointer-style locations for gate failures that can identify exact rows.
- Add coverage-ratio checks if phrase/corpus taxonomy grows beyond the current language and signal-family set.
- Keep release-gate and zip verification after every audit-surface change.

## 2026-06-09 Autonomous Engineering Pass 85

### What was wrong

- Pass 84 added structured `health_gate_failures`, but each failure row still lacked stable severity and ownership metadata.
- Tooling could identify the failed component, but still needed hard-coded local rules to decide sorting or routing.
- The model-health schema did not constrain any severity or owner taxonomy for gate failures.

### Why it mattered

- CI, dashboards, and maintenance scripts should be able to prioritize and assign model-health failures without parsing component names.
- Route-model and progress-signal model failures are stronger release blockers than fixture distribution drift, so severity should be explicit.
- Owner hints make failures actionable without requiring each consumer to duplicate component-to-asset mapping logic.

### What changed

- Added `severity` and `owner_hint` fields to every `health_gate_failures` row.
- Added stable failure metadata in `route_model_health_payload()`:
  - `route_model` and `progress_signal_health` use `severity=critical`.
  - phrase matrix, corpus, and taxonomy alignment failures use `severity=high`.
  - owner hints map failures to `route_model`, `progress_signal_model`, `progress_phrase_matrix`, `progress_update_corpus`, or `taxonomy_alignment`.
- Extended `assets/model_health_schema.json` so `severity` and `owner_hint` are required and enum-constrained.
- Updated score-route tests to assert severity and owner hints for route-model, progress-signal, and taxonomy-alignment failures.
- Updated repository contract tests to guard the new schema fields and enums.
- Updated README to document severity and owner hints for tooling.

### Expected impact

- `model-audit-json.health_gate_failures` is now directly sortable and assignable by tooling.
- Current clean assets still report `health_gate_failures=[]` and `validation_status=pass`.
- Synthetic failure tests now prove that structured failures include component, severity, owner hint, count, and errors.
- Runtime route scoring behavior is unchanged.
- Test count remains `109`, with stronger assertions on the same gate-failure paths.

### Risks

- `health_gate_failures` consumers must accept the new required fields because the schema now requires them.
- Severity is coarse (`critical` or `high`) and may need expansion if more gate classes are added.
- Owner hints are routing hints, not a full ownership system.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 65 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 109 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: top-level `validation_status=pass`, `health_gate_failures=0`, schema version `1`.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit`: Markdown includes `Health gate failures: 0`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Severity has only two levels and no numeric priority.
- Owner hints identify the affected surface but do not point to exact files.
- Model health still does not measure semantic quality or real-world frequency of corpus examples.

### Next priorities

- Consider adding exact affected asset paths to gate failures if automation starts creating targeted tickets.
- Add coverage-ratio checks if phrase/corpus taxonomy grows beyond the current language and signal-family set.
- Keep release-gate and zip verification after every audit-surface change.

## 2026-06-09 Autonomous Engineering Pass 84

### What was wrong

- Pass 83 made the top-level model-health status aggregate all sub-health gates, but tooling still had to parse human-readable `validation_errors` strings to identify failing components.
- The only top-level machine-readable signal was pass/fail; component-level triage required inspecting every nested health object.
- Markdown review also did not show the count of aggregate gate failures in the summary.

### Why it mattered

- CI and maintenance tooling should be able to identify failing model-health gates without fragile string parsing.
- A structured failure list makes route-model, progress-signal, phrase-matrix, corpus, and taxonomy-alignment failures easier to route to the right maintainer.
- Exposing the failure count in Markdown makes manual review faster while preserving detailed sub-health sections.

### What changed

- Added top-level `health_gate_failures` to `model-audit-json`.
- Each failure row includes `component`, `validation_status`, `error_count`, and detailed `errors`.
- Added `route_model` failures to the structured gate list when route-model validation fails.
- Preserved existing top-level `validation_errors` summaries for backward compatibility.
- Added `Health gate failures: N` to Markdown `model-audit` summary.
- Extended `assets/model_health_schema.json` with a required `health_gate_failures` array and `health_gate_failure` definition.
- Added tests for clean empty gate failures, route-model failure rows, progress-signal failure rows, and taxonomy-alignment failure rows.
- Updated README to document `health_gate_failures` for tooling.

### Expected impact

- Current clean assets report `health_gate_failures=[]`, `validation_status=pass`, and `validation_errors=[]`.
- Synthetic route-model, progress-signal, and taxonomy-alignment failures now produce machine-readable component rows.
- Existing `validation_errors` consumers continue to receive summary strings.
- Runtime route scoring behavior is unchanged.
- Test count increased from `108` to `109`.

### Risks

- `health_gate_failures` is now required by the model-health schema; downstream schema consumers must accept the new top-level field.
- Detailed component failures are duplicated between `health_gate_failures[*].errors` and nested sub-health objects for convenience.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 65 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 109 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: top-level `validation_status=pass`, `validation_errors=0`, `health_gate_failures=0`.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit`: Markdown includes `Health gate failures: 0`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- `health_gate_failures` reports failing components but does not assign severity beyond fail/pass.
- Model health still does not measure semantic quality or real-world frequency of corpus examples.
- Project Guardian remains unavailable, so local verification relies on unittest, schema checks, smoke tests, and residual scans.

### Next priorities

- Consider adding severity or owner hints if gate failures grow beyond the current small component set.
- Add coverage-ratio checks if phrase/corpus taxonomy grows beyond the current languages and signal families.
- Keep release-gate and zip verification after every audit-surface change.

## 2026-06-09 Autonomous Engineering Pass 83

### What was wrong

- `model-audit-json` exposed detailed sub-health objects for progress signals, phrase matrix, corpus, and taxonomy alignment, but the top-level `validation_status` only reflected route-model validation.
- A sub-health failure could therefore leave the overall model-health payload showing `validation_status=pass`.
- This weakened automated gate semantics because consumers had to inspect every nested health object to know whether model health was actually clean.

### Why it mattered

- The top-level model-health status is the natural CI/tooling gate for maintainers.
- A misleading top-level pass could hide progress-signal schema errors, phrase runtime mismatches, corpus contract failures, or phrase-vs-corpus taxonomy drift.
- Pass 82 added alignment health; this pass makes that new gate participate in the overall status instead of remaining advisory only.

### What changed

- Changed `route_model_health_payload()` so the top-level status aggregates route-model validation plus all model-health subcomponents.
- Added component summary errors such as `progress_signal_health validation failed with 1 error(s)` to top-level `validation_errors` when any sub-health gate fails.
- Reused precomputed sub-health payloads in the returned JSON so each component is evaluated once per model-health run.
- Added tests proving an invalid progress-signal model fails the top-level status.
- Added tests proving taxonomy alignment drift fails the top-level status even when the corpus health itself remains valid.
- Updated README to state that top-level model health fails when any sub-health gate fails.

### Expected impact

- `model-audit-json.validation_status` now behaves as a true aggregate gate.
- Current clean assets still report `validation_status=pass` and `validation_errors=[]`.
- Synthetic sub-health failures now fail both the nested component and the top-level payload.
- Runtime route scoring behavior is unchanged.
- Test count increased from `106` to `108`.

### Risks

- Tooling that previously treated top-level status as route-model-only must now read it as aggregate model health, which is more conservative.
- Top-level `validation_errors` contains component summaries, while detailed error strings remain in each sub-health object.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 64 score-route tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 108 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: top-level `validation_status=pass`, `validation_errors=0`, sub-health statuses all `pass`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Aggregate errors are component summaries; detailed failure triage still requires reading the relevant sub-health object.
- Model health still does not measure semantic quality or real-world frequency of corpus examples.
- Project Guardian remains unavailable, so the local gate relies on unittest, schema checks, smoke tests, and residual scans.

### Next priorities

- Consider adding a structured `health_gate_failures` array if tooling needs machine-readable component summaries beyond top-level strings.
- Add coverage-ratio checks if phrase/corpus taxonomy grows beyond the current small set.
- Continue preserving full release-gate and zip verification after every audit-surface change.

## 2026-06-09 Autonomous Engineering Pass 82

### What was wrong

- Pass 81 exposed phrase-matrix taxonomy and corpus taxonomy distributions separately, but the model-health surface still did not explicitly compare them.
- A future corpus edit could drop a phrase-matrix language or signal family while both individual summaries still looked plausible to a reviewer.
- `assets/model_health_schema.json` did not reserve a contract for phrase-vs-corpus taxonomy alignment, so structured consumers had no stable field to watch.

### Why it mattered

- `assets/progress_phrase_matrix.json` now owns the canonical short-phrase taxonomy, while `assets/progress_update_corpus.json` is the long-form regression corpus that should cover the same languages and signal families.
- Reviewers need a single pass/fail surface for taxonomy drift instead of manually comparing two separate distributions.
- Drift in the corpus would weaken regression coverage for progress-update rerouting without changing runtime scoring code.

### What changed

- Added `progress_taxonomy_alignment_health_payload()` in `scripts/score_route.py`.
- Added `progress_taxonomy_alignment_health` to `model-audit-json`, including phrase/corpus language sets, phrase/corpus signal-family sets, missing corpus values, extra corpus values, validation errors, and `alignment_gap_count`.
- Added a Markdown `## Progress Taxonomy Alignment` section to `model-audit`.
- Extended `assets/model_health_schema.json` with a required `progress_taxonomy_alignment_health` definition.
- Added tests for normal aligned output, asset-derived count consistency, schema contract coverage, and synthetic corpus drift detection.
- Updated README to document phrase-vs-corpus taxonomy alignment in the model-audit surface.

### Expected impact

- `model-audit-json` now reports `progress_taxonomy_alignment_health.validation_status=pass` and `alignment_gap_count=0` for the current assets.
- Current aligned languages are `en,zh`; current aligned signal families are `behind,behind_and_cuda,clean,cuda_detour`.
- A synthetic drift case that removes `zh` and `behind_and_cuda` while adding `ja` and `sidequest` now produces `alignment_gap_count=4`.
- Runtime route scoring behavior is unchanged.
- Test count increased from `105` to `106`.

### Risks

- Alignment health checks only taxonomy coverage, not semantic quality or real-world frequency of examples.
- The phrase matrix remains the canonical taxonomy source; adding a new language or signal family still requires deliberate updates across assets, schema, and tests.
- Project Guardian is still unavailable in this environment.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 62 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 106 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: taxonomy alignment `validation_status=pass`, `alignment_gap_count=0`, phrase/corpus languages `en,zh`, phrase/corpus signal families `behind,behind_and_cuda,clean,cuda_detour`.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit`: Markdown includes `## Progress Taxonomy Alignment` and `Alignment gaps: 0`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Alignment health does not measure whether corpus rows are balanced enough within each signal family beyond the existing distribution warnings.
- Adding new taxonomy values still requires model-health schema coordination.
- Phrase quality and real-world frequency are still manually curated.

### Next priorities

- Add a corpus-vs-phrase coverage ratio if future taxonomy growth makes count-level balance more important.
- Keep adding progress-update rows from observed user language rather than invented edge cases.
- Preserve full release gate and zip verification after every model-health schema change.

## 2026-06-09 Autonomous Engineering Pass 81

### What was wrong

- Pass 80 moved phrase-matrix taxonomy into `assets/progress_phrase_matrix.json`, but `model-audit-json` only exposed phrase counts, coverage targets, and distribution data.
- Maintainers still had to open the phrase matrix asset to see the current supported language and signal-family taxonomy.
- `assets/model_health_schema.json` did not contract phrase-matrix taxonomy summary fields even though model-audit is the main maintenance surface.

### Why it mattered

- Taxonomy is now part of the phrase-matrix data model, so model health should surface it beside coverage and mismatch checks.
- A visible taxonomy summary makes review faster before adding rows, coverage targets, or warning thresholds.
- Structured consumers can now compare taxonomy, coverage targets, and rendered case rows from one `model-audit-json` payload.

### What changed

- Added ordered phrase-matrix taxonomy extraction in `scripts/score_route.py`.
- Added `taxonomy_language_count`, `taxonomy_languages`, `taxonomy_signal_family_count`, and `taxonomy_signal_families` to `progress_phrase_matrix_health`.
- Added taxonomy language and signal-family lines to Markdown `model-audit`.
- Extended `assets/model_health_schema.json` with required phrase-matrix taxonomy summary fields.
- Updated score-route tests to assert Markdown output and JSON health match `assets/progress_phrase_matrix.json`.
- Updated README to document that `model-audit-json` reports phrase-matrix taxonomy.

### Expected impact

- `model-audit-json` now exposes phrase-matrix taxonomy, coverage targets, coverage gaps, distribution warnings, and runtime mismatches in one place.
- Current taxonomy summary is `languages=en,zh` and `signal_families=behind,behind_and_cuda,clean,cuda_detour`.
- Runtime scoring behavior is unchanged.
- Test count remains `105`, with broader schema and output assertions.

### Risks

- Model-health schema still enumerates currently supported taxonomy values; adding new taxonomy still requires schema updates.
- The taxonomy summary is descriptive; it does not judge phrase quality.
- If future taxonomy order changes, Markdown snapshot expectations must change intentionally.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 61 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 105 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: phrase matrix `validation=pass`, taxonomy languages `en,zh`, taxonomy signal families `behind,behind_and_cuda,clean,cuda_detour`, coverage targets `6`, coverage gaps `0`.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit`: Markdown includes `Taxonomy languages: en, zh` and `Taxonomy signal families: behind, behind_and_cuda, clean, cuda_detour`.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Adding new taxonomy values still requires model-health schema coordination.
- Phrase quality and real-world frequency are not measured.
- Project Guardian is still unavailable in this environment.

### Next priorities

- Consider adding taxonomy drift checks between phrase matrix and long-form corpus if both taxonomies continue growing.
- Add new phrase rows only from observed user progress-update language.
- Keep full release gate and zip verification after every model-health schema change.

## 2026-06-09 Autonomous Engineering Pass 80

### What was wrong

- Phrase-matrix coverage targets had moved into `assets/progress_phrase_matrix.json`, but the supported language and signal-family taxonomy was still implicit in runtime validation code.
- Maintaining phrase rows, coverage targets, and valid taxonomy values still required checking multiple places.
- Runtime loader validation did not have an asset-owned taxonomy block to compare phrase cases and coverage targets against.

### Why it mattered

- The phrase matrix is the review surface for short progress-signal fixtures; its taxonomy should be visible beside the rows and coverage targets it governs.
- Asset-owned taxonomy makes future fixture reviews clearer while preserving strict schema and runtime validation.
- Loader-level taxonomy validation catches unsupported, duplicate, missing, or inconsistent taxonomy values before model-audit health output is trusted.

### What changed

- Added a required `taxonomy` block to `assets/progress_phrase_matrix.json` with supported languages `en`, `zh` and signal families `behind`, `behind_and_cuda`, `clean`, `cuda_detour`.
- Extended `assets/progress_phrase_matrix_schema.json` with `progress_phrase_taxonomy`.
- Added runtime helpers to read phrase-matrix taxonomy from the asset and validate taxonomy shape, missing required values, duplicates, and unsupported values.
- Updated phrase-matrix case and coverage-target validation to use asset taxonomy values instead of local hard-coded sets.
- Added repository contract coverage for required taxonomy schema fields and loader rejection of missing, duplicate, unsupported, and incomplete taxonomy values.
- Updated README and SKILL guidance to state that phrase-matrix taxonomy, rows, and coverage targets live together in the phrase matrix asset.

### Expected impact

- Phrase-matrix taxonomy is now auditable in the same JSON asset as phrase rows and coverage targets.
- Current phrase-matrix health remains clean: `validation=pass`, coverage targets `6`, coverage gaps `0`, distribution warnings `0`, rendered signal mismatches `0`.
- Runtime scoring behavior is unchanged.
- Test count remains `105`, with expanded assertions inside existing repository contract coverage.

### Risks

- Schema still enumerates the currently supported taxonomy values, so adding a new language or signal family remains a coordinated schema and asset change.
- Model-health output schema still has its own enum contract for rendered phrase rows.
- The taxonomy block documents supported values; it does not prove phrase naturalness or real-world frequency.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 105 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: phrase matrix `validation=pass`, coverage targets `6`, coverage gaps `0`, distribution warnings `0`, rendered signal mismatches `0`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Remaining weaknesses

- Adding a new phrase-matrix taxonomy value still requires schema and model-health schema coordination.
- Coverage targets still do not generate candidate phrase text.
- Project Guardian is still unavailable in this environment.

### Next priorities

- Consider adding an explicit model-audit taxonomy summary if phrase-matrix taxonomy grows beyond the current two languages and four signal families.
- Add real phrase rows only when observed user progress updates reveal a gap.
- Keep the full release gate and zip verification after every model-health or phrase-matrix contract change.

## 2026-06-09 Autonomous Engineering Pass 79

### What was wrong

- `progress_phrase_matrix_health` can emit `phrase_matrix_distribution:language_dominance` and `phrase_matrix_distribution:signal_family_dominance`.
- `assets/model_health_schema.json` reused the generic `progress_distribution_warning` definition, but its `warning_code` enum only included marker and corpus distribution codes.
- A real phrase-matrix distribution warning would make `model-audit-json` structurally disagree with its own schema even though runtime health generation was correct.

### Why it mattered

- Distribution warnings are intentionally non-failing review signals, but structured consumers still need schema-valid payloads when warnings appear.
- The current fixture has `0` phrase distribution warnings, so the missing enum values were invisible in normal model-audit schema checks.
- Schema contracts should cover latent warning states, not only today's clean fixture.

### What changed

- Added `phrase_matrix_distribution:language_dominance` and `phrase_matrix_distribution:signal_family_dominance` to `assets/model_health_schema.json`.
- Added repository contract assertions that the model-health schema includes phrase-matrix distribution warning codes.
- Verified the existing synthetic phrase-matrix dominance test still emits the expected warning codes.

### Expected impact

- Future `model-audit-json` payloads remain schema-compatible when phrase-matrix language or signal-family dominance warnings appear.
- Runtime scoring and current clean model-audit output are unchanged.
- Test count is unchanged, but model-health schema coverage now includes the latent phrase warning enum contract.

### Risks

- This pass fixes the schema enum contract only; it does not change phrase-matrix thresholds or coverage targets.
- The generic distribution-warning schema still relies on explicit warning-code enumeration, so new warning families require schema and test updates.
- The current production matrix still has no phrase distribution warning, so the schema path is covered by contract assertions and the existing synthetic warning unit test.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 61 score-route tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 105 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B -m json.tool assets\model_health_schema.json`: model health schema JSON parsed successfully.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: phrase matrix `validation=pass`, phrase distribution warnings `0`, coverage gaps `0`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Remaining weaknesses

- Supported phrase-matrix taxonomy values are still represented across asset, schema, and runtime validation.
- Adding a new warning-code family still requires explicit schema updates.
- Project Guardian is still unavailable in this environment.

### Next priorities

- Continue evaluating whether phrase-matrix supported taxonomy can be derived from asset metadata without weakening schema checks.
- Add schema-contract tests for future latent warning states when new warning codes are introduced.
- Keep the full release gate before refreshing the packaged zip.

## 2026-06-09 Autonomous Engineering Pass 78

### What was wrong

- Pass 77 introduced phrase-matrix coverage targets, but the target taxonomy and minimum phrase counts lived as Python constants.
- Maintaining coverage targets still required editing `scripts/score_route.py`, even though the phrase rows they govern live in `assets/progress_phrase_matrix.json`.
- Schema validation accepted the phrase matrix without any explicit coverage target block, so a future edit could separate fixture rows from their review targets.

### Why it mattered

- Coverage targets are data-model policy, not route-scoring logic.
- Keeping target policy next to the phrase matrix makes taxonomy updates easier to review and reduces accidental code churn.
- Loader-level validation catches missing, duplicate, or malformed coverage targets before model-audit health output is trusted.

### What changed

- Added `coverage_targets` to `assets/progress_phrase_matrix.json` with language targets `en` and `zh`, signal-family targets `behind`, `behind_and_cuda`, `clean`, and `cuda_detour`, each with `minimum_phrases=2`.
- Extended `assets/progress_phrase_matrix_schema.json` with required coverage-target definitions for languages and signal families.
- Removed hard-coded phrase coverage target constants from `scripts/score_route.py`.
- Added runtime validation for missing, duplicate, invalid, non-integer, and incomplete phrase coverage targets.
- Updated phrase-matrix health generation so `coverage_targets` and `coverage_gaps` are derived from the matrix asset.
- Added repository contract coverage proving schema and loader rejection for malformed coverage targets.
- Updated README and SKILL guidance to state that phrase rows and coverage targets are maintained in `assets/progress_phrase_matrix.json`.

### Expected impact

- Future phrase-matrix taxonomy changes can be reviewed in the JSON asset and schema instead of requiring a logic edit for target counts.
- Current phrase-matrix health remains clean: `validation=pass`, coverage targets `6`, coverage gaps `0`, distribution warnings `0`, rendered signal mismatches `0`.
- Repository contract tests increased from 37 to 38.
- Full test suite increased from 104 to 105 tests.

### Risks

- Supported languages and signal families are still enumerated in code and schema, so adding a new taxonomy value remains a coordinated change.
- Coverage targets remain minimum-count checks; they do not verify phrase naturalness or real-world frequency.
- The phrase matrix is still manually curated.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 61 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 38 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 105 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: phrase matrix `validation=pass`, coverage targets `6`, coverage gaps `0`, distribution warnings `0`, rendered signal mismatches `0`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Remaining weaknesses

- Coverage target values are data-owned, but supported taxonomy values still require code/schema updates.
- Coverage targets do not generate candidate phrase text.
- Project Guardian is still unavailable in this environment.

### Next priorities

- Consider deriving supported phrase-matrix taxonomy from schema or asset metadata if more dimensions are added.
- Add new phrase rows only when observed user progress-update language exposes a gap.
- Keep full verification, CLI smoke, residual scan, Project Guardian attempt, and zip refresh in the release gate.

## 2026-06-09 Autonomous Engineering Pass 77

### What was wrong

- Pass 76 added phrase-matrix distribution warnings, but maintainers still had no explicit target for minimum language and signal-family coverage.
- A lopsided matrix could warn about dominance, yet a missing language or missing `behind_and_cuda` phrase family was not called out as a concrete coverage gap.
- README and SKILL guidance told maintainers to review runtime mismatches and distribution warnings, but not coverage targets.

### Why it mattered

- Distribution warnings answer "is one bucket too dominant"; coverage targets answer "which required bucket is missing or underfilled".
- Phrase-matrix rows are manually curated, so model-audit should make missing fixture dimensions visible before a marker or false-positive filter change ships.
- Clear coverage targets reduce the chance that future progress-signal work only adds examples for the easiest language or signal family.

### What changed

- Added phrase-matrix coverage target constants for required languages `en` and `zh`, required signal families `behind`, `behind_and_cuda`, `clean`, and `cuda_detour`, and a minimum of `2` phrases per target bucket.
- Added `progress_phrase_matrix_coverage_target_rows()` to compute target rows with `count`, `minimum`, `missing_count`, `status`, and `target_code`.
- Added `coverage_target_count`, `coverage_gap_count`, `coverage_targets`, and `coverage_gaps` to `progress_phrase_matrix_health`.
- Added `Coverage targets` and `Coverage gaps` lines to Markdown `model-audit`.
- Extended `assets/model_health_schema.json` with a strict `progress_phrase_coverage_target` definition and required phrase-matrix coverage fields.
- Added tests proving the current matrix has no coverage gaps and a synthetic English-only matrix reports missing `zh` and missing `behind_and_cuda`.
- Updated README and SKILL maintenance guidance to include phrase-matrix coverage gaps.

### Expected impact

- `model-audit-json` now reports whether the short phrase matrix meets explicit minimum coverage targets before maintainers inspect distribution percentages.
- Current phrase-matrix health reports `6` coverage targets, `0` coverage gaps, `0` distribution warnings, and `0` rendered signal mismatches.
- Score-route tests increased from 60 to 61.
- Full test suite increased from 103 to 104 tests.

### Risks

- Coverage minimums are intentionally small and heuristic; they enforce fixture presence, not exhaustive linguistic coverage.
- Coverage gaps are non-failing health warnings, so maintainers must still treat them as review blockers when changing progress-signal behavior.
- Future languages or signal families require updating both target constants and schema/test expectations.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 61 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 37 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 104 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `scripts/score_route.py` remains ASCII-only.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: phrase matrix coverage targets `6`, coverage gaps `0`, distribution warnings `0`, rendered signal mismatches `0`.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit`: Markdown includes `Coverage targets: 6` and `Coverage gaps: 0`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Remaining weaknesses

- Coverage targets do not say which exact phrase text to add; they only identify the missing dimension and minimum count.
- The phrase matrix is still manually curated.
- Coverage target constants are in Python rather than a separate asset, so schema/test updates are required when the taxonomy changes.

### Next priorities

- Consider moving phrase-matrix coverage targets into a small JSON asset if the taxonomy grows.
- Add targeted phrase suggestions only when real user progress-update wording reveals recurring gaps.
- Continue using full tests, schema checks, CLI smoke, skill validation, residual scans, ASCII checks, and zip refresh as the release gate.

## 2026-06-09 Autonomous Engineering Pass 76

### What was wrong

- Pass 75 surfaced phrase-matrix mismatch health in `model-audit-json`, but it still did not warn when matrix coverage became dominated by one language or one signal family.
- The short phrase matrix could grow lopsided while still reporting `validation_status=pass`.
- A verification rerun with `PYTHONIOENCODING=utf-8` exposed that score-route subprocess tests decoded child output through the Windows locale, producing `UnicodeDecodeError` in 5 model-audit tests on mixed Chinese/English output.

### Why it mattered

- Distribution skew is a maintenance risk for progress-signal fixtures because one overrepresented language or signal family can hide regression gaps.
- `model-audit-json` is the project's main structured health surface, so it should expose both runtime mismatches and coverage-shape warnings.
- Encoding-sensitive tests are brittle in CI and local Windows shells; they can fail or pass based on environment variables rather than project behavior.

### What changed

- Added phrase-matrix distribution warning thresholds for language dominance and signal-family dominance in `scripts/score_route.py`.
- Added `progress_phrase_matrix_distribution_warning_rows()` and surfaced `distribution_warning_count` plus `distribution_warnings` in phrase-matrix health payloads.
- Added phrase-matrix distribution warnings to Markdown `model-audit` output.
- Extended `assets/model_health_schema.json` so structured model health requires the new phrase-matrix warning fields.
- Added tests proving phrase-matrix dominance warnings are emitted without turning an otherwise valid matrix into a health failure.
- Updated score-route subprocess tests to run child processes with UTF-8 output and decode them as UTF-8, removing Windows locale sensitivity.
- Updated README and SKILL guidance so maintainers review phrase-matrix distribution warnings alongside rendered mismatches.
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Expected impact

- `model-audit-json` now distinguishes phrase-matrix schema/runtime failures from non-failing coverage distribution warnings.
- Current phrase-matrix health remains clean: `7` cases, `21` phrases, `21` rendered phrases, language counts `en=9`, `zh=12`, signal-family counts `behind=6`, `behind_and_cuda=2`, `clean=9`, `cuda_detour=4`, `0` distribution warnings, and `0` rendered signal mismatches.
- Score-route tests increased from 59 to 60.
- Full test suite remains at 103 tests, now passing under an explicit UTF-8 parent environment.

### Risks

- Distribution thresholds are heuristic: language dominance warns at `0.75`, and signal-family dominance warns at `0.70`.
- The current fixture is small, so one or two future phrases can materially change warning behavior.
- Tests now force UTF-8 for score-route subprocesses, which matches JSON/assets but may hide bugs specific to legacy console encodings.

### Test and verification evidence

- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -p test_score_route.py -v`: 60 score-route tests passed after the subprocess encoding fix.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 37 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B -m unittest discover -s tests -v`: 103 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, backend audit-json, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, phrase matrix cases `7`, phrases `21`, rendered phrases `21`, distribution warnings `0`, rendered signal mismatches `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Phrase matrix rows are still manually curated rather than generated from a coverage plan.
- Distribution warnings report dominance, but they do not suggest which missing phrase rows should be added next.
- Project Guardian is still unavailable in this environment, so the report cannot include its historical trend output.

### Next priorities

- Add explicit phrase-matrix coverage targets when new languages or signal families appear.
- Consider making distribution-warning thresholds configurable if fixture size grows significantly.
- Keep UTF-8 subprocess tests in the default verification gate to prevent Windows shell regressions.

## 2026-06-09 Autonomous Engineering Pass 75

### What was wrong

- Pass 74 added `assets/progress_phrase_matrix.json`, but model-audit output still ignored it.
- Maintainers running `model-audit-json` could see marker health and long-form corpus health, but not short phrase coverage or runtime phrase mismatches.
- A phrase matrix row could drift from `progress_update_signals()` and only be caught by unit tests, not by the model health surface used during data-model maintenance.

### Why it mattered

- `model-audit-json` is the main structured review command for progress signal changes.
- Short phrase rows are the fastest way to catch false-positive and true-positive marker regressions.
- Surfacing matrix counts and rendered mismatches in audit output makes regression coverage visible without reading test code.

### What changed

- Added `PROGRESS_PHRASE_MATRIX_PATH`, static phrase-matrix validation, loading, and runtime health payload generation in `scripts/score_route.py`.
- Added `progress_phrase_matrix_health` to `model-audit-json` with case count, phrase count, rendered phrase count, language counts, signal-family counts, mismatch count, mismatch details, and case rows.
- Added a `## Progress Phrase Matrix` section to `model-audit` Markdown output.
- Extended `assets/model_health_schema.json` with phrase-matrix health, case-row, mismatch-row, and signal-result definitions.
- Added tests proving phrase matrix counts match source rows and runtime signal mismatches are reported as health failures.
- Updated README and SKILL maintenance guidance to require reviewing phrase-matrix runtime mismatches.
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Expected impact

- `model-audit-json` now reports phrase matrix health alongside marker and corpus health.
- Progress phrase matrix coverage is visible as `7` cases, `21` phrases, `21` rendered phrases, and `0` rendered signal mismatches.
- Score-route tests increased from 58 to 59.
- Runtime behavior for ordinary route scoring is unchanged.

### Risks

- The model health schema remains version `1` even though the structured payload gained a required field, matching this project's existing schema-evolution pattern.
- Phrase matrix summary is now loaded for model-audit commands, so malformed phrase matrix data can fail maintenance audit commands earlier.
- The phrase matrix itself is still curated and should not be treated as exhaustive.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 59 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 37 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 102 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, phrase matrix cases `7`, phrases `21`, rendered phrases `21`, languages `en=9`, `zh=12`, signal families `behind=6`, `behind_and_cuda=2`, `clean=9`, `cuda_detour=4`, and rendered signal mismatches `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Phrase matrix rows are not generated from a combinatorial source.
- The phrase matrix health section has no distribution warnings yet.
- Long-form corpus and short phrase matrix still need manual coordination when adding new signal families.

### Next priorities

- Consider distribution warnings for phrase matrix language or signal-family dominance if the matrix grows.
- Add phrase rows only when new real phrasing appears or a marker/filter changes.
- Keep full validation and CLI smoke as required gates after every model-audit payload change.

## 2026-06-09 Autonomous Engineering Pass 74

### What was wrong

- Progress-signal regression coverage had grown through focused unit tests and long-form corpus rows, but short phrase coverage was still embedded in test code.
- Adding future false-positive filters required maintainers to inspect scattered literals instead of a structured, schema-validated phrase matrix.
- The project had no compact audit fixture for clean, behind, CUDA-detour, and mixed signal combinations across English, Chinese, and mixed-script phrasing.

### Why it mattered

- Progress-update routing is a fragile area because small marker or regex changes can silently create false route-correction warnings.
- Short phrase rows make boundary and negation regressions easier to review than long prose-only corpus cases.
- A schema-backed matrix lets maintainers add phrases without editing Python test logic for every new row.

### What changed

- Added `assets/progress_phrase_matrix.json` with English, Chinese, and mixed-script phrase rows for clean false positives, true behind signals, true CUDA/GPU detours, and mixed behind+CUDA signals.
- Added `assets/progress_phrase_matrix_schema.json` to validate templates, phrase rows, signal families, and expected signal shapes.
- Added a runtime test that renders each phrase through language-specific templates and verifies `progress_update_signals()`.
- Added repository contract tests for the new matrix schema, schema matching, and invalid matrix shapes.
- Updated README and SKILL bundled-resource guidance to document the phrase matrix as an executable progress-signal fixture.
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Expected impact

- Progress-signal phrase coverage increased by 21 generated phrase checks without adding more ad hoc literals to the core test body.
- Score-route tests increased from 57 to 58.
- Repository contract tests increased from 34 to 37.
- JSON asset/schema files under `assets/` and `examples/` increased from 18 to 20.
- Runtime behavior is unchanged; this pass improves regression coverage and maintainability.

### Risks

- The phrase matrix is still manually curated and may not cover all real-world phrasing.
- The matrix is executed by tests but not yet summarized in `model-audit-json`.
- Shared templates keep the fixture compact, but some positive/negative phrases may read less natural than the long-form corpus rows.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 58 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 37 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 101 tests passed.
- `python -B -m json.tool`: parsed all 20 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Phrase matrix health is not yet surfaced in model-audit output.
- More mixed-script positive and clean rows may be useful after observing real user progress updates.
- The phrase matrix does not replace long-form corpus cases; both must stay synchronized with signal model changes.

### Next priorities

- Consider adding phrase-matrix summary counts to `model-audit-json`.
- Expand phrase rows only when new real phrasing appears or a marker/filter changes.
- Keep full validation running after every progress-signal fixture change.

## 2026-06-09 Autonomous Engineering Pass 73

### What was wrong

- Pass 72 covered Chinese `显卡` marker-before-negation phrases, but mixed-script Chinese updates such as `CUDA 也没有用` or `GPU 没有看` still triggered `cuda_detour=True`.
- The false-positive suffix filters for ASCII `cuda` and `gpu` only handled English suffix negation like `was not used`.
- Chinese users often mix English technical terms with Chinese status text, so this created avoidable low-ROI CUDA/GPU detour warnings.

### Why it mattered

- A clean progress update that explicitly says CUDA/GPU was not used should not cause route correction.
- False CUDA/GPU detour warnings can incorrectly cut `CUDA fundamentals` and distract from the user's actual status.
- Mixed-script input is common for AI/CS learning plans, especially around terms such as CUDA, GPU, RAG, and API.

### What changed

- Added Chinese suffix-negation false-positive filters for ASCII `cuda` and `gpu` in `assets/progress_signal_model.json`.
- Added `zh_mixed_script_cuda_negation_clean` to `assets/progress_update_corpus.json`.
- Added direct validation cases for `CUDA 也没有用` / `GPU 没有看` staying clean and a real `CUDA` tutorial update still triggering `cuda_detour=True`.
- Updated fixed `model-audit` and `model-audit-json` expectations in `tests/test_score_route.py`.
- Updated README maintenance guidance to list `CUDA 也没有用` as a covered marker-before-negation false-positive shape.
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Expected impact

- Mixed-script Chinese clean updates no longer trigger false CUDA/GPU detour warnings.
- False-positive suffix pattern count increases from 7 to 9 because `cuda` and `gpu` each gain a Chinese suffix-negation filter.
- Progress-update corpus increases from 12 to 13 cases, clean cases from 6 to 7, Chinese rows from 5 to 6, and `marker_before_negation_clean` rows from 2 to 3.
- Runtime route-scoring architecture stays data-driven; no scorer code changes were required.

### Risks

- The new filter intentionally targets suffix negation verbs such as "没有用", "没看", "不学", and "不优先"; unusual phrases outside that verb list may still need future coverage.
- The filter could suppress a rare ambiguous phrase where the user mentions CUDA followed immediately by a Chinese negation verb while still describing a real detour, but direct positive `CUDA` tutorial coverage remains intact.
- Corpus examples are still curated and finite.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 57 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 97 tests passed.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, false-positive suffix patterns `9`, corpus cases `13`, clean cases `7`, languages `en=7`, `zh=6`, `marker_before_negation_clean=3`, signal families `clean=7`, and corpus distribution warnings `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Broader mixed-script phrase generation is still manual.
- The Chinese suffix-negation verb list may need expansion if real user updates reveal additional phrasing.
- False-positive filter maintenance may benefit from language/shape grouping if the pattern list keeps growing.

### Next priorities

- Consider adding a small phrase-matrix generator for progress-signal clean and positive cases.
- Watch for additional mixed-script status phrasing around `RAG`, `API`, `LoRA`, `CUDA`, and `GPU`.
- Keep `model-audit-json` as the required health check after every progress-signal model change.

## 2026-06-09 Autonomous Engineering Pass 72

### What was wrong

- Pass 71 added durable English corpus coverage for marker-before-negation clean updates, but the matching Chinese long-form corpus row was still absent.
- The runtime false-positive filter already handled `zh` suffix patterns such as marker followed by negation, yet corpus health could not prove that behavior in a realistic Chinese progress update.
- This left the corpus less balanced than the signal model: focused tests covered the behavior, but the model-audit surface still had only one `marker_before_negation_clean` case.

### Why it mattered

- The progress-update corpus is the durable regression surface maintainers review before changing route-correction signals.
- Chinese users can naturally write marker-before-negation phrases such as "显卡也没看"; without corpus coverage, future filter edits could reintroduce false CUDA/GPU detour warnings.
- Symmetric English and Chinese corpus rows make model-audit distributions easier to inspect and reduce the chance of language-specific regression.

### What changed

- Added `zh_marker_before_negation_clean` to `assets/progress_update_corpus.json`.
- The new row asserts that a Chinese update with `显卡` followed by a negation stays clean: `present=True`, `behind=False`, `cuda_detour=False`, and no progress warning codes.
- Updated fixed `model-audit` and `model-audit-json` expectations in `tests/test_score_route.py`.
- Refreshed corpus totals from 11 to 12 cases, clean cases from 5 to 6, Chinese rows from 4 to 5, and `marker_before_negation_clean` case count from 1 to 2.
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Expected impact

- Chinese marker-before-negation behavior is now covered by both focused runtime tests and long-form corpus validation.
- `model-audit-json` now reports `marker_before_negation_clean=2` and language counts `en=7`, `zh=5`.
- The added clean case does not change scoring behavior; it makes an existing false-positive filter harder to regress.
- Corpus distribution warnings remain at `0`.

### Risks

- The new row covers `显卡` suffix negation, not ASCII `CUDA` followed by Chinese negation such as `CUDA 也没有用`.
- Corpus examples remain curated and finite.
- Adding more clean cases over time may require reviewing distribution warning thresholds if clean coverage becomes dominant.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 57 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, corpus cases `12`, clean cases `6`, languages `en=7`, `zh=5`, `marker_before_negation_clean=2`, signal families `clean=6`, and corpus distribution warnings `0`.

### Remaining weaknesses

- ASCII `CUDA`/`GPU` followed by Chinese negation remains outside the suffix-filter corpus.
- Corpus examples are still manually curated rather than generated from a broader phrase matrix.
- False-positive filters may eventually need language/shape grouping if marker variants keep increasing.

### Next priorities

- Decide whether mixed-script clean cases such as `CUDA 也没有用` should be supported or explicitly documented as out of scope.
- Add phrase-matrix generation only if the curated corpus stops catching regressions cheaply.
- Continue using `model-audit-json` after every progress-signal or corpus change.

## 2026-06-09 Autonomous Engineering Pass 71

### What was wrong

- Marker-before-negation fixes were covered by focused unit tests, but the long-form progress-update corpus did not have a dedicated clean case.
- `model-audit-json` could report false-positive filter details, but corpus taxonomy could not distinguish marker-before-negation clean behavior from ordinary `negated_clean` rows.
- Future maintainers reviewing corpus distribution would not see that the `GPU was not studied` class had a durable long-form regression fixture.

### Why it mattered

- The corpus is the durable audit surface for realistic progress-update text.
- Marker-before-negation is a distinct failure shape from prefix negation and idiomatic false positives.
- Keeping it visible in `case_type_counts` makes future false-positive filter maintenance easier to review.

### What changed

- Added `marker_before_negation_clean` as a first-class progress-update corpus case type in runtime validation and both JSON schemas.
- Added `english_marker_before_negation_clean` to `assets/progress_update_corpus.json`.
- The new corpus row combines `GPU was not studied` and `CUDA was not used` in one long-form clean update.
- Updated `model-audit` and `model-audit-json` test expectations for corpus totals, language counts, clean counts, case-type counts, and signal-family counts.
- Updated README corpus guidance to mention marker-before-negation clean cases.

### Expected impact

- Progress-update corpus increased from 10 to 11 cases.
- Clean corpus cases increased from 4 to 5.
- English corpus rows increased from 6 to 7 while Chinese rows remain 4.
- `model-audit-json` now reports `marker_before_negation_clean=1` in corpus case-type counts.
- Runtime route-scoring behavior is unchanged; this pass adds durable corpus coverage and taxonomy.

### Risks

- The new corpus case is English-only; Chinese marker-before-negation remains covered by focused tests and suffix-filter examples.
- The taxonomy adds one more enum value that must stay synchronized across runtime validation and schemas.
- The corpus still uses curated cases rather than randomized generation.

### Test and verification evidence

- `english_marker_before_negation_clean` returns `present=True`, `behind=False`, and `cuda_detour=False` when passed through `progress_update_signals()`.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 57 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 97 tests passed.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, corpus cases `11`, clean cases `5`, languages `en=7`, `zh=4`, `marker_before_negation_clean=1`, signal families `clean=5`, and corpus distribution warnings `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Chinese marker-before-negation does not yet have a dedicated long-form corpus row.
- Corpus examples remain curated and finite.
- False-positive filter growth may eventually need its own grouping taxonomy.

### Next priorities

- Add a Chinese marker-before-negation corpus row if the corpus needs language symmetry.
- Consider grouping false-positive filters by language and shape if the filter list keeps growing.
- Keep using `model-audit-json` to review corpus distribution after every progress-signal change.

## 2026-06-09 Autonomous Engineering Pass 70

### What was wrong

- English GPU/CUDA detour detection handled negation before the marker, but not marker-before-negation phrasing such as `GPU was not studied` or `CUDA was not used`.
- Those updates explicitly say the user did not spend time on GPU/CUDA, yet the marker itself appeared before the negation and triggered `cuda_detour=True`.
- This was the English counterpart of the Chinese `显卡也没看` false-positive fixed in the previous pass.

### Why it mattered

- False CUDA/GPU detour warnings can produce unnecessary route-correction advice.
- English progress updates commonly use passive phrasing such as `GPU was not studied this week`.
- The existing data-backed suffix filter path can suppress this without changing deterministic scorer logic.

### What changed

- Added narrow `cuda` and `gpu` false-positive suffix patterns to `assets/progress_signal_model.json`.
- Added regression cases proving `GPU was not studied` and `CUDA was not used` remain clean.
- Kept a positive control proving `I worked through GPU tutorials this week` still triggers `cuda_detour`.
- Updated model-audit expectations for false-positive marker and pattern counts.
- Updated README and SKILL maintenance guidance to describe English/Chinese marker-before-negation cases.

### Expected impact

- False-positive filter marker count increased from 3 to 5.
- False-positive suffix pattern count increased from 5 to 7.
- `model-audit-json` now reports false-positive markers `behind`, `cuda`, `gpu`, `no time`, and `显卡`.
- Ordinary positive GPU/CUDA detour detection remains active.

### Risks

- The English suffix pattern is intentionally narrow and may not cover every passive negation wording.
- The pattern focuses on study/use/practice/review style verbs to avoid suppressing real GPU/CUDA detours.
- The long-form progress-update corpus remains unchanged; this pass adds focused unit coverage.

### Test and verification evidence

- Probe before the fix showed `GPU was not studied this week; the project stayed on schedule.` and `CUDA was not used this week; the project stayed on schedule.` produced `cuda_detour=True`.
- After the fix, both post-marker negation examples return `cuda_detour=False`, while `I worked through GPU tutorials this week.` returns `cuda_detour=True`.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 57 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 97 tests passed.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, `false_positive_marker_count=5`, `false_positive_pattern_count=7`, `marker_overlap_count=2`, progress distribution warnings `0`, corpus cases `10`, corpus distribution warnings `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip` after this pass.

### Remaining weaknesses

- Passive negation coverage is still curated rather than semantic.
- The long-form corpus does not yet include a dedicated marker-before-negation clean row.
- `cuda`/`gpu` remain short ASCII markers and still require boundary/risk review when adding adjacent terms.

### Next priorities

- Add a long-form corpus row for marker-before-negation clean cases if this pattern repeats across real updates.
- Consider grouping false-positive rules by language/shape if the filter list keeps growing.
- Keep positive controls beside every new false-positive suffix pattern.

## 2026-06-09 Autonomous Engineering Pass 69

### What was wrong

- Chinese GPU/CUDA detour detection handled negation before the marker, such as `没看显卡`, but not marker-before-negation phrasing such as `显卡也没看`.
- `显卡也没看` means the user did not spend time on the GPU detour, but the marker `显卡` appeared before the negation and was therefore treated as a positive detour signal.
- This could incorrectly add `progress_update:cuda_detour` and tell the user to prune work they were explicitly not doing.

### Why it mattered

- Progress-update rerouting is a user-facing safety rail; false CUDA/GPU detours can produce unnecessary warnings and route corrections.
- Chinese status updates commonly use post-marker negation (`X 也没看`, `X 没学`) in addition to pre-marker negation.
- The existing data-driven false-positive suffix filter mechanism was the right place to capture this without adding hard-coded Chinese logic to `scripts/score_route.py`.

### What changed

- Added a `显卡` false-positive suffix pattern to `assets/progress_signal_model.json`.
- The new pattern suppresses Chinese marker-before-negation phrases such as `显卡也没看`, `显卡没学`, and similar negative follow-ups.
- Added regression coverage proving `显卡也没看` remains clean while `在看显卡优化教程` still triggers `cuda_detour`.
- Updated model-audit expectations for false-positive marker and pattern counts.
- Updated README and SKILL maintenance guidance to mention marker-before-negation false positives.

### Expected impact

- False-positive filter marker count increased from 2 to 3.
- False-positive suffix pattern count increased from 4 to 5.
- `model-audit-json` now reports false-positive markers `behind`, `no time`, and `显卡`.
- Ordinary positive GPU/CUDA detour detection remains active.

### Risks

- The suffix filter is curated and does not cover every possible Chinese post-marker negation phrasing.
- The pattern is intentionally narrow around common learning/looking/using verbs to avoid suppressing real GPU detours.
- The progress-update corpus remains unchanged; this pass adds focused unit coverage rather than another long-form corpus row.

### Test and verification evidence

- Probe before the fix showed `这周显卡也没看，项目按计划推进。` produced `cuda_detour=True`.
- After the fix, `progress_update_signals()` returns `cuda_detour=False` for `显卡也没看` and `cuda_detour=True` for `在看显卡优化教程`.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 57 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 97 tests passed.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, `false_positive_marker_count=3`, `false_positive_pattern_count=5`, `marker_overlap_count=2`, progress distribution warnings `0`, corpus cases `10`, corpus distribution warnings `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip`; artifact size after refresh: 144159 bytes.

### Remaining weaknesses

- English marker-before-negation phrases such as `GPU was not studied` are not yet separately covered.
- Chinese post-marker negation coverage is pattern-based and curated, not exhaustive.
- The long-form corpus does not yet include a dedicated marker-before-negation clean row.

### Next priorities

- Add an English marker-before-negation filter and test if real progress updates show that phrasing.
- Consider adding a corpus row for marker-before-negation clean cases if this pattern appears in more than one marker family.
- Keep false-positive suffix patterns narrow and review them through `model-audit-json`.

## 2026-06-09 Autonomous Engineering Pass 68

### What was wrong

- The previous Chinese negation matrix documented the `没` + `时间不够` overlap, but `model-audit-json` did not surface marker overlaps as a first-class maintenance signal.
- Maintainers could add or change Chinese progress markers and miss that a negation prefix plus one marker can create a different positive marker.
- A first naive overlap implementation also showed a noisy edge case: Chinese negation prefixes prepended to English markers produced irrelevant English substring rows such as `fell behind` -> `behind`.

### Why it mattered

- Progress-update rerouting depends on short heuristic marker matching, so marker composition risks need to be visible in the same health surface as short-token and substring marker risks.
- `model-audit-json` is the durable tooling interface for route-model maintenance; overlap risks should not require reading tests or changelog prose.
- Keeping the overlap audit scoped to Chinese/non-ASCII marker compositions avoids burying the actionable Chinese risk under cross-language noise.

### What changed

- Added `progress_marker_overlap_rows()` to detect Chinese negation-prefix compositions that create a distinct unnegated progress marker.
- Extended `progress_signal_health_payload()` with `marker_overlap_count` and `marker_overlaps`.
- Extended Markdown `model-audit` output to display marker overlap rows.
- Extended `assets/model_health_schema.json` with a `progress_marker_overlap` definition and required overlap fields.
- Added structured JSON, Markdown, schema, and minimal-model tests for marker overlap auditing.
- Updated README and SKILL maintenance guidance to tell maintainers to review Chinese negation-prefix marker overlaps.

### Expected impact

- `model-audit-json` now reports two current overlap rows: `没+时间不够 -> 没时间` and `并没+时间不够 -> 没时间`.
- `test_score_route.py` increased from 56 to 57 tests.
- Full repository tests increased from 96 to 97 tests.
- Ordinary route scoring behavior is unchanged; the new signal is maintenance/audit-only.

### Risks

- The overlap audit is intentionally scoped to non-ASCII marker compositions and does not attempt broad multilingual morphology.
- The rows are review signals, not load-blocking validation errors.
- Windows console encoding can display Chinese overlap samples incorrectly unless `PYTHONIOENCODING=utf-8` is set; JSON content remains parseable.

### Test and verification evidence

- Initial targeted test run failed because a naive implementation reported 14 overlap rows, including noisy Chinese-prefix-plus-English-marker combinations.
- After scoping the audit to non-ASCII markers, `python -B -m unittest discover -s tests -p test_score_route.py -v`: 57 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 97 tests passed.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `PYTHONIOENCODING=utf-8 python -B scripts\score_route.py --format model-audit-json`: `validation_status=pass`, `marker_overlap_count=2`, `marker_risk_count=5`, progress distribution warnings `0`, corpus cases `10`, corpus distribution warnings `0`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip`; artifact size after refresh: 142973 bytes.

### Remaining weaknesses

- There is still no randomized Chinese fuzzing around arbitrary clause boundaries.
- The audit does not automatically decide whether an overlap is acceptable or should be filtered.
- The overlap surface is maintenance-focused; runtime false-positive suppression still depends on existing negation and suffix heuristics.

### Next priorities

- Add focused tests for Chinese clause-boundary punctuation if real user updates reveal ambiguous sentences.
- Consider an explicit allowlist or rationale field for accepted marker overlaps if the list grows beyond a few rows.
- Keep `model-audit-json` as the source of truth for progress-signal maintenance checks.

## 2026-06-09 Autonomous Engineering Pass 67

### What was wrong

- Chinese negation behavior was still covered by examples and corpus rows, but not by a generated marker/prefix matrix.
- The previous property-style test focused on English ASCII markers, leaving Chinese marker prefixes less systematically guarded.
- While adding the matrix, the first run exposed an important overlap: `没` + `时间不够` creates the separate positive marker `没时间`.

### Why it mattered

- Chinese route-correction support depends on short-window negation being stable across several prefixes and marker families.
- Overlapping Chinese markers can create real positive signals even when one marker occurrence is negated.
- The test should document that boundary instead of encoding an unrealistic false-negative expectation.

### What changed

- Added `test_chinese_progress_marker_negation_properties`.
- The new test covers six Chinese negation prefixes against Chinese behind markers and the `显卡` compute-detour marker.
- The test verifies positive Chinese markers still trigger the intended signal.
- The test verifies negated marker occurrences are detected as negated and do not produce route-correction/CUDA signals.
- The matrix intentionally skips `没`/`并没` plus `时间不够`, because those strings contain the distinct positive marker `没时间`.

### Expected impact

- `test_score_route.py` increased from 55 to 56 tests.
- Chinese negation behavior is now guarded by a generated matrix in addition to corpus examples.
- Runtime behavior is unchanged.

### Risks

- The matrix is deterministic and still does not fuzz arbitrary Chinese clauses.
- Skipping the `没时间不够` overlap is intentional, but future maintainers need to preserve that distinction if marker sets change.
- The heuristic still uses a short Chinese negation window.

### Test and verification evidence

- Initial matrix run failed for `没时间不够` and `并没时间不够`, correctly revealing overlap with the separate `没时间` marker.
- After excluding that overlap, `python -B -m unittest discover -s tests -p test_score_route.py -v`: 56 score-route tests passed.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B -m unittest discover -s tests -v`: 96 tests passed.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix using the current `--input` contract passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).
- Refreshed `outputs/skillgap-navigator.zip`; artifact size after refresh: 140811 bytes.

### Remaining weaknesses

- There is still no randomized Chinese fuzzing.
- Chinese negation is still heuristic and window-limited.
- Marker overlap risks remain possible if new Chinese markers are added without audit.

### Next priorities

- Add a marker-overlap audit if Chinese marker lists continue to grow.
- Keep matrix tests close to matcher behavior instead of broad natural-language claims.
- Continue full verification after every progress-signal change.

## 2026-06-09 Autonomous Engineering Pass 66

### What was wrong

- Progress-update negation and ASCII boundary behavior had individual example tests, but not a compact property-style matrix.
- Short ASCII markers such as `late`, `gpu`, and `cuda` are fragile because substring matches can silently create false reroutes.
- English negation prefixes were covered by a few examples, but not systematically across both behind markers and CUDA/GPU markers.

### Why it mattered

- The matcher is intentionally heuristic; broad regression matrices catch accidental changes better than isolated examples.
- Route correction is user-facing: a false positive can unnecessarily prune the user's plan.
- Boundary and negation behavior should be validated directly at the helper level and through final `progress_update_signals()`.

### What changed

- Added `test_progress_marker_negation_and_ascii_boundary_properties`.
- The new test iterates 10 English negation prefixes across `behind`, `late`, `stuck`, `cuda`, and `gpu`.
- The test verifies positive marker signals still fire when not negated.
- The test verifies contained ASCII words such as `latest`, `cuda11`, `egpu`, and `gpux` do not match short markers.
- The test verifies separator-bound examples such as `gpu-based`, `cuda tutorial`, and `late.` still match.

### Expected impact

- `test_score_route.py` increased from 54 to 55 tests.
- The test suite now protects the core marker boundary and negation contract with a generated matrix instead of isolated examples only.
- Runtime behavior is unchanged.

### Risks

- The matrix remains deterministic and curated, not randomized fuzzing.
- It validates current matcher semantics; if the intended negation window changes, the test will need intentional updates.
- The test focuses on English ASCII markers; Chinese negation remains covered by existing examples and corpus rows.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 55 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 95 tests passed.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit`: corpus health remained `validation=pass`, 10 cases, and `Distribution warnings: 0`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- There is still no randomized/property-based fuzzing dependency.
- Chinese marker boundary and negation behavior is still covered by examples rather than a generated matrix.
- The matcher remains heuristic by design.

### Next priorities

- Consider a generated Chinese negation matrix using existing Chinese markers.
- Add a lightweight taxonomy guide if corpus case types continue to grow.
- Keep full verification after every matcher or corpus change.

## 2026-06-09 Autonomous Engineering Pass 65

### What was wrong

- `negated_clean` existed as a first-class case type, but it had only one Chinese row.
- English negation-clean behavior was covered by scattered phrase tests, but not by the long-form corpus used by `model-audit-json`.
- The corpus did not have one row that simultaneously checked English negation, the `latest`/`late` boundary, and a negated GPU detour.

### Why it mattered

- The corpus is the durable audit surface for progress-update regression cases.
- English negation and ASCII marker boundaries are fragile because short markers such as `late` and `gpu` can create false positives.
- A single long-form corpus row gives maintainers reviewable evidence that the clean path remains clean when multiple risky markers appear in one update.

### What changed

- Added `english_negated_clean_with_boundary_terms` to `assets/progress_update_corpus.json`.
- The new case uses `case_type=negated_clean`, `signal_family=clean`, and expects no route-correction or CUDA/GPU warning codes.
- Updated model-audit expectations for corpus totals, language counts, clean counts, case-type counts, and signal-family counts.

### Expected impact

- `progress_update_corpus_health.case_count` increased from 9 to 10.
- `negated_clean` coverage increased from 1 to 2 rows.
- Clean corpus cases increased from 3 to 4.
- Language distribution remains healthy at `en=6`, `zh=4`; distribution warnings remain 0.

### Risks

- The new case is curated and does not replace fuzzing for arbitrary English negation phrasing.
- It intentionally combines several fragile markers in one row, so a future failure may require inspecting which marker regressed.
- Runtime behavior is unchanged; this pass increases regression coverage.

### Test and verification evidence

- Probe using `progress_update_signals()` returned `behind=False` and `cuda_detour=False` for the new text; marker inspection showed `behind`, `stuck`, and `gpu` were negated and `latest` did not match `late`.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 54 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 94 tests passed.
- `python -B -m json.tool assets\progress_update_corpus.json`: parsed successfully.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit`: corpus health reported 10 cases, `Clean cases: 4`, `negated_clean=2`, and `Distribution warnings: 0`.
- `python -B scripts\score_route.py --format model-audit-json`: corpus health reported languages `en=6`, `zh=4`, and signal families `behind=2`, `behind_and_cuda=2`, `clean=4`, `cuda_detour=2`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- The corpus still uses curated examples rather than generated or property-based cases.
- `negated_clean` now has English and Chinese coverage, but only one row per language.
- There is no automated taxonomy guide beyond schema enums and README guidance.

### Next priorities

- Add a lightweight taxonomy guide if corpus case types continue to grow.
- Consider property-style tests for negation windows and ASCII marker boundaries.
- Keep model-audit distribution warnings at 0 while adding any future corpus rows.

## 2026-06-09 Autonomous Engineering Pass 64

### What was wrong

- `zh_negated_status_clean` was categorized as `clean_false_positive`, mixing clean negated status updates with idiomatic or boundary false positives.
- The corpus taxonomy could show that a row was clean, but not whether it was clean because negation worked correctly.
- Future maintainers reviewing `case_type_counts` could not distinguish "no reroute because the signal was negated" from "no reroute because a phrase was an idiom or boundary case."

### Why it mattered

- Negation handling is a distinct failure mode from suffix or boundary false positives.
- Chinese progress-update support depends heavily on negation correctness, so its corpus label should be first-class.
- Cleaner taxonomy makes `model-audit-json` more useful as a maintenance surface without reading every corpus row.

### What changed

- Added `negated_clean` to the allowed progress-update corpus `case_type` enum in runtime validation.
- Added `negated_clean` to `assets/progress_update_corpus_schema.json` and `assets/model_health_schema.json`.
- Reclassified `zh_negated_status_clean` from `clean_false_positive` to `negated_clean`.
- Updated model-audit test expectations so `case_type_counts` now reports `clean_false_positive=1` and `negated_clean=1`.
- Added repository contract assertions that both corpus schema and model-health schema include `negated_clean`.
- Updated README maintenance guidance to distinguish `negated_clean` statuses from idiomatic/boundary false positives.

### Expected impact

- Model-audit now exposes a more precise corpus taxonomy while preserving the same route behavior.
- `progress_update_corpus_health.case_count` remains 9.
- Corpus distribution warnings remain 0.
- Current case-type distribution is `boundary_suffix_clean=1`, `clean_false_positive=1`, `false_positive_with_multi_signal=2`, `false_positive_with_true_positive=1`, `negated_clean=1`, `negation_with_cuda_detour=2`, and `negation_with_true_positive=1`.

### Risks

- Adding one taxonomy value increases schema coordination cost for future corpus edits.
- `negated_clean` currently has one row; if more negation-clean examples are added, distribution review should ensure it does not become a catch-all.
- This pass improves labels and contracts, not runtime signal detection.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 54 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 94 tests passed.
- `python -B -m json.tool assets\progress_update_corpus.json`, `assets\progress_update_corpus_schema.json`, and `assets\model_health_schema.json`: parsed successfully.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit`: corpus health reported `validation=pass`, 9 cases, `Distribution warnings: 0`, and `negated_clean=1`.
- `python -B scripts\score_route.py --format model-audit-json`: corpus health reported `case_type_counts.boundary_suffix_clean=1`, `clean_false_positive=1`, `negated_clean=1`, `negation_with_cuda_detour=2`, and `false_positive_with_multi_signal=2`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- `negated_clean` has only one concrete corpus row.
- The taxonomy still relies on manually curated labels.
- There is still no fuzz/property-based coverage for Chinese negation variants.

### Next priorities

- Add one more English or Chinese `negated_clean` case if a concrete real-world phrasing appears.
- Consider a lightweight taxonomy guide if case-type enum growth continues.
- Keep `model-audit-json` as the source of truth for corpus distribution review.

## 2026-06-09 Autonomous Engineering Pass 63

### What was wrong

- Pass 62 made corpus language imbalance visible, and the live corpus still triggered `corpus_distribution:language_dominance` because it had `en=5` and `zh=1`.
- Chinese progress-update coverage had only one long-form row, so clean negated statuses, CUDA/GPU detours, and mixed reroute signals in Chinese were underrepresented.
- The audit warning identified the imbalance but did not improve the regression surface by itself.

### Why it mattered

- The skill explicitly supports Chinese progress updates, timelines, aliases, and reroute signals, so the corpus needs representative Chinese regression rows.
- Balanced corpus coverage reduces the chance that future marker, negation, or false-positive changes pass English cases while regressing Chinese workflows.
- Removing an advisory warning through real coverage is stronger than suppressing or loosening thresholds.

### What changed

- Added `zh_negated_status_clean`, covering Chinese negated delay/stuck language that should remain clean.
- Added `zh_negated_behind_with_gpu_detour`, covering a negated Chinese behind signal plus a real GPU/CUDA detour.
- Added `zh_false_positive_then_real_behind_and_gpu`, covering a negated Chinese behind phrase followed by real unfinished/stuck progress and a GPU detour.
- Updated model-audit expectations for corpus totals, language counts, case-type counts, signal-family counts, warning-code counts, and warning rows.
- Updated README maintenance guidance to state that the corpus includes English and Chinese rows for clean statuses, true delays, CUDA/GPU detours, and mixed reroute signals.

### Expected impact

- `progress_update_corpus_health.case_count` increased from 6 to 9.
- Corpus language distribution improved from `en=5, zh=1` to `en=5, zh=4`.
- Corpus distribution warnings dropped from 1 to 0 without changing thresholds.
- Chinese route-correction regression coverage now includes clean, CUDA-only, and behind-plus-CUDA cases.

### Risks

- The new Chinese cases are still curated examples, not a fuzzed natural-language corpus.
- The existing taxonomy forces the mixed Chinese case into `false_positive_with_multi_signal`; that label is useful but still broad.
- More Chinese examples may eventually justify a separate case type for negated-clean versus idiomatic false-positive cases.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 54 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 94 tests passed.
- `python -B -m json.tool assets\progress_update_corpus.json`: parsed successfully.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit`: corpus health reported 9 cases, `en=5`, `zh=4`, and `Distribution warnings: 0`.
- `python -B scripts\score_route.py --format model-audit-json`: corpus health reported `behind=4`, `cuda=4`, `clean=3`, and signal families `behind=2`, `behind_and_cuda=2`, `clean=3`, `cuda_detour=2`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- The corpus still has more English than Chinese cases.
- Chinese case taxonomy is still manually curated and may be too coarse for future analysis.
- There is no fuzz or property-based generation for Chinese progress-update variants.

### Next priorities

- Add Chinese boundary/suffix-style clean cases if concrete false positives appear.
- Consider a separate `negated_clean` case type if more clean negation cases are added.
- Keep monitoring `model-audit-json` distribution warnings after every corpus change.

## 2026-06-09 Autonomous Engineering Pass 62

### What was wrong

- `README.md` already said model-audit exposed distribution warnings for lopsided corpus coverage, but `progress_update_corpus_health` did not emit warning fields.
- The current corpus is English-heavy (`en=5`, `zh=1`), but tooling had to infer that imbalance from raw counts.
- Schema consumers could not depend on a stable warning surface for corpus language or signal-family dominance.

### Why it mattered

- Documentation and runtime health output must agree, especially for integration-facing JSON contracts.
- Corpus imbalance is an advisory review issue, not a hard validation failure; it needs a structured warning instead of hidden tribal knowledge.
- A stable warning row shape lets dashboards and future gates monitor corpus drift without reimplementing ratio checks.

### What changed

- Added corpus-specific distribution thresholds for language dominance and signal-family dominance.
- Added `progress_update_corpus_distribution_warning_rows()`.
- Extended `progress_update_corpus_health_payload()` with `distribution_warning_count` and `distribution_warnings`.
- Extended Markdown `model-audit` to show corpus distribution warning counts and rows.
- Updated `assets/model_health_schema.json` so `progress_update_corpus_health` requires and validates the new warning fields.
- Updated tests for live model-health JSON, count/detail consistency, schema-required fields, and synthetic corpus dominance detection.
- Clarified README wording so marker and corpus distribution warnings are described separately.

### Expected impact

- `model-audit-json` now reports the current corpus language imbalance as one advisory warning.
- Current live warning row: `language=en`, `count=5`, `total=6`, `share=0.833`, `threshold=0.75`, `warning_code=corpus_distribution:language_dominance`.
- Signal-family distribution remains below the 0.70 warning threshold for the current corpus.
- Tooling can consume corpus warning rows using the same detail-row structure already used by marker distribution warnings.

### Risks

- Warning thresholds are heuristic and may need adjustment as the corpus grows.
- The shared `progress_distribution_warning` schema definition now allows both marker and corpus warning codes, so consumers should still inspect the parent health section.
- This pass surfaces the English-heavy corpus but does not add new Chinese corpus examples.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 54 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 94 tests passed.
- `python -B -m json.tool assets\model_health_schema.json`: parsed successfully.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit-json`: corpus health reported `distribution_warning_count=1` and `corpus_distribution:language_dominance` for `en=5/6`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose and snapshots.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Corpus taxonomy is still manually assigned.
- The corpus still has only one Chinese long-form progress-update case.
- Warning fields identify dominance but do not recommend which case type to add next.

### Next priorities

- Add targeted Chinese corpus cases for false-positive idioms, true delays, and CUDA/GPU detours.
- Consider adding a case-type diversity warning once corpus size makes dominance thresholds meaningful.
- Keep warning codes stable for downstream integrations.

## 2026-06-09 Autonomous Engineering Pass 61

### What was wrong

- `progress_update_corpus_health` reported case counts and signal distribution, but not why each case existed.
- The corpus lacked taxonomy fields for language, case type, and signal family.
- As the corpus grows, maintainers could accidentally over-index on one language or one type of progress-update failure without noticing in model-audit output.

### Why it mattered

- A long-form corpus is only useful if its coverage stays legible.
- Taxonomy makes corpus additions reviewable: every row must state its language, scenario type, and expected signal family.
- Model-audit should reveal corpus imbalance before it weakens regression coverage.

### What changed

- Added `language`, `case_type`, and `signal_family` to every row in `assets/progress_update_corpus.json`.
- Updated `assets/progress_update_corpus_schema.json` to require and enum-validate taxonomy fields.
- Extended `validate_progress_update_corpus()` to reject invalid taxonomy fields and signal-family drift from expected signals.
- Extended `progress_update_corpus_health_payload()` with `language_counts`, `case_type_counts`, and `signal_family_counts`.
- Extended model-audit Markdown with corpus language, case-type, and signal-family distributions and per-case taxonomy fields.
- Extended `assets/model_health_schema.json` to validate taxonomy distribution fields and taxonomy-rich case rows.
- Added tests for schema taxonomy requirements, invalid taxonomy values, model-health taxonomy fields, detail-row consistency, and taxonomy drift.
- Updated README and SKILL guidance to mention corpus taxonomy review.

### Expected impact

- `model-audit-json` now exposes corpus taxonomy coverage without opening the corpus file.
- Current corpus language distribution is `en=5`, `zh=1`.
- Current signal-family distribution is `behind=2`, `behind_and_cuda=1`, `clean=2`, `cuda_detour=1`.
- Case-type distribution is explicit, with one case in each of the six current scenario types.

### Risks

- Taxonomy values are curated labels and still require review when adding ambiguous samples.
- The current corpus intentionally has only one Chinese case, so language distribution is visible but not balanced.
- Adding a new taxonomy category now requires schema, tests, and audit expectations to change together.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 53 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 93 tests passed.
- `python -B -m json.tool assets\progress_update_corpus.json`, `assets\progress_update_corpus_schema.json`, and `assets\model_health_schema.json`: parsed successfully.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit-json`: corpus taxonomy reported `language_counts={'en': 5, 'zh': 1}`, `signal_family_counts={'behind': 2, 'behind_and_cuda': 1, 'clean': 2, 'cuda_detour': 1}`, and one case in each current `case_type`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Corpus taxonomy is still manually assigned.
- The corpus is visibly English-heavy (`en=5`, `zh=1`).
- There is no warning threshold yet for corpus taxonomy imbalance.

### Next priorities

- Add corpus distribution warnings if the corpus grows and stays lopsided.
- Add more Chinese long-form examples when concrete false positives or false negatives appear.
- Keep corpus taxonomy values small and stable to avoid noisy audit output.

## 2026-06-09 Autonomous Engineering Pass 60

### What was wrong

- `model-audit-json` did not summarize `assets/progress_update_corpus.json`.
- Maintainers had to inspect the corpus file or run tests to see case count, signal distribution, warning-code distribution, and per-case coverage.
- Corpus semantic drift could be detected by tests, but the model-audit surface did not expose the corpus as a first-class health artifact.

### Why it mattered

- The corpus is now the regression surface for long-form progress updates.
- Audit output should show whether the corpus remains balanced across behind, CUDA/GPU detour, and clean cases.
- Downstream tools need one health payload that covers route model, progress signal model, and progress-update corpus state.

### What changed

- Added `PROGRESS_UPDATE_CORPUS_PATH` to `scripts/score_route.py`.
- Added `validate_progress_update_corpus()` and `load_progress_update_corpus()`.
- Added `progress_update_corpus_health_payload()`.
- Extended `route_model_health_payload()` with `progress_update_corpus_health`.
- Extended Markdown `model-audit` with a `Progress Update Corpus` section and per-case rows.
- Updated `assets/model_health_schema.json` with `progress_update_corpus_health` and `progress_update_corpus_case_health`.
- Added tests for corpus health structure, count/detail consistency, schema validation, Markdown output, and contract-drift detection.
- Updated README and SKILL guidance so model-audit users review corpus case distribution.

### Expected impact

- `model-audit-json` now reports corpus validation status, case count, behind/CUDA/clean distribution, warning-code counts, and case rows.
- Current corpus health reports 6 cases, 3 behind-positive cases, 2 CUDA-detour cases, 2 clean cases, and 6 detail rows.
- Corpus warning-code counts are now visible as `progress_update:route_correction=3` and `progress_update:cuda_detour=2`.

### Risks

- Corpus health validates expected signal consistency, but not whether the expected labels are objectively correct.
- Ordinary route generation still does not load the corpus; only model-audit paths do.
- The corpus is still a curated fixture set, not a real-world sampled evaluation dataset.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 52 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 92 tests passed.
- `python -B -m json.tool assets\model_health_schema.json`: parsed successfully and includes `progress_update_corpus_health`.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit-json`: corpus health reported `validation=pass`, `cases=6`, `behind=3`, `cuda=2`, `clean=2`, warning counts `progress_update:cuda_detour=2` and `progress_update:route_correction=3`, and `rows=6`.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Corpus expected labels still need human review when new ambiguous samples are added.
- Corpus health does not yet report language distribution or false-positive/true-positive taxonomy.
- The fixture set remains small.

### Next priorities

- Add corpus taxonomy fields if more cases are added.
- Add real false-positive or false-negative samples as they appear.
- Keep model-audit summaries focused on high-signal maintenance checks.

## 2026-06-09 Autonomous Engineering Pass 59

### What was wrong

- `assets/progress_update_corpus.json` had runtime coverage but no independent machine-readable schema.
- Corpus shape requirements such as case naming, minimum text length, signal fields, and allowed warning codes were embedded in tests rather than expressed as an asset contract.
- Maintainers adding new corpus rows could accidentally add misspelled fields or unsupported warning codes and only discover the problem through less direct runtime failures.

### Why it mattered

- The corpus is intended to become the long-form regression surface for progress-update routing.
- A schema makes the corpus safer to edit and easier for integrations or future tooling to validate.
- Explicit bad-case schema tests prove the contract rejects common maintenance errors.

### What changed

- Added `assets/progress_update_corpus_schema.json`.
- Added the schema to required-file checks.
- Added `PROGRESS_UPDATE_CORPUS_SCHEMA` to repository contract tests.
- Added `test_progress_update_corpus_schema_is_valid_json`.
- Added `test_progress_update_corpus_matches_schema_subset`.
- Added `test_progress_update_corpus_schema_rejects_invalid_cases` covering invalid names, missing signal fields, unknown warning codes, and too-short progress text.
- Updated README and SKILL resource listings to document the schema.

### Expected impact

- Corpus edits now have a direct structural contract before runtime signal behavior is evaluated.
- Repository contract coverage increased from 31 to 34 tests.
- Full test coverage increased from 88 to 91 tests.
- Maintainers can validate 18 JSON assets/examples, including both the corpus and corpus schema.

### Risks

- The schema validates shape, not semantic correctness of expected outcomes.
- The schema-subset validator intentionally covers the subset used by project contracts, not full JSON Schema semantics such as uniqueness.
- Corpus case-name uniqueness remains enforced by the runtime corpus test.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 34 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 91 tests passed.
- `python -B -m json.tool assets\progress_update_corpus_schema.json`: parsed successfully.
- `python -B -m json.tool assets\progress_update_corpus.json`: parsed successfully.
- `python -B -m json.tool`: parsed all 18 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Corpus semantic correctness still depends on runtime tests and human review.
- The corpus is still small and curated.
- `model-audit-json` does not yet summarize corpus size or case distribution.

### Next priorities

- Add a corpus-health section to `model-audit-json` if corpus growth continues.
- Expand corpus only with concrete false-positive or false-negative examples.
- Keep schema, corpus, and runtime tests aligned when adding new progress-update warning codes.

## 2026-06-09 Autonomous Engineering Pass 58

### What was wrong

- Progress-update tests covered short phrases, negation examples, group examples, and false-positive snippets, but there was no reusable long-form corpus.
- Mixed natural updates can contain false-positive idioms, negated signals, true behind signals, and CUDA detours in one paragraph.
- Without a data-backed corpus, adding future false-positive rules would rely too much on inline test cases and could miss route/validation consistency drift.

### Why it mattered

- `progress_update` drives route-correction warnings, pruning, and validation warning codes.
- Long-form student updates are more realistic than isolated marker phrases.
- A corpus file gives maintainers a clear place to add real-world regressions without burying examples in test code.

### What changed

- Added `assets/progress_update_corpus.json` with 6 long-form regression cases.
- Covered mixed English and Chinese cases across false-positive idioms, negation, true behind/time-pressure signals, and CUDA/GPU detours.
- Added `test_progress_update_corpus_cases_match_validation_contract`.
- The new test validates corpus uniqueness, minimum text length, signal shape, `progress_update_signals`, route-correction `behind`, progress warning codes, CUDA pruning, and next-7-days behavior.
- Added the corpus file to repository required-file checks.
- Updated README and SKILL resource lists to document the corpus.

### Expected impact

- Progress-update regression coverage now includes realistic mixed paragraphs instead of only isolated phrases.
- The corpus currently has 6 cases: 3 behind-positive, 2 CUDA-positive, and 2 clean/no-warning cases.
- Future false-positive and true-positive examples can be added in data with explicit expected signals and warning codes.

### Risks

- The corpus is still small and curated, not a statistically representative real-world dataset.
- Expected outcomes encode current deterministic behavior, so review is still needed before adding ambiguous examples.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 51 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 88 tests passed.
- `python -B -m json.tool assets\progress_update_corpus.json`: parsed successfully.
- `python -B -m json.tool`: parsed all 17 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Corpus summary: 6 cases, 3 `behind=true`, 2 `cuda_detour=true`, 2 clean/no-warning cases.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- The corpus is not yet generated from real user progress-update logs.
- There is no separate JSON Schema for the corpus; the runtime test currently enforces the required shape.
- Progress-update interpretation remains deterministic marker/regex matching.

### Next priorities

- Add a compact schema or model-audit summary for the corpus if it grows beyond a small fixture.
- Add more real-world long-form cases when concrete false positives or false negatives appear.
- Continue keeping positive controls beside every new false-positive rule.

## 2026-06-09 Autonomous Engineering Pass 57

### What was wrong

- `model-audit-json` exposed false-positive filter counts but not the concrete marker keys or regex patterns.
- Maintainers still had to open `assets/progress_signal_model.json` to review which suffix filters were active.
- Count-only health output made it harder for downstream tools to detect accidental filter drift.

### Why it mattered

- False-positive filters directly affect whether a progress update triggers route correction.
- Reviewers need to see the exact filter surface before adding or changing short/ambiguous progress markers.
- Machine-readable health output should be strong enough for CI gates or dashboards without duplicating asset parsing.

### What changed

- Added `progress_false_positive_filter_rows()` to `scripts/score_route.py`.
- Extended `progress_signal_health` with `false_positive_filters`, each containing `marker`, `pattern_count`, and `patterns`.
- Updated `assets/model_health_schema.json` with a `progress_false_positive_filter` definition.
- Updated Markdown `model-audit` output to list false-positive filter detail rows.
- Added tests that verify exact false-positive filter rows and that aggregate counts match the detail rows.
- Updated README and SKILL guidance to mention false-positive filter details in model audits.

### Expected impact

- `model-audit-json` now reports 2 false-positive filter rows for `behind` and `no time`.
- Tools can validate the exact 4 suffix regex patterns without reparsing the progress-signal asset.
- Manual model review is faster because `model-audit` shows filter details next to marker risks and distribution warnings.

### Risks

- The audit now exposes regex strings, so downstream consumers should treat them as data, not execute them blindly.
- The false-positive filter strategy remains deterministic suffix matching and still depends on concrete fixtures.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 50 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 87 tests passed.
- `python -B scripts\score_route.py --format model-audit-json | python -B -m json.tool`: parseable structured model health.
- `python -B scripts\score_route.py --format model-audit-json`: `validation=pass`, `fp_markers=2`, `fp_patterns=4`, `fp_filter_rows=2`, `rows=behind,no time`, `warnings=0`.
- `python -B -m json.tool`: parsed all 16 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker/regex matching, not semantic classification.
- False-positive filters cover only known idioms.
- There is no corpus-based long-progress-update evaluation set yet.

### Next priorities

- Add representative long-form progress-update fixtures to test combined negation, false-positive, and true-positive cases.
- Consider a small corpus fixture file if additional real-world progress updates appear.
- Continue strengthening audit outputs only where they reduce maintenance ambiguity.

## 2026-06-09 Autonomous Engineering Pass 56

### What was wrong

- False-positive suffix filters for progress updates were runtime-significant but hardcoded in `scripts/score_route.py`.
- The progress signal model audit could report marker and distribution risk, but it could not report or validate the false-positive filter surface.
- Future maintainers could edit `assets/progress_signal_model.json` and assume all signal behavior lived there while suffix filters still drifted in code.

### Why it mattered

- Progress updates can trigger route-correction warnings and pruning, so false-positive behavior is part of the skill's decision contract.
- Data-backed filters are easier to audit than hidden constants.
- Loader validation should fail fast when a filter references an unknown marker or contains invalid regex.

### What changed

- Added `false_positive_suffix_patterns` to `assets/progress_signal_model.json`.
- Updated `assets/progress_signal_model_schema.json` and loader validation for required non-empty pattern lists.
- Added validation for unknown false-positive marker keys, uppercase marker keys, empty lists, empty regex strings, and invalid regex.
- Replaced hardcoded suffix filter constants with compiled patterns loaded from the progress signal model.
- Extended `progress_signal_health` and `assets/model_health_schema.json` with `false_positive_marker_count` and `false_positive_pattern_count`.
- Updated tests, README, and SKILL resource notes to reflect the data-backed filters.

### Expected impact

- Route-correction signal behavior is now more inspectable from the asset model.
- `model-audit-json` now exposes 2 false-positive marker keys and 4 suffix patterns.
- Future false-positive fixtures can be added by editing the progress signal asset and schema/tests together.

### Risks

- The filters are still deterministic regex suffix checks, not semantic classification.
- The current filter list remains intentionally narrow and only covers observed idioms.
- More real progress-update text is needed before expanding the rules.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 50 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 87 tests passed.
- `python -B scripts\score_route.py --format model-audit-json`: validation passed; `false_positive_marker_count=2`, `false_positive_pattern_count=4`, `distribution_warning_count=0`.
- `python -B scripts\score_route.py --format model-audit`: Markdown audit includes false-positive marker and suffix-pattern counts.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool`: parsed all 16 JSON files under `assets/` and `examples/`.
- CLI smoke matrix passed 11 commands covering JSON, Markdown, audit, audit-json, compact audit, validate-only, Chinese reroute output, model-audit, and model-audit-json.
- Residual scan for template markers, placeholder APIs, example domains, lorem ipsum, and bytecode cache names: clean after excluding changelog prose.
- `scripts/score_route.py` remains ASCII-only.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still regex and marker based.
- False-positive filters need real-world corpus examples before broader expansion.
- The audit reports counts but not the exact false-positive regex list.

### Next priorities

- Add fixture-backed suffix filters only when concrete false positives appear.
- Consider exposing false-positive marker keys in model health if maintainers need deeper audit output.
- Continue strengthening route-model data integrity before adding new roles.

## 2026-06-09 Autonomous Engineering Pass 55

### What was wrong

- Boundary-aware English marker matching fixed substring cases such as `late` inside `latest`, but some phrase-level false positives remained.
- `no time was wasted` could still match the `no time` pressure marker even though it means the opposite of being time-constrained.
- `behind the scenes` could still match the `behind` marker even though it is an idiom unrelated to falling behind.

### Why it mattered

- Progress updates directly trigger route-correction warnings and pruning.
- False reroute warnings from common idioms make the skill less trustworthy.
- These cases are best handled by narrow context filters so true positives such as `no time left` and `fell behind the schedule` continue to work.

### What changed

- Added `PROGRESS_FALSE_POSITIVE_SUFFIX_PATTERNS` for targeted suffix contexts.
- Added `progress_marker_has_false_positive_context()` and integrated it into `has_progress_marker()`.
- Added regression coverage for `no time was wasted` and `behind the scenes` false positives.
- Added positive controls for `no time left` and `fell behind the schedule`.
- Updated README with the new false-positive context behavior.

### Expected impact

- Long progress narratives that use common idioms are less likely to trigger unnecessary rerouting.
- Time-pressure and behind signals still fire for nearby true-positive wording.
- The false-positive filtering remains narrow and auditable.

### Risks

- The context filter is intentionally small; other idioms may still require future fixtures.
- False-positive suffix rules are code-level heuristics rather than full semantic parsing.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 50 score-route tests passed.
- Targeted CLI smoke passed for `--validate-only` and `--format model-audit-json`.
- `python -B -m unittest discover -s tests -v`: 87 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all 10 maintained JSON contracts and examples in the verification matrix.
- CLI smoke matrix passed 11 commands, including model audit, structured model audit, localized reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker and regex matching rather than semantic classification.
- False-positive handling is fixture-driven and incomplete by design.
- More real long progress-update examples are needed.

### Next priorities

- Add additional false-positive fixtures only when concrete inputs show misses.
- Consider moving false-positive context patterns into `progress_signal_model.json` if the list grows.
- Keep positive controls beside every false-positive rule to prevent over-filtering.

## 2026-06-09 Autonomous Engineering Pass 54

### What was wrong

- Marker group examples were present and loader-validated, but they were not executed against the runtime signal detector.
- A group example could theoretically remain shape-valid while runtime boundary or negation logic changed and stopped producing the intended signal.
- Negation-prefix examples needed explicit protection that they suppress false behind/CUDA signals.

### Why it mattered

- Progress signal examples should be regression fixtures, not only documentation.
- The runtime matcher includes boundary and negation behavior that simple "example contains marker" validation cannot fully prove.
- Executable examples give maintainers immediate feedback when changing progress markers, examples, or matcher logic.

### What changed

- Added `test_progress_signal_group_examples_match_runtime_signals`.
- The test loads `assets/progress_signal_model.json`, iterates every marker-group example, and runs it through `progress_update_signals()`.
- `behind_markers` examples must produce `behind: true` and `cuda_detour: false`.
- `cuda_markers` examples must produce `cuda_detour: true` and `behind: false`.
- `chinese_negation_prefixes` examples must produce neither behind nor CUDA detour.
- Updated README and SKILL.md to state marker group examples are executable signal fixtures.

### Expected impact

- Marker-group examples now protect actual runtime behavior.
- Future matcher changes that break group examples should fail tests immediately.
- The progress-signal model has stronger review value without increasing runtime complexity.

### Risks

- The fixture contract is intentionally group-level, not per-marker.
- Examples are positive/suppression fixtures, not a complete false-positive/false-negative corpus.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 49 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 86 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all 10 maintained JSON contracts and examples in the verification matrix.
- CLI smoke matrix passed 11 commands, including model audit, structured model audit, localized reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker and regex matching rather than semantic classification.
- Group examples do not cover every individual marker.
- Real-world long progress-update false-positive/false-negative examples are still needed.

### Next priorities

- Add negative fixtures derived from real user progress updates.
- Consider per-marker rationale only if marker growth makes group examples insufficient.
- Keep marker examples short and executable when future groups are added.

## 2026-06-09 Autonomous Engineering Pass 53

### What was wrong

- `marker_groups` classified progress markers by field, language, and intent, but did not preserve example trigger contexts.
- Reviewers had to infer why a group existed from the marker list alone.
- The loader could verify marker/group alignment, but not whether group examples drifted away from the markers they are supposed to explain.

### Why it mattered

- Progress signal detection is still marker based, so each marker family needs a concrete review anchor.
- Example contexts make future marker changes easier to judge and reduce speculative phrase additions.
- A group example that no longer contains a group marker is a strong sign that documentation and runtime behavior have diverged.

### What changed

- Added one `examples` entry to every `marker_groups` item in `assets/progress_signal_model.json`.
- Updated `assets/progress_signal_model_schema.json` so group examples are required.
- Extended `validate_progress_signal_model()` to reject missing examples, empty examples, and examples that do not contain any marker from their group.
- Added `marker_example_count` to `progress_signal_health` and `model-audit` Markdown.
- Updated `assets/model_health_schema.json`.
- Added repository contract tests for missing examples and example/marker drift.
- Updated README and SKILL.md maintenance notes.

### Expected impact

- Maintainers can inspect both the marker list and representative trigger context for each language/intent group.
- Bad progress-signal documentation edits fail fast in loader validation.
- `model-audit-json` now reports example coverage through `marker_example_count`.

### Risks

- Examples are intentionally minimal and are not a replacement for full false-positive/false-negative fixtures.
- Each future marker group edit must maintain both grouped markers and at least one valid example.

### Test and verification evidence

- `python -B -m json.tool assets\progress_signal_model.json`: parsed successfully.
- `python -B -m json.tool assets\progress_signal_model_schema.json`: parsed successfully.
- `python -B -m json.tool assets\model_health_schema.json`: parsed successfully.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 48 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 85 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all 10 maintained JSON contracts and examples in the verification matrix.
- CLI smoke matrix passed 11 commands, including model audit, structured model audit, localized reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B scripts\score_route.py --format model-audit-json`: current model reports `marker_example_count: 7`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker and regex matching rather than semantic classification.
- Examples document intended trigger context but do not yet run as a separate positive/negative fixture matrix.
- Marker examples are one per group; they do not explain every individual marker.

### Next priorities

- Promote group examples into executable signal fixtures for positive and negated cases.
- Add false-positive examples when real user progress updates show misses.
- Consider per-marker rationale only if marker growth makes group examples insufficient.

## 2026-06-09 Autonomous Engineering Pass 52

### What was wrong

- `model-audit-json` exposed marker language and intent counts, but did not flag disproportionate marker-family growth.
- A future maintainer could add many phrases to one language or intent family and still see only raw counts.
- The schema had no structured contract for distribution warnings.

### Why it mattered

- Progress-signal detection is marker based, so skewed marker growth can increase false positives in one language or one signal family.
- Reviewers need a direct warning when one language or intent dominates, not just a count table.
- Tooling consumers need structured warning fields instead of parsing Markdown.

### What changed

- Added distribution thresholds for progress marker language and intent families.
- Added `progress_distribution_warning_rows()` for advisory dominance warnings.
- Extended `progress_signal_health` with `distribution_warning_count` and `distribution_warnings`.
- Updated `model-audit` Markdown to display distribution warning counts and rows.
- Updated `assets/model_health_schema.json` with `progress_distribution_warning`.
- Added regression coverage proving the current model has zero distribution warnings and a synthetic drifted model triggers language and intent dominance warnings.
- Updated README and SKILL.md maintenance notes.

### Expected impact

- `model-audit-json` now warns when progress-signal marker growth becomes lopsided.
- Maintainers can keep marker expansion intentional across English/Chinese and across progress-status, time-pressure, compute-detour, and negation-prefix intent groups.
- Current production model remains clean with `distribution_warning_count: 0`.

### Risks

- Distribution thresholds are heuristic (`language >= 0.75`, `intent >= 0.70`) and may need tuning after real maintenance history accumulates.
- The warning is advisory and does not block loading; reviewers still need to decide whether dominance is justified.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 48 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 85 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all 10 maintained JSON contracts and examples in the verification matrix.
- CLI smoke matrix passed 11 commands, including model audit, structured model audit, localized reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B scripts\score_route.py --format model-audit-json`: current model reports `distribution_warning_count: 0`.
- `python -B -m json.tool assets\model_health_schema.json`: model-health schema parsed successfully.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker and regex matching rather than semantic classification.
- Distribution warnings are threshold based and do not measure actual false-positive rate.
- Marker examples per group are still not stored in the asset.

### Next priorities

- Add fixture-driven false-positive/false-negative progress updates when real examples are available.
- Consider marker-group example fields if future reviewers need stronger phrase justification.
- Tune distribution thresholds if real marker history shows legitimate dominance patterns.

## 2026-06-09 Autonomous Engineering Pass 51

### What was wrong

- English progress marker matching used plain substring search.
- Short markers such as `late` could match unrelated words such as `latest`, and `blocked` could match `unblocked`.
- `model-audit-json` reported marker-family coverage but did not identify short or contained markers that deserve manual review.

### Why it mattered

- Progress-update signals directly create route-correction and CUDA/GPU detour warnings.
- False positives in progress updates make the skill feel less reliable and can cause unnecessary rerouting.
- Maintainers need visibility into risky marker shapes before adding more phrases.

### What changed

- Added boundary-aware ASCII marker matching for progress-update detection.
- Added `progress_marker_indices()` so ASCII markers require alphanumeric boundaries while Chinese markers still use substring matching.
- Added `progress_marker_risk_rows()` for short ASCII single-token markers and markers contained by longer markers.
- Extended `progress_signal_health` with `marker_risk_count` and `marker_risks`.
- Updated `model-audit` Markdown and `assets/model_health_schema.json` for marker risks.
- Added regression coverage proving `latest` and `unblocked` do not trigger behind signals, while `late` and `gpu-based` still match.
- Updated README and SKILL.md maintenance notes.

### Expected impact

- Fewer false route-correction warnings from incidental English substrings.
- Maintainers can audit marker risks through `model-audit` and `model-audit-json` before changing the progress-signal model.
- Structured integrations can inspect `marker_risks` without parsing Markdown.

### Risks

- Boundary-aware ASCII matching may stop matching intentionally concatenated English text such as `verylate`; this is acceptable because such text is ambiguous and should be added explicitly if real examples justify it.
- Marker risks are advisory, not load failures, so maintainers still need judgment when accepting short markers.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 47 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 84 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all 10 maintained JSON contracts and examples in the verification matrix.
- CLI smoke matrix passed 11 commands, including model audit, structured model audit, localized reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B scripts\score_route.py --format model-audit-json`: reported `marker_risk_count: 5`, including `late`, `cuda`, `gpu`, `behind`, and `out of time`.
- `python -B -m json.tool assets\model_health_schema.json`: model-health schema parsed successfully.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker and regex matching rather than semantic classification.
- Marker-risk rows flag shape-level risks, not empirical false-positive rates.
- Real-world long progress-update fixtures are still needed to tune risk thresholds.

### Next priorities

- Add distribution warnings if one marker language or intent family grows disproportionately.
- Add fixture-driven false-positive examples from real user updates when available.
- Consider storing marker examples per group if future reviewers need stronger justification for each phrase.

## 2026-06-09 Autonomous Engineering Pass 50

### What was wrong

- `assets/progress_signal_model.json` had flat marker arrays but no maintained grouping by language or intent.
- `model-audit` exposed marker counts, but it could not show whether coverage was balanced across English/Chinese phrases or whether time-pressure, progress-status, CUDA/GPU detour, and negation-prefix families were represented intentionally.
- Loader validation could reject duplicate flat markers, but could not detect drift between human-maintained marker families and runtime marker arrays because those families did not exist.

### Why it mattered

- Progress-update detection is still marker based, so marker quality and grouping are part of the model contract.
- Without language/intent grouping, future additions could make the marker list harder to audit and increase false-positive risk.
- Maintainability improves when the asset records why a marker exists, not only that it exists.

### What changed

- Added `marker_groups` to `assets/progress_signal_model.json`, classifying progress markers by field, language, and intent.
- Updated `assets/progress_signal_model_schema.json` with a `marker_group` definition and required `marker_groups`.
- Extended `validate_progress_signal_model()` to reject invalid group fields, languages, intents, duplicate groups, duplicate grouped markers, uppercase grouped markers, and any group drift from the runtime marker arrays.
- Extended `progress_signal_health` with `marker_group_count`, `marker_language_counts`, `marker_intent_counts`, and `marker_field_counts`.
- Updated `model-audit` Markdown to display marker group, language, and intent summaries.
- Added regression tests for schema shape, group drift rejection, invalid group language rejection, JSON health counts, and Markdown audit summaries.
- Updated README and SKILL.md maintenance notes.

### Expected impact

- Maintainers can audit progress-signal coverage as structured model data instead of manually scanning one long list.
- Any future marker addition must keep runtime arrays and grouped maintenance metadata aligned.
- `model-audit-json` now gives integrations enough summary data to monitor marker-family drift.

### Risks

- `marker_groups` duplicates marker strings already present in runtime arrays. Loader validation now protects consistency, but edits must update both surfaces.
- The grouping improves auditability but does not replace semantic parsing of long free-form progress narratives.

### Test and verification evidence

- `python -B -m json.tool assets\progress_signal_model.json`: parsed successfully.
- `python -B -m json.tool assets\progress_signal_model_schema.json`: parsed successfully.
- `python -B -m json.tool assets\model_health_schema.json`: parsed successfully.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 46 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 83 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all 10 maintained JSON contracts and examples in the verification matrix.
- CLI smoke matrix passed 11 commands, including model audit, structured model audit, localized reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B scripts\score_route.py --format model-audit-json`: reported `marker_group_count: 7`, `marker_language_counts: {"en": 22, "zh": 28}`, and `marker_intent_counts: {"compute_detour": 3, "negation_prefix": 6, "progress_status": 34, "time_pressure": 7}`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker and regex matching rather than semantic classification.
- Marker groups summarize coverage, but they do not score marker ambiguity or overlap.
- Full JSON Schema runtime validation remains deferred to lightweight schema-subset tests.

### Next priorities

- Add ambiguity checks for progress markers that are likely to match unrelated prose.
- Add real-world long-progress-update fixtures when examples become available.
- Consider a richer model-audit warning if one marker family grows disproportionately.

## 2026-06-09 Autonomous Engineering Pass 49

### What was wrong

- `model-audit` and `model-audit-json` reported route-model health but did not expose `assets/progress_signal_model.json` health.
- The progress-signal model had loader validation and contract tests, but maintainers using the model-audit command could miss marker-count drift or regex health.
- `assets/model_health_schema.json` still described only the route-model portion of the health payload.

### Why it mattered

- Progress-update detection now affects route-correction warnings, CUDA/GPU detour warnings, and validate-only warning codes.
- A model health command that omits one maintained model surface can give a false sense that all deterministic routing configuration has been checked.
- Tooling consumers of `model-audit-json` need one structured health payload instead of separate ad hoc checks.

### What changed

- Added `progress_signal_health_payload()` to `scripts/score_route.py`.
- Extended `route_model_health_payload()` with `progress_signal_health`.
- Extended the Markdown `model-audit` report with a `Progress Signal Model` section.
- Updated `assets/model_health_schema.json` to require and validate the new progress-signal health object.
- Updated score-route tests to assert progress-signal model health in Markdown, JSON, schema-subset validation, and asset-count consistency.
- Updated repository contract tests and maintenance docs.

### Expected impact

- `python scripts/score_route.py --format model-audit-json` now reports both route-model health and progress-signal model health in one contract.
- Maintainers can see progress marker counts, negation-pattern presence, schema version, and validation status without reading the asset manually.
- The model health schema now blocks accidental extra fields and missing progress-signal health fields.

### Risks

- The model health schema remains version `1` for an additive payload expansion. Integrations that enforced `additionalProperties: false` against the previous schema must update to the bundled schema.
- The progress health object reports counts and validation status, not the full marker lists. Deep marker review still requires opening `assets/progress_signal_model.json`.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 46 score-route tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -v`: 83 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed 10 maintained JSON files, including `assets/model_health_schema.json` and `assets/progress_signal_model.json`.
- CLI smoke matrix passed 11 commands, including `model-audit`, `model-audit-json`, localized Chinese reroute output, compact audit output, and validate-only progress updates.
- Residual scan for template markers, placeholder APIs, example scripts, and bytecode cache names: clean after excluding changelog prose.
- No `__pycache__` directories were present after verification.
- `python -B scripts\score_route.py --format model-audit-json` now reports `progress_signal_health.validation_status: pass`, `behind_marker_count: 41`, `cuda_marker_count: 3`, and `chinese_negation_prefix_count: 6`.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still marker and regex based rather than semantic parsing.
- `model-audit` reports progress-signal model health summary only; it does not inspect marker family quality or duplicated semantic intent.
- Full JSON Schema runtime validation is still deferred to lightweight schema-subset tests.

### Next priorities

- Add representative false-positive/false-negative fixtures as real user progress updates appear.
- Consider a richer progress-signal audit that groups markers by language and intent.
- Add a runtime JSON Schema dependency only if the project starts needing full draft-2020-12 validation.

## 2026-06-09 Autonomous Engineering Pass 48

### What was wrong

- Progress-update phrase families and negation patterns had grown into a dense block of Python constants.
- Adding a new progress marker required editing executable code instead of a data asset.
- There was no standalone schema or loader validation for progress-signal configuration, so duplicate markers, uppercase markers, or invalid regex patterns could slip in during maintenance.

### Why it mattered

- Progress signal detection is now a maintained model surface, not a one-off helper.
- Keeping marker families in code raises the risk of accidental syntax mistakes and makes localized signal updates harder to review.
- A route-correction signal model should have the same kind of data contract protection as the route model.

### What changed

- Added `assets/progress_signal_model.json` for behind markers, CUDA/GPU markers, English negation regex, Chinese negation prefixes, and Chinese negation regex.
- Added `assets/progress_signal_model_schema.json`.
- Added `validate_progress_signal_model()` and `load_progress_signal_model()` to `scripts/score_route.py`.
- Updated runtime constants to load progress markers and negation patterns from the new asset.
- Added repository contract tests for required files, schema shape, schema-subset validation, duplicate marker rejection, uppercase marker rejection, and invalid regex rejection.
- Updated README and SKILL.md bundled-resource documentation.

### Expected impact

- Future progress-signal updates can be reviewed as data changes.
- Bad progress-signal configuration should fail fast at load time and in tests.
- The deterministic scorer remains portable because `scripts/score_route.py` stays ASCII-only while localized markers live in a JSON asset.

### Risks

- `progress_signal_model.json` is loaded at import time, so invalid edits fail CLI startup. This is intentional, but it means configuration changes must be validated before packaging.
- The new schema enforces shape, while runtime validation enforces duplicates, lowercase markers, and regex validity.

### Test and verification evidence

- `python -B -m unittest discover -s tests -v`: 83 tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 31 repository contract tests passed.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 46 score-route tests passed.
- `python -B -m json.tool assets\progress_signal_model.json`: progress signal model parsed successfully.
- `python -B -m json.tool assets\progress_signal_model_schema.json`: progress signal schema parsed successfully.
- ASCII portability check for `scripts/score_route.py`: passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, placeholder APIs, example scripts, and bytecode cache names: no matches after excluding changelog prose.
- No bytecode cache directories were present after verification.
- File count increased from 44 to 46 because two progress-signal model assets were added.
- Refreshed `outputs/skillgap-navigator.zip` for this pass.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation remains marker and regex based rather than full semantic parsing.
- The progress signal model is separate from route-model health output; maintainers inspect it through repository contract tests for now.
- Full JSON Schema runtime validation remains deferred.

### Next priorities

- Consider adding a model-audit section for progress signal model health if this asset continues to grow.
- Add longer-clause mixed-signal examples if real user inputs show misses.

## 2026-06-09 Autonomous Engineering Pass 47

### What was wrong

- The negation-aware progress parser handled simple negation, but mixed sentences were still under-tested.
- Chinese CUDA/GPU negation with a verb between the negation word and marker, such as "did not use GPU" in Chinese, could still be interpreted as a CUDA/GPU detour.
- There was no regression test proving that a negated signal and a real positive signal in the same update are separated correctly.

### Why it mattered

- Students often report progress in compound sentences: "I did not do CUDA, but I fell behind" or "I am not behind, but GPU tutorials consumed this week."
- A reroute engine must preserve the real positive signal while ignoring the negated one.
- False CUDA/GPU detour warnings are especially confusing when the user explicitly says they did not take that detour.

### What changed

- Added `PROGRESS_CHINESE_NEGATION_PREFIX_PATTERN` to catch Chinese negation followed by short verb/particle text before a progress marker.
- Updated `progress_marker_is_negated()` to use both exact Chinese negation suffixes and the new short-window pattern.
- Added `test_progress_update_mixed_negation_and_positive_signals`.
- The new test covers English and Chinese cases where a negated signal appears next to a real behind/CUDA/time-pressure signal.

### Expected impact

- Mixed progress updates are less likely to produce contradictory reroute or CUDA/GPU warnings.
- Chinese "did not use GPU" style phrasing is handled more accurately.
- Validate-only warning codes stay better aligned with the intended route-correction interpretation.

### Risks

- The Chinese negation window is still heuristic and may need tuning if examples include longer clauses between negation and marker.
- Very dense compound sentences can still require semantic judgment outside the deterministic baseline.

### Test and verification evidence

- `python -B -m unittest discover -s tests -v`: 80 tests passed.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 46 score-route tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.
- `test_progress_update_mixed_negation_and_positive_signals`: passed for five mixed English/Chinese cases.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, placeholder APIs, example scripts, and bytecode cache names: no matches after excluding changelog prose.
- No bytecode cache directories were present after verification.
- Refreshed `outputs/skillgap-navigator.zip` for this pass.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update phrase and negation families are still embedded in Python constants.
- Full semantic parsing remains outside the deterministic scorer.
- Full JSON Schema runtime validation remains deferred.

### Next priorities

- Consider extracting progress-update phrase and negation families into a data file if the lists keep growing.
- Add longer-clause mixed-signal examples if real user inputs show misses.

## 2026-06-09 Autonomous Engineering Pass 46

### What was wrong

- Progress-update marker matching treated explicit negations as positive reroute signals.
- Examples such as `not behind`, `not stuck`, `did not use CUDA`, and `no GPU detour` could incorrectly trigger route correction or CUDA/GPU detour warnings.
- The input contract did not tell maintainers that negated progress statements should stay on the normal planning path.

### Why it mattered

- False reroutes can tell a student to freeze scope or cut work even when they are explicitly reporting that progress is on schedule.
- False CUDA/GPU detour warnings can contradict a student who says they avoided the detour.
- Route correction is intentionally conservative, but explicit negation is strong evidence and should be honored.

### What changed

- Added `PROGRESS_NEGATION_PREFIX_PATTERN` for English negation prefixes near a marker.
- Added `PROGRESS_CHINESE_NEGATION_PREFIXES` for localized negation before progress markers.
- Added `progress_marker_is_negated()` and `has_progress_marker()` so behind and CUDA/GPU detection ignore negated marker occurrences.
- Updated `progress_update_signals()` to use the negation-aware helper.
- Added `test_progress_update_negation_does_not_trigger_false_reroute`.
- Updated `references/input_contract.md` to document that explicit negation should not trigger route correction.

### Expected impact

- Progress updates that clearly say the student is not behind, not blocked, or not using CUDA/GPU detours stay on the normal adjustment path.
- Validate-only warning codes and route-generation correction behavior remain aligned for negated progress updates.
- The marker matcher has better precision without losing the positive `not enough time` reroute signal.

### Risks

- Negation detection is still window-based and can miss complex sentence structure.
- Broad negation windows may hide a real marker if a sentence mixes negated and positive signals unusually close together.

### Test and verification evidence

- `python -B -m unittest discover -s tests -v`: 79 tests passed.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 45 score-route tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.
- `test_progress_update_negation_does_not_trigger_false_reroute`: passed for six negated English and Chinese progress-update cases.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, placeholder APIs, example scripts, and bytecode cache names: no matches after excluding changelog prose.
- No bytecode cache directories were present after verification.
- Refreshed `outputs/skillgap-navigator.zip` for this pass.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation remains deterministic marker matching rather than full semantic parsing.
- Negation handling is prefix/window based; it is not a grammar parser.
- Full JSON Schema runtime validation remains deferred.

### Next priorities

- Consider extracting progress-update phrase and negation families into data if the lists keep growing.
- Add mixed negation/positive-signal tests if real examples show ambiguity.

## 2026-06-09 Autonomous Engineering Pass 45

### What was wrong

- Documentation said not-enough-time progress updates should trigger route correction, but the deterministic marker list did not include `not enough time`, `out of time`, or related phrases.
- Common unfinished-work phrases such as `incomplete`, `overdue`, `did not finish`, and `cannot finish` were not covered as progress-update reroute triggers.
- Chinese time-pressure and cannot-finish phrases were not directly represented in the progress-update marker list.

### Why it mattered

- A student saying they are out of time or their project is incomplete is functionally behind schedule, even if they do not use the exact word `behind`.
- Silent fallback to a normal plan is risky because route correction must cut scope rather than compress everything.
- The skill already documents English and Chinese not-enough-time support, so the deterministic baseline should honor that contract.

### What changed

- Expanded `PROGRESS_BEHIND_MARKERS` with additional English reroute signals: incomplete, did-not-finish variants, cannot-finish variants, overdue, slipping/slipped, not-enough-time, out-of-time, running-out-of-time, and no-time.
- Expanded Chinese reroute markers with additional time-pressure, cannot-finish, overdue, and no-time variants while keeping `scripts/score_route.py` ASCII-only through Unicode escapes.
- Added `test_progress_update_phrase_matrix_matches_route_and_validation`.
- The new matrix covers CUDA-only, not-enough-time, incomplete/overdue, mixed CUDA-plus-behind, and Chinese time-pressure updates.
- The matrix verifies both route-generation `route_correction` and validate-only `progress_update_signals`/warning-code behavior.

### Expected impact

- More realistic student progress updates now trigger rerouting without requiring exact wording.
- Validate-only and route-generation paths remain synchronized for the newly covered phrase families.
- The deterministic scorer better matches the documented input contract for not-enough-time and unfinished-work updates.

### Risks

- Marker-based parsing can still produce false positives when a phrase appears in a negated or hypothetical sentence.
- Broader phrase coverage improves recall but does not replace full semantic parsing.

### Test and verification evidence

- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 44 score-route tests passed.
- `python -B -m unittest discover -s tests -v`: 78 tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.
- `test_progress_update_phrase_matrix_matches_route_and_validation`: passed for five phrase families.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, placeholder APIs, example scripts, and bytecode cache names: no matches after excluding changelog prose.
- No bytecode cache directories were present after verification.
- Refreshed `outputs/skillgap-navigator.zip` for this pass.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Progress-update interpretation is still deterministic marker matching rather than semantic classification.
- The phrase matrix covers representative cases, not a full natural-language corpus.
- Full JSON Schema runtime validation remains deferred.

### Next priorities

- Add negation-aware progress-update tests if false positives become visible.
- Consider extracting progress-update phrase families into a data file if the list continues growing.

## 2026-06-09 Autonomous Engineering Pass 44

### What was wrong

- Route-correction behavior was covered by snapshots and direct fixture tests, but not as a cross-output contract.
- A future change could make `--format json`, full `audit-json`, compact `audit-json`, and `--validate-only` disagree about whether a profile is behind schedule.
- CUDA/GPU detour warnings could also drift from the actual route-correction cut list without a single test catching the integration-level mismatch.

### Why it mattered

- Integrations may call `--validate-only` to decide whether to reroute, then call compact `audit-json` or full JSON to render the actual plan.
- If those payloads disagree, downstream tools can show contradictory advice: for example, warning that reroute is needed while the structured route says normal planning is fine.
- Route correction is a high-risk product path because it tells the student what to stop doing.

### What changed

- Added `CHINESE_REROUTE_EXAMPLE` to the score-route test fixture constants.
- Added `run_validate_file()` so tests can compare validate-only output with route-generation output for the same fixture.
- Added `test_route_correction_is_consistent_across_structured_outputs`.
- The new test covers the normal weak-AI profile, the English fall-behind template, and the Chinese reroute fixture.
- The test asserts that full JSON, full audit JSON, compact audit JSON, and validate-only agree on route-correction status, keep list, CUDA pruning, warning codes, and next-7-days action mode.

### Expected impact

- Structured reroute drift across CLI modes should fail tests earlier.
- Localized reroute behavior now has an additional integration-level consistency guard, not only a snapshot.
- Future route-correction edits must keep validate-only signals and rendered structured plans synchronized.

### Risks

- The test intentionally pins the current three-action `next_7_days` shape and first-action mode. Intentional action-plan restructuring requires test updates.
- The test covers representative normal, English reroute, and Chinese reroute fixtures; it does not exhaustively fuzz every progress-update phrase.

### Test and verification evidence

- `python -B -m unittest discover -s tests -v`: 77 tests passed.
- `python -B -m unittest discover -s tests -p test_score_route.py -v`: 43 score-route tests passed.
- `test_route_correction_is_consistent_across_structured_outputs`: passed across `weak-ai-student.json`, `progress_update_template.json`, and `chinese-reroute-student.json`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, placeholder APIs, example scripts, and bytecode cache names: no matches after excluding changelog prose.
- No bytecode cache directories were present after verification.
- Refreshed `outputs/skillgap-navigator.zip` for this pass.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Full semantic parsing of long progress narratives remains marker-based.
- Schema validation still uses the bundled subset helper rather than a full JSON Schema runtime.
- Model-level route correction is still deterministic and fixture-driven; broader fuzz coverage could catch more natural-language edge cases.

### Next priorities

- Add a small progress-update phrase matrix for CUDA-only, behind-only, and mixed signals across route generation and validate-only.
- Consider a dependency-free consistency helper if more output modes start sharing route-correction fields.

## 2026-06-09 Autonomous Engineering Pass 43

### What was wrong

- Validation codes were implemented and schema-protected, but there was no compact reference table for integration authors.
- README and SKILL.md mentioned stable validation codes without pointing to a complete list of current code shapes and concrete code values.
- There was no regression check proving that the validation-code reference stayed synchronized with runtime-generated code families.

### Why it mattered

- Integrations need to know whether a code is an error, missing context warning, profile risk, or reroute signal without reading Python internals.
- Without a checked reference, future changes could add or rename codes while leaving stale documentation behind.
- Stable code fields only become useful when their operational meaning and compatibility rules are explicit.

### What changed

- Added `references/validation_codes.md` with error-code shapes, warning-code shapes, current required/recommended field examples, profile-flag codes, progress-update codes, and compatibility rules.
- Linked `references/validation_codes.md` from README and SKILL.md.
- Added the file to repository structure documentation and required-file contract checks.
- Added `test_validation_code_reference_covers_runtime_codes`, which derives validation codes from runtime helpers and schema profile-flag enums, then verifies every current code is documented.

### Expected impact

- Integration authors can consume `error_codes` and `warning_codes` without parsing display text or reading implementation code.
- Future code/schema/documentation drift should be caught by tests.
- The validation-code contract is now discoverable through progressive disclosure instead of bloating SKILL.md.

### Risks

- The reference intentionally lists current examples rather than every possible future field. New required or recommended fields must update the reference and tests together.
- The code table is still manual documentation; tests ensure coverage but do not generate the table automatically.

### Test and verification evidence

- `python -B -m unittest discover -s tests -v`: 76 tests passed.
- `python -B -m unittest discover -s tests -p test_repository_contract.py -v`: 28 repository contract tests passed.
- `test_validation_code_reference_covers_runtime_codes`: passed and verifies runtime-derived validation codes are present in `references/validation_codes.md`.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, placeholder APIs, example scripts, and bytecode cache names: no matches after excluding changelog prose.
- Refreshed `outputs/skillgap-navigator.zip`; packaged artifact size after this pass is 104,646 bytes.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- Full semantic parsing of long progress narratives remains marker-based.
- Validation schema checks still use the bundled subset helper rather than a full JSON Schema runtime.
- Audit output consistency checks can still be expanded beyond the current count/detail assertions.

### Next priorities

- Add a compact cross-field consistency test for route-correction summary fields.
- Consider dependency-free generated documentation for validation codes if the code taxonomy grows.

## 2026-06-09 Autonomous Engineering Pass 42

### What was wrong

- Validation `errors` and `warnings` were still the only convenient integration signals, so downstream tools had to match English text to detect missing fields, invalid fields, profile flags, or progress-update reroutes.
- `assets/validation_schema.json` described the validation payload but did not enforce stable machine-readable code fields.
- README, SKILL.md, and the input contract did not document a stable validation-code interface.

### Why it mattered

- Warning and error text is display copy. It can change for clarity, localization, or tone, and integrations should not break when that happens.
- Route-correction decisions such as `progress_update:route_correction` and `progress_update:cuda_detour` need stable identifiers for automation.
- The skill already supports localized input, so relying on English warning text was the wrong boundary for tooling.

### What changed

- Added `error_codes` and `warning_codes` to `--validate-only` output.
- Bumped `validation_schema_version` to 2.
- Added validation-code patterns to `assets/validation_schema.json`.
- Added helper functions that derive code fields from `input_contract`, `profile_flags`, and `progress_update_signals`.
- Updated tests to assert schema version 2, required code fields, progress warning codes, cross-field consistency, and schema rejection of malformed warning codes.
- Updated README, SKILL.md, and `references/input_contract.md` to tell integrations to consume stable codes instead of matching display text.

### Expected impact

- Integrations can make validation and reroute decisions without parsing English sentences.
- Future changes to human-readable warning copy are less likely to break external consumers.
- Schema and tests now protect the validation-code contract.

### Risks

- Clients pinned to validation schema version 1 need to tolerate the new additive fields or update to schema version 2.
- Error and warning code taxonomies are intentionally compact; adding new validation categories later requires coordinated schema and test updates.

### Test and verification evidence

- `python -B -m unittest discover -s tests -v`: 75 tests passed.
- `python -B "<skill-creator>/scripts/quick_validate.py" "<skill-folder>"`: Skill is valid.
- `python -B -m json.tool` parsed all maintained JSON contracts and the localized Chinese reroute example.
- CLI smoke matrix passed for markdown, audit, compact audit, audit-json, compact audit-json, model-audit, model-audit-json, and validate-only commands.
- Residual cleanup scan for template markers, mojibake sentinels, and bytecode cache names: no matches.
- `python -B -m project_guardian . --history-dir reports/history --format progress`: unavailable in this environment (`No module named project_guardian`).

### Remaining weaknesses

- The deterministic scorer still uses marker-based progress-update detection rather than full semantic parsing of long status narratives.
- Validation schema checks are covered by the local schema-subset helper, not a full JSON Schema runtime dependency.
- The code taxonomy is stable but not yet described in a separate reference table.

### Next priorities

- Add a compact validation-code reference table if integrations expand beyond the bundled tests.
- Continue adding cross-field consistency tests for audit and route-correction summaries.
- Consider optional full JSON Schema validation if dependency policy allows.

## 2026-06-09 Autonomous Engineering Pass 41

### What was wrong

- Validation `errors` and `warnings` were generated inline, so their relationship to `input_contract`, `profile_flags`, and `progress_update_signals` was not directly protected.
- Prior tests covered progress warning consistency, but not missing-required errors, invalid-field errors, missing-recommended warnings, and profile-flag warnings as one cross-field contract.
- Inline list construction made future edits more likely to update one field without updating its derived message list.

### Why it mattered

- Integrations often consume `errors` and `warnings` directly instead of recomputing from structured fields.
- If `input_contract.invalid_fields` says a field is invalid but `errors` omits it, users may receive a falsely valid-looking preflight result.
- If profile flags or missing recommended fields drift from warnings, the validation output becomes harder to trust and debug.

### What changed

- Added `validation_errors()` to derive validation error messages from `input_contract`.
- Added `validation_warnings()` to derive validation warnings from `input_contract`, `profile_flags`, and `progress_update_signals`.
- Updated `validate_profile()` to use those helpers.
- Added `test_validate_only_contract_fields_match_errors_and_warnings`.
- The new test covers complete, thin, invalid, and progress-update profiles.

### Expected impact

- Validation output has stronger cross-field consistency guarantees.
- Future changes that add missing required fields, invalid fields, recommended fields, profile flags, or progress signals without matching messages should fail tests.
- The validation code is easier to maintain because message construction has named helpers.

### Risks

- Exact warning and error ordering is now tested more explicitly. Intentional output-order changes require deliberate test updates.
- The test enforces current message strings, not a future warning-code interface.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_score_route.py -v`: 41 score-route tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Validation still emits human-readable warning strings rather than stable warning codes.
- Full semantic parsing of long progress narratives remains outside the deterministic scorer.
- Full dependency-backed JSON Schema validation remains deferred.

### Next priorities

- Consider adding warning codes if downstream integrations start matching warning text.
- Continue adding cross-field consistency tests for other structured outputs, especially audit counts and route-correction summaries.
- Keep validation schema, validation helpers, and tests synchronized when adding new flags or warnings.

## 2026-06-09 Autonomous Engineering Pass 40

### What was wrong

- `progress_update_signals` and validation warnings were both present, but their semantic consistency was only indirectly covered by one localized positive test.
- There was no negative coverage proving that progress warnings stay absent when their matching signal is false.
- `validate_profile()` recalculated `profile_flags()` twice and embedded progress warning strings inline.

### Why it mattered

- Integrations may use validation warnings to decide whether to run normal route generation, reroute, or tell the user to cut CUDA/GPU detours.
- A false positive warning can trigger unnecessary rerouting; a false negative can hide a slipped route.
- Inline strings and repeated calculations make future edits more likely to drift.

### What changed

- Added `PROGRESS_ROUTE_CORRECTION_WARNING` and `PROGRESS_CUDA_DETOUR_WARNING` constants.
- Updated `validate_profile()` to reuse one `profile_flags()` result and the progress warning constants.
- Added `test_validate_only_progress_signal_warnings_are_consistent`.
- The new test covers four validation scenarios: no progress update, behind-only, CUDA/GPU detour-only, and Chinese behind-plus-GPU detour.

### Expected impact

- Validation warning behavior is now directly tied to progress signal flags.
- Future changes that emit reroute or CUDA/GPU warnings without the matching signal, or omit them when the signal is true, should fail tests.
- Validation code is slightly easier to maintain because repeated flag computation and inline warning strings were reduced.

### Risks

- Warning text is now more explicitly tested. Intentional wording changes require updating the constants and tests together.
- The test still verifies marker-based signals, not full natural-language semantics.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_score_route.py -v`: 40 score-route tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Full semantic interpretation of progress narratives remains outside the deterministic scorer.
- Validation schema checks shape but not every cross-field invariant beyond the new warning/signal test.
- Full dependency-backed JSON Schema validation remains deferred.

### Next priorities

- Continue adding focused cross-field invariants where structured fields and warnings must agree.
- Keep warning strings versioned or documented if downstream integrations begin matching them exactly.
- Revisit dependency-backed schema validation only if the local subset validator stops covering practical contracts.

## 2026-06-09 Autonomous Engineering Pass 39

### What was wrong

- Chinese reroute behavior had compact audit coverage, but not user-facing Markdown snapshot coverage.
- A localized profile could keep correct structured fields while Markdown route text drifted in capacity, minimum path, warnings, or weekly adjustment strategy.
- Repository contract tests did not require the localized Markdown snapshot artifact.

### Why it mattered

- Markdown is the primary human-facing output of the skill.
- Localized reroute combines several fragile paths: Chinese role alias, Chinese list delimiters, Chinese timeline parsing, Chinese progress-update detection, route pruning, and user-facing warning text.
- Compact JSON snapshots protect integration fields, but they do not prove the final report still tells the user what to keep, cut, and do next.

### What changed

- Added `tests/snapshots/chinese-reroute-critical-lines.txt`.
- Added `examples/chinese-reroute-student.json` to the Markdown snapshot matrix.
- The snapshot now locks key localized reroute Markdown lines: 2-week capacity, timeline risk, first move, minimum path order, 6-week readiness mismatch, behind detection, keep/cut lists, and freeze-new-courses action.
- Updated repository contract tests so the new Markdown snapshot must remain packaged.
- Updated README project structure.

### Expected impact

- User-facing localized reroute output is now protected in addition to compact JSON output.
- Future changes that accidentally hide the short-timeline warning, reroute status, or keep/cut guidance should fail tests.
- Localized fixtures now cover both structured and Markdown delivery paths.

### Risks

- The Markdown snapshot checks critical lines rather than the full report; this keeps tests less brittle but does not catch every wording drift.
- The snapshot depends on current scoring and pruning behavior; intentional route-model changes may require a deliberate snapshot update.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_markdown_snapshot.py -v`: 3 Markdown snapshot tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Validation warning and progress-signal semantic consistency still lacks a dedicated direct test.
- Full payload-level Markdown snapshot is intentionally not used to avoid brittle formatting locks.
- Full dependency-backed JSON Schema validation remains deferred.

### Next priorities

- Add semantic consistency tests for `progress_update_signals` and validation warnings.
- Keep localized Markdown and compact snapshots synchronized when route-model scoring changes.
- Continue scanning for integration-facing fields that lack schema or snapshot protection.

## 2026-06-09 Autonomous Engineering Pass 38

### What was wrong

- Chinese reroute behavior was covered by direct score-route tests, but not by compact audit snapshot coverage.
- Structured compact integrations are likely to consume `route_correction`, `minimum_path`, `top_p1_checks`, `defer_checks`, and warning counts; those fields could drift for localized input without a snapshot failure.
- The repository contract did not require a localized reroute example or localized compact snapshot artifact.

### Why it mattered

- Chinese target role, timeline, list delimiters, and progress-update signals now all affect routing; the combined path needs end-to-end protection.
- A single direct test proves `behind=true`, but a snapshot protects the full compact payload summary that downstream tools are most likely to surface.
- Localized reroute should be treated as a first-class integration scenario, not only a parser edge case.

### What changed

- Added `examples/chinese-reroute-student.json` with Chinese role alias, Chinese-delimited fields, Chinese timeline, and Chinese progress update.
- Added `tests/snapshots/chinese-reroute-compact-audit-json-lines.txt`.
- Added the Chinese reroute example to the compact audit snapshot matrix.
- Added a direct compact-audit assertion for localized correction behavior, available weeks, capacity mismatch, and CUDA/deep-theory pruning.
- Updated repository contract tests so the new example and snapshot must remain packaged.
- Updated README project structure.

### Expected impact

- Localized reroute behavior now has structured-output regression coverage.
- Future changes to alias parsing, timeline parsing, progress detection, pruning, or compact audit formatting are more likely to fail tests when they break Chinese reroute behavior.
- The shipped skill has an inspectable localized reroute fixture for integrations.

### Risks

- The snapshot checks a compact summary rather than the full payload, so unrelated fields can still drift unless covered by schema tests.
- The example contains Chinese text and relies on UTF-8 file handling; PowerShell display may look garbled, but file-based tests verify behavior.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_compact_audit_json_snapshot.py -v`: 3 compact-audit snapshot tests passed.
- `python -m json.tool examples\chinese-reroute-student.json > $null`: localized example parsed successfully.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Markdown snapshot coverage still lacks a Chinese reroute fixture.
- Compact snapshot coverage summarizes key lines but not every compact audit field.
- Full dependency-backed JSON Schema validation remains deferred.

### Next priorities

- Add a Chinese Markdown snapshot if user-facing localized reroute output becomes a primary deliverable.
- Add semantic consistency tests for validation warnings and progress signals.
- Keep localized fixtures synchronized with schema and route-model changes.

## 2026-06-09 Autonomous Engineering Pass 37

### What was wrong

- `--validate-only` output had become useful for integrations, but it still lacked a machine-readable schema.
- The new `progress_update_signals` field was tested directly, but not protected by a reusable payload contract.
- Repository structure tests did not require a validation-output schema artifact, so future packaging could omit it unnoticed.

### Why it mattered

- Validation is an integration-facing workflow; callers need stable field names, types, and versioning.
- A malformed progress-signal shape can cause downstream tools to miss rerouting even when route generation still works.
- The project already has schemas for audit, compact audit, model health, profile input, and route model, so validation output was the remaining structured-output gap.

### What changed

- Added `validation_schema_version: 1` to `--validate-only` output.
- Added `assets/validation_schema.json` covering validity, role labels, input contract, profile flags, progress-update signals, capacity, errors, and warnings.
- Added repository contract coverage so `validation_schema.json` must exist and parse.
- Added schema-subset tests for valid, invalid, and progress-update validation payloads.
- Added a negative schema test for invalid `progress_update_signals.behind` type.
- Updated `README.md`, `SKILL.md`, and `references/input_contract.md`.

### Expected impact

- Tooling can validate preflight output before deciding whether to proceed, ask for missing data, or reroute.
- Validation output now has a versioned contract similar to audit and model-health JSON.
- Future changes to progress-signal structure should fail tests instead of silently changing integration behavior.

### Risks

- Adding `validation_schema_version` is an additive output change; strict clients should tolerate unknown fields or update to the new schema.
- The schema constrains known `profile_flags`; adding a new runtime flag will require updating the schema intentionally.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_score_route.py -v`: 39 score-route tests passed.
- `python -m unittest discover -s tests -p test_repository_contract.py -v`: 27 repository contract tests passed.
- `python -m json.tool assets\validation_schema.json > $null`: validation schema parsed successfully.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Full dependency-backed JSON Schema validation is still deferred; tests use the local schema subset validator.
- Compact audit and Markdown snapshots still do not include a Chinese reroute fixture.
- Validation schema currently covers shape, not semantic consistency between flags and warnings.

### Next priorities

- Add localized compact-audit or Markdown snapshot coverage for Chinese reroute inputs.
- Add semantic consistency tests for validation warnings and progress signals if integrations depend on those exact warning strings.
- Keep schema changes versioned and synchronized with tests.

## 2026-06-09 Autonomous Engineering Pass 36

### What was wrong

- `--validate-only` could accept a profile containing localized `timeline` and `progress_update` input, but it did not expose whether that progress text would trigger live route correction.
- Integrations using validation as a preflight step could see `valid: true` and still miss that the next action should be rerouting, not a normal plan.
- Progress-update marker logic lived directly in `route_correction()`, making it harder to reuse consistently.

### Why it mattered

- Validation is the cheapest integration gate before route generation; it should reveal high-impact routing signals, not only input shape.
- A profile can be structurally valid and still require urgent pruning if the user reports being behind or stuck.
- Shared signal parsing reduces drift between validation and analysis behavior.

### What changed

- Added `progress_update_signals()` returning `present`, `behind`, and `cuda_detour`.
- Updated `route_correction()` to use the shared progress signal helper.
- Added `progress_update_signals` to `--validate-only` output.
- Added validation warnings for likely route correction and CUDA/GPU detours.
- Added a regression test combining localized target role, Chinese timeline, and Chinese progress update in validation mode.
- Updated `SKILL.md`, `README.md`, and `references/input_contract.md`.

### Expected impact

- Integrations can now decide from validation output whether to call normal route generation or show a rerouting path.
- Localized timelines and progress updates are covered in both route generation and validation workflows.
- Progress signal behavior has one source of truth inside the deterministic scorer.

### Risks

- `progress_update_signals` is an additive validation output field; callers that assume an exact fixed payload may need to ignore unknown fields.
- The signal flags remain marker-based and do not replace full narrative interpretation.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_score_route.py -v`: 37 score-route tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Validation output still has no dedicated JSON schema contract.
- The compact audit and Markdown snapshots do not include a Chinese progress-update fixture.
- Marker coverage should continue expanding from concrete missed examples, not speculative phrase lists.

### Next priorities

- Add a machine-readable schema for `--validate-only` output.
- Add localized compact-audit snapshot coverage if downstream integrations depend on Chinese reroute examples.
- Keep checking validation output for fields that are useful to integrations but undocumented or untested.

## 2026-06-09 Autonomous Engineering Pass 35

### What was wrong

- `route_correction()` only detected English progress-update signals such as `behind`, `unfinished`, `stuck`, and `delayed`.
- Chinese status updates such as progress falling behind, unfinished work, blocked progress, delays, not enough time, or GPU detours could silently use the normal route instead of the reroute branch.
- The prior fall-behind snapshots covered English fixtures but did not prove localized route correction.

### Why it mattered

- A progress update is a live rerouting event; missing it produces the wrong next-7-days behavior.
- Chinese users may describe slipped progress in natural Chinese while still using English skill names like RAG or CUDA.
- The skill's localized input support already covered roles, lists, and timelines, so progress correction was the next high-impact silent-fallback risk.

### What changed

- Added `PROGRESS_BEHIND_MARKERS` with English and Chinese markers for falling behind, stuck/blocked progress, unfinished work, delay, and not-enough-time signals.
- Added `PROGRESS_CUDA_MARKERS` for CUDA/GPU/graphics-card detour detection.
- Updated `route_correction()` to use these marker constants.
- Added CLI-level regression coverage proving Chinese progress text triggers `behind=true`, CUDA pruning, and freeze-new-courses guidance.
- Updated `SKILL.md`, `README.md`, `references/input_contract.md`, `references/roi_model.md`, and `assets/profile_schema.json`.

### Expected impact

- Chinese progress updates now enter the same route-correction path as English fall-behind updates.
- Rerouting advice is less likely to keep low-ROI detours when the student reports slipped progress in Chinese.
- Future changes to progress parsing now have a direct regression test.

### Risks

- Marker-based detection is still heuristic and may miss idiomatic phrases not yet represented.
- CUDA/GPU detour detection intentionally maps graphics-card wording to CUDA pruning; this is appropriate for near-term AI internship routing but should be revisited if a future systems/GPU role is added.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_score_route.py -v`: 36 score-route tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Full semantic interpretation of long progress narratives is still outside the deterministic scorer.
- Localized progress snapshots cover CLI JSON behavior but not a separate Chinese Markdown snapshot.
- The marker list should be expanded only from concrete missed-input examples.

### Next priorities

- Add profile-validation coverage for localized timeline and progress examples.
- Consider a Chinese compact-audit snapshot if localized output becomes a primary integration path.
- Continue reducing silent fallback paths in profile normalization.

## 2026-06-09 Autonomous Engineering Pass 34

### What was wrong

- `parse_weeks()` handled English `day`, `week`, `month`, and urgent markers, but not Chinese timeline text.
- Chinese users could provide otherwise valid profiles such as `14天`, `三周`, `两个月`, or `尽快` and silently fall back to the default 8-week plan.
- Timeline parsing affects capacity, short-timeline flags, route pruning, warning messages, and weekly plan length, so this was a correctness issue rather than only localization polish.

### Why it mattered

- A fallback from `14天` to 8 weeks can materially overstate available capacity and produce an unrealistic route.
- A fallback from `两个月` happens to equal 8 weeks today, but only by coincidence; the parser should encode the rule explicitly.
- The skill already supports Chinese role aliases and Chinese-delimited list fields, so timeline behavior needed to match the same localized-input standard.

### What changed

- Added Chinese-aware timeline parsing while keeping `scripts/score_route.py` ASCII-only through Unicode escapes.
- Added support for Arabic digits and common Chinese numerals in timeline quantities.
- Added day/week/month/year normalization: days round up to weeks, months equal 4 weeks, years equal 52 weeks.
- Added Chinese urgent-short markers mapping to 4 weeks.
- Added CLI-level regression coverage for `14天`, `三周`, `两个月`, `1年`, and `尽快`.
- Updated `SKILL.md`, `README.md`, `references/input_contract.md`, `references/route_mechanics.md`, and `assets/profile_schema.json`.

### Expected impact

- Chinese timeline input now produces accurate capacity, warnings, and weekly plan length instead of silently defaulting to 8 weeks.
- Short Chinese deadlines now trigger `short_timeline` risk handling and route pruning pressure.
- English timeline behavior remains covered by existing tests.

### Risks

- Chinese numeral parsing is intentionally scoped to common 1-99 style expressions and does not attempt broad natural-language date understanding.
- Ambiguous phrases such as exact calendar dates still require upstream normalization before scoring.

### Test and verification evidence

- `python -m unittest discover -s tests -p test_score_route.py -v`: 35 score-route tests passed.
- `python -m unittest discover -s tests -v`: 66 tests passed.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Full calendar-date parsing is still out of scope.
- Chinese progress-update text such as behind/stuck equivalents is not yet normalized in `route_correction()`.
- The test helper remains a subset validator rather than a complete JSON Schema engine.

### Next priorities

- Add localized progress-update parsing for route correction.
- Add schema coverage for timeline examples in profile-validation workflows.
- Continue tightening localized input paths where defaults can silently change route capacity or priority.

## 2026-06-09 Autonomous Engineering Pass 33

### What was wrong

- Runtime list normalization accepted comma, semicolon, and newline separators but not common Chinese delimiters such as `，`, `；`, and `、`.
- `assets/profile_schema.json` documented `current_skills`, `current_projects`, and `weak_areas` as arrays only, even though runtime already accepted string inputs.
- `has_skill()` treated any unfinished marker anywhere in the combined profile text as evidence that every proof-sensitive project skill was unfinished.

### Why it mattered

- Chinese students often provide compact profile text with Chinese punctuation rather than JSON arrays.
- Integrations following the schema could reject inputs that the CLI can safely process, creating contract drift.
- A profile like `未完成 RAG project，completed FastAPI model API` should count the completed backend proof while still rejecting the unfinished RAG proof.

### What changed

- Added `LIST_SEPARATOR_PATTERN` with English and Chinese delimiters while keeping `scripts/score_route.py` ASCII-only through Unicode escapes.
- Moved skill alias data and proof-sensitive skill names into module constants.
- Changed `has_skill()` to evaluate aliases item-by-item and ignore only the matching item when it contains unfinished markers.
- Added Chinese unfinished marker support for `未完成` and `没做完`.
- Updated `assets/profile_schema.json` so list-like fields accept either arrays or non-empty delimited strings.
- Added `oneOf` support to the lightweight schema test helper.
- Added regression tests for Chinese-delimited project text, profile schema string-list inputs, and invalid list-field types.
- Updated `SKILL.md`, `README.md`, and `references/input_contract.md` to describe the accepted input forms and per-item unfinished handling.

### Expected impact

- Chinese delimited profile input is less likely to collapse into misleading skill/project evidence.
- Completed project proof is preserved even when the same field also contains an unfinished project.
- The profile schema better matches executable CLI behavior, reducing integration friction.

### Risks

- The lightweight schema helper now supports `oneOf`, but it is still a deliberately small subset validator rather than a complete JSON Schema implementation.
- The unfinished-marker list is intentionally conservative and should be expanded only when real inputs show additional patterns.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 65 tests passed.
- `python -m json.tool assets\profile_schema.json > $null`: schema JSON parsed successfully.
- ASCII portability check for `scripts/score_route.py`: passed.

### Remaining weaknesses

- Timeline parsing still focuses on English duration phrases.
- The lightweight schema subset validator remains test-only and does not replace a full JSON Schema engine.
- Real hiring-outcome calibration remains outside the local fixture set.

### Next priorities

- Add localized timeline parsing or explicit normalization tests for Chinese duration phrases.
- Add profile-schema validation coverage for example files and edge cases beyond list fields.
- Keep pruning route-model and role-alias risks before adding broad new feature surface.

## 2026-06-09 Autonomous Engineering Pass 32

### What was wrong

- Role alias matching normalized case and hyphens, but did not collapse repeated whitespace.
- Runtime alias keys were built from raw route-model aliases, so future duplicate aliases after normalization could silently overwrite each other.
- Existing localized alias tests did not cover inputs such as `AI   产品经理` or `AI-产品经理`.

### Why it mattered

- User target-role input is often prose-like and may contain extra spaces or separators.
- A single normalization mismatch can route a student to generic AI Engineer instead of AI PM, backend AI, or another specialized role.
- Duplicate normalized aliases are dangerous because Python dict construction would keep only one mapping without an obvious failure.

### What changed

- Added `normalize_role_text()` in `scripts/score_route.py`.
- Runtime `ROLE_ALIASES` now uses normalized alias keys.
- `canonical_role()` now uses the same normalization path for user input.
- Added localized alias regression cases for repeated-space and hyphen variants.
- Added `test_role_aliases_are_unique_after_runtime_normalization` to ensure route-model aliases remain unique after runtime normalization and remain present in the runtime alias map.

### Expected impact

- Inputs with repeated spaces or hyphen separators are less likely to fall through to generic fallback.
- Future route-model edits that introduce normalization-colliding aliases now fail tests.
- Alias normalization behavior is easier to reason about because route-model keys and user input share one helper.

### Risks

- The normalization is intentionally conservative: it collapses whitespace and hyphens but does not remove every punctuation mark.
- PowerShell console display can garble Chinese smoke-test text, so regression evidence relies on UTF-8 test files and JSON fixtures.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 62 tests passed.
- Direct runtime probe confirmed `Senior backend-AI engineer internship` normalizes to `senior backend ai engineer internship` and resolves to `backend_ai_engineer`.

### Remaining weaknesses

- Equal-length semantic alias conflicts are still not specially modeled.
- Punctuation beyond hyphen/whitespace remains conservative.
- Real hiring-outcome calibration remains outside the local fixture set.

### Next priorities

- Add conflict detection if future aliases introduce equal-length or semantically ambiguous mappings.
- Consider broader punctuation normalization only with concrete failing user input.
- Keep localized role inputs covered by CLI-level tests.

## 2026-06-09 Autonomous Engineering Pass 31

### What was wrong

- Longest-alias-first matching was covered by representative role-routing tests, but not by a repository-level contract.
- Existing cross-role alias containment was known (`ai engineer` inside `backend ai engineer`, and `ai工程师` inside `后端ai工程师`), but future alias additions could create similar overlaps without an automatic contract check.
- If the internal substring matching list stopped being length-sorted, tests might only catch currently sampled inputs instead of the general invariant.

### Why it mattered

- Alias containment affects the whole route, not just labels.
- Future localized alias expansion is likely, so the overlap rule needs to be enforced mechanically.
- Repository contract tests should guard structural invariants that must remain true across all route-model edits.

### What changed

- Added `test_cross_role_alias_containment_prefers_longest_match` to `tests/test_repository_contract.py`.
- The new test automatically detects cross-role alias containment pairs in `assets/route_model.json`.
- It verifies `ROLE_ALIAS_SUBSTRING_MATCHES` is sorted by alias length descending.
- It verifies sentence-like inputs containing the longer alias resolve to the longer alias's canonical role.

### Expected impact

- Future alias additions that introduce overlap are automatically checked against the longest-match contract.
- Regression risk is lower if route-model aliases grow in Chinese, English, or mixed-language forms.
- The alias precedence rule is now tested as a general invariant, not only as sampled CLI behavior.

### Risks

- Equal-length conflicting aliases still require separate policy if they appear.
- The containment contract checks current aliases; it does not infer semantic ambiguity outside substring containment.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 61 tests passed.
- Probe found 2 current cross-role containment pairs, both resolving to `backend_ai_engineer` through longest-match behavior.

### Remaining weaknesses

- Equal-length alias conflicts remain unmodeled.
- Alias normalization still does not remove all punctuation or spacing variants.
- Real hiring-outcome calibration remains outside the local fixture set.

### Next priorities

- Add equal-length alias conflict detection if future route-model edits introduce such aliases.
- Consider punctuation normalization only after a concrete failing input appears.
- Continue keeping localized input examples covered by CLI-level tests.

## 2026-06-09 Autonomous Engineering Pass 30

### What was wrong

- `canonical_role()` used insertion-order substring matching after exact alias lookup.
- Two existing alias pairs already overlapped across roles:
  - `ai engineer` inside `backend ai engineer`
  - `ai工程师` inside `后端ai工程师`
- Non-exact inputs such as `Senior Backend AI Engineer internship` could therefore be routed to generic `ai_engineer` before the more specific backend AI alias was checked.

### Why it mattered

- Alias routing controls the full ROI table and minimum path; a precedence bug silently changes the career route.
- The CLI still returns a valid payload, so this class of bug is not caught by JSON/schema validation.
- Localized aliases increased the chance of substring overlap, so matching order needed to become explicit.

### What changed

- Added `ROLE_ALIAS_SUBSTRING_MATCHES`, sorted by alias length descending.
- Updated `canonical_role()` to keep exact-match behavior, then use longest-alias-first substring matching.
- Extended role-alias regression coverage with:
  - `Senior Backend AI Engineer internship`
  - `想做后端AI工程师`
- Updated README to document that overlapping aliases prefer the longest match before generic fallback.

### Expected impact

- More specific role aliases win over broad aliases in sentence-like target-role input.
- Backend AI routes are protected from accidental generic AI Engineer fallback when input contains both broad and specific alias text.
- Future alias additions are less likely to introduce order-dependent routing bugs.

### Risks

- Longest-match precedence is deterministic but not a full ambiguity resolver for genuinely conflicting aliases of equal length.
- The test covers known overlap cases, not every future alias combination.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 60 tests passed.
- Direct CLI smoke check: `Senior Backend AI Engineer internship` resolves to `backend_ai_engineer`.

### Remaining weaknesses

- Equal-length conflicting aliases are not specially detected.
- Alias normalization still does not remove all punctuation or spacing variants.
- Real hiring-outcome calibration remains outside the local fixture set.

### Next priorities

- Add repository contract checks for cross-role alias containment if alias growth continues.
- Consider punctuation normalization if real user inputs reveal failures.
- Keep checking localized input paths as more Chinese examples are added.

## 2026-06-09 Autonomous Engineering Pass 29

### What was wrong

- Role alias coverage was mostly English-only.
- Users entering common Chinese target roles such as `AI产品经理`, `大模型算法实习生`, or `大模型后端工程师` could fall back to the generic `ai_engineer` route instead of the intended specialized route.
- Existing tests covered role-specific outputs for English examples, but not localized or mixed-language target-role input.

### Why it mattered

- The skill is intended for students and many inputs may be written in Chinese or mixed Chinese/English.
- Incorrect alias normalization is a high-impact failure because it changes the entire ROI ranking and minimum path.
- A role alias bug is easy to miss: the CLI still returns a valid route, but for the wrong role.

### What changed

- Added Chinese and mixed-language aliases to `assets/route_model.json` for:
  - LLM algorithm intern
  - AI engineer
  - ML engineer
  - Data scientist
  - AI product manager
  - Backend AI engineer
- Added `run_json_profile()` test helper for temporary in-memory profile fixtures.
- Added `test_chinese_and_variant_role_aliases_resolve_to_canonical_routes`.
- The new test verifies `大模型算法实习生`, `AI产品经理`, `大模型后端工程师`, and `机器学习工程师` resolve to the intended canonical routes and preserve representative role-specific skills.
- Updated README and `SKILL.md` to document Chinese/English alias support.

### Expected impact

- Chinese and mixed-language target-role inputs are less likely to silently route to the generic AI Engineer path.
- Role alias behavior now has CLI-level regression coverage.
- Model-health output now reports 24 role aliases, up from 11.

### Risks

- Alias matching still uses substring matching, so overly broad future aliases could create false positives.
- The test covers four representative localized aliases, not every possible phrasing.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 60 tests passed.
- `python scripts/score_route.py --format model-audit-json | python -m json.tool`: model health validates and reports `role_aliases: 24`.
- `python -m json.tool assets/route_model.json`: route model remains parseable JSON.

### Remaining weaknesses

- There is no dedicated negative test for ambiguous aliases.
- Role alias normalization does not yet strip all punctuation variants beyond current lowercase/hyphen handling.
- Real hiring-outcome calibration remains outside the local fixture set.

### Next priorities

- Add ambiguity/precedence tests if broader aliases are introduced.
- Consider punctuation normalization only if real inputs show failures.
- Continue monitoring localized input paths as more Chinese examples are added.

## 2026-06-09 Autonomous Engineering Pass 28

### What was wrong

- Compact audit JSON snapshots covered role, minimum path, top P1, defer order, and warning count, but did not lock route-correction actions.
- The fall-behind compact JSON path could change `behind`, `keep`, `cut`, or `next_7_days` while still passing the prior snapshot.
- The most operational rerouting guidance was therefore weaker than the route-order checks.

### Why it mattered

- `route_correction.next_7_days` is the action plan a compact integration is most likely to surface after a student falls behind.
- A schema-valid compact payload can still be harmful if it says to keep studying new material instead of freezing scope and shipping proof.
- Route correction is high-risk behavior because it changes what the student should stop doing, not just what to learn next.

### What changed

- Expanded compact audit JSON snapshot summaries to include:
  - `behind`
  - `keep`
  - `cut`
  - `next_7_days`
- Updated all four compact audit JSON snapshot files with route-correction lines.
- Added `test_fall_behind_compact_audit_json_preserves_route_correction_actions`.
- The new direct test asserts fall-behind keeps the reduced proof path, cuts CUDA/deep theory, and returns the three concrete next-7-days actions.

### Expected impact

- Compact JSON route-correction drift now fails tests directly.
- The fall-behind scenario has stronger protection against accidental advice regression.
- Snapshot coverage now protects both route ordering and rerouting actions.

### Risks

- Route-correction wording is now more intentionally pinned; legitimate wording improvements require snapshot/test updates.
- The direct action test focuses on the fall-behind fixture, not every possible progress update.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 59 tests passed.
- `tests/snapshots/fall-behind-compact-audit-json-lines.txt`: now includes `behind`, `keep`, `cut`, and `next_7_days`.

### Remaining weaknesses

- Only one progress-update fixture exercises compact JSON route correction.
- Full dependency-backed JSON Schema validation remains deferred.
- Real hiring-outcome calibration remains outside the local fixture set.

### Next priorities

- Add role-alias fixtures if alias normalization changes.
- Consider more progress-update fixtures if users provide varied catch-up scenarios.
- Continue checking for stale docs and route-model duplication as the skill grows.

## 2026-06-09 Autonomous Engineering Pass 27

### What was wrong

- Compact audit JSON semantic snapshots covered the standard weak AI, AI PM, and backend AI examples, but not the fall-behind/progress-update path.
- The fall-behind path has different route-correction behavior, tighter calendar pressure, and a different minimum path, so ordinary profile snapshots did not prove rerouting stability.
- Repository structure documentation and required-file checks did not include a compact JSON snapshot for progress updates.

### Why it mattered

- Progress-update input is the scenario where route correction matters most; it should not be protected only by Markdown snapshots.
- Compact JSON may be used by CI/status integrations that need rerouting state without full evidence metadata.
- A schema-valid compact payload can still be semantically wrong if `behind`, minimum path, defer decisions, or warning count drift.

### What changed

- Added `tests/snapshots/fall-behind-compact-audit-json-lines.txt`.
- Extended `tests/test_compact_audit_json_snapshot.py` to include `assets/progress_update_template.json`.
- The new snapshot locks the fall-behind compact JSON target role, minimum path order, top P1 order, defer order, and warning count.
- Added the new snapshot to repository contract required files.
- Updated README project structure with the new compact fall-behind snapshot.

### Expected impact

- Compact audit JSON now has representative semantic coverage for normal profiles and fall-behind rerouting.
- Future changes that accidentally remove the reroute behavior or reintroduce CUDA into the minimum path should fail tests.
- Structured compact integrations get regression protection comparable to existing Markdown fall-behind coverage.

### Risks

- The snapshot covers key derived lines, not every `route_correction` field.
- Intentional route-model improvements may require updating the snapshot with reviewer judgment.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 58 tests passed.
- `python scripts/score_route.py --input assets/progress_update_template.json --format audit-json --audit-style compact`: generated compact fall-behind JSON.
- Compact audit JSON snapshot files increased from 3 to 4.

### Remaining weaknesses

- The compact fall-behind snapshot does not yet assert all `route_correction.next_7_days` text.
- Full dependency-backed JSON Schema validation remains deferred.
- Real hiring-outcome calibration is still outside the local fixture set.

### Next priorities

- Add a focused route-correction compact JSON assertion if integrations start relying on `next_7_days` wording.
- Add role-alias fixtures if alias normalization changes.
- Continue monitoring for stale documentation as test and snapshot matrices grow.

## 2026-06-09 Autonomous Engineering Pass 26

### What was wrong

- Compact audit JSON had schema and count-consistency coverage, but no semantic snapshot for critical route decisions.
- Route order, top P1 ordering, defer decisions, and warning counts could drift while still satisfying JSON shape and count tests.
- Markdown output had representative critical-line snapshots, but the compact structured integration output did not.

### Why it mattered

- Compact audit JSON is an integration-facing summary. Consumers may depend on the exact minimum path and top P1/defer ordering, not just the payload shape.
- Schema validation cannot prove that a role-specific route remains semantically stable.
- Snapshotting only five derived lines per example gives high signal without freezing the entire JSON formatting or optional fields.

### What changed

- Added `tests/test_compact_audit_json_snapshot.py`.
- Added compact audit JSON critical-line snapshots for:
  - `weak-ai-student.json`
  - `ai-pm-student.json`
  - `backend-ai-student.json`
- Each snapshot covers target role, minimum path skill order, top P1 skill order, defer skill order, and warning count.
- Added the new snapshot assets and test file to repository contract coverage.
- Updated README project structure to list the compact audit JSON snapshot files.

### Expected impact

- Role-specific compact audit JSON route drift now fails tests directly.
- Future route-model changes must intentionally update snapshots when they alter key compact integration decisions.
- Compact JSON now has coverage comparable to representative Markdown critical-line snapshots.

### Risks

- Critical-line snapshots do not cover every compact JSON field.
- Snapshot updates require judgment: a failure may indicate either a real regression or an intentional route-model improvement.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 58 tests passed.
- `python scripts/score_route.py --input examples/ai-pm-student.json --format audit-json --audit-style compact | python -m json.tool`: compact AI PM JSON parses.
- Snapshot files added: 3 compact audit JSON critical-line files.

### Remaining weaknesses

- Compact audit JSON snapshots cover three representative examples, not every possible role alias or input confidence path.
- Full dependency-backed JSON Schema validation remains deferred.
- Real hiring-outcome calibration is still outside the local fixture set.

### Next priorities

- Add compact audit JSON coverage for fall-behind/progress-update input if structured compact rerouting becomes a primary integration path.
- Add role-alias fixtures if alias normalization changes.
- Continue monitoring route-model growth for duplicated rules or stale documentation.

## 2026-06-09 Autonomous Engineering Pass 25

### What was wrong

- Audit row selection was duplicated across full audit JSON, compact audit JSON, full Markdown audit, and compact Markdown audit.
- Compact P1/P4 truncation limits were hard-coded in multiple functions, creating a drift risk between compact Markdown and compact JSON.
- Full audit JSON counts had schema coverage, but no direct regression proving that count fields matched emitted detail rows.

### Why it mattered

- Audit outputs are integration contracts. If one output mode changed its P1/P4 filtering differently from another, consumers could receive contradictory route evidence.
- Hard-coded limits in multiple places make future maintenance fragile, especially now that compact audit exists in both Markdown and JSON.
- Count fields are consumed by tools; incorrect totals are a silent integration failure even when JSON remains parseable.

### What changed

- Added `FULL_AUDIT_P1_LIMIT`, `FULL_AUDIT_DEFER_LIMIT`, `COMPACT_AUDIT_P1_LIMIT`, and `COMPACT_AUDIT_DEFER_LIMIT`.
- Added `audit_decision_rows()` as the shared selector for minimum path, P1 rows, and P4 defer rows.
- Updated full audit JSON, compact audit JSON, full Markdown audit, and compact Markdown audit to use the shared selector.
- Replaced repeated hard-coded compact limits with named constants.
- Added full audit JSON count-consistency coverage across weak AI, AI PM, and backend AI examples.
- Added compact Markdown/JSON parity coverage to prove the same compact P1 and defer rows are emitted in both formats.

### Expected impact

- Lower drift risk across audit output modes.
- Safer future changes to audit limits and row filtering because the contract now has a single source in code and direct tests.
- Stronger assurance that structured audit totals match the emitted payload details.

### Risks

- This pass intentionally preserves current ordering and limits; it does not revisit whether those limits are optimal.
- The parity test currently targets the weak AI example, while count consistency spans all three examples.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 57 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json --audit-style compact | python -m json.tool`: compact audit JSON parses.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit --audit-style compact`: compact Markdown audit renders.

### Remaining weaknesses

- Compact audit JSON still omits evidence rationales and source metadata by design.
- Semantic quality still depends on local fixtures and route-model heuristics, not real hiring outcome calibration.
- Full dependency-backed JSON Schema validation remains deferred.

### Next priorities

- Add semantic snapshot coverage for compact audit JSON if integrations start relying on exact route order.
- Add more role-specific semantic fixtures when new roles, stages, or evidence sources are introduced.
- Keep watch for route-model duplication or stale documentation as the skill grows.

## 2026-06-09 Autonomous Engineering Pass 24

### What was wrong

- Structured `audit-json` only had a full evidence payload.
- The existing compact audit mode worked only for Markdown output, so machine consumers had to parse or store full evidence metadata and rationales even when they only needed a route summary.
- The README and skill instructions exposed compact terminal output but not compact structured integration output.

### Why it mattered

- Smaller CI gates, dashboards, and status bots often need stable summary fields, not full evidence rationale text.
- Forcing every integration to consume the full payload increases transport/storage cost and encourages ad hoc field filtering outside the skill.
- A compact JSON contract should be explicit and schema-backed instead of implied by tests or downstream assumptions.

### What changed

- Added `compact_audit_item()` and `compact_audit_payload()` to `scripts/score_route.py`.
- `--format audit-json --audit-style compact` now emits a compact structured payload with `compact_audit_schema_version: 1`.
- The compact payload preserves target role, counts, route summary, minimum path, top P1 checks, defer checks, route correction, and warnings.
- The compact payload intentionally omits full evidence metadata and evidence rationales.
- Added `assets/compact_audit_schema.json`.
- Added repository contract coverage for the compact audit schema asset.
- Added compact audit JSON structure and schema-subset tests across the weak AI, AI PM, and backend AI examples.
- Updated README and `SKILL.md` with compact structured audit usage.

### Expected impact

- Integrations can request a smaller structured audit without losing the minimum path or route-correction signals.
- Existing full `audit-json` consumers remain compatible because default output still uses `audit_schema_version: 2`.
- Compact audit JSON now has a first-class schema and regression coverage instead of being a downstream filtering convention.

### Risks

- Compact JSON does not include evidence rationales or source metadata; consumers needing audit trails must keep using full `audit-json`.
- The compact projection uses fixed truncation limits for P1 checks and defer checks, matching compact Markdown behavior.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 55 tests passed.
- `python -m json.tool assets/compact_audit_schema.json`: compact schema parses as JSON.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json --audit-style compact`: generated compact schema version 1.
- Size comparison on `examples/weak-ai-student.json`: full audit JSON 21,024 bytes; compact audit JSON 6,634 bytes; about 68.4% smaller.

### Remaining weaknesses

- Compact audit JSON is summary-oriented and does not include source metadata.
- Independent semantic calibration against real hiring outcomes is still outside the local test suite.
- The lightweight schema-subset validator still covers only the JSON Schema keywords used by this repository.

### Next priorities

- Add semantic fixture tests for any new role, stage, or evidence-source expansion.
- Consider a normalized full route-model export only if an integration needs exhaustive role-skill matrices.
- Keep full JSON Schema dependency validation deferred until the local subset validator no longer covers repository contracts.

## 2026-06-09 Autonomous Engineering Pass 23

### What was wrong

- `model-audit-json` had schema validation and fixed spot checks, but did not prove that top-level counts matched detail rows.
- A future route-model edit could accidentally drift `counts`, `stage_counts`, role seed coverage rows, or deferred-skill summaries while still passing schema-shape validation.
- Evidence metadata totals were only indirectly protected by route-model validation, not by the emitted model-health payload contract.

### Why it mattered

- `model-audit-json` is intended for tooling, so incorrect totals would make downstream dashboards or gates trust misleading health summaries.
- Count drift is a high-signal regression class: it does not always break JSON parsing, but it can invalidate maintenance decisions.
- The route model is now large enough that manual inspection of every summary total is unreliable.

### What changed

- Added `run_model_health_json()` test helper for the model-health CLI path.
- Added `test_model_audit_json_counts_match_detail_rows`.
- The new regression test checks:
  - `counts.roles` equals role coverage row count.
  - `counts.skills` equals the sum of fixed `stage_counts`.
  - `counts.evidence_sources` equals the sum of evidence source type counts.
  - `counts.evidence_metadata_records` equals `counts.evidence_sources`.
  - Deferred-skill row count equals `stage_counts.defer`.
  - Each role coverage row has internally consistent seed, stage, proof, application, and evidence-reference flags.
- Reused the helper in existing model-health schema tests to reduce duplicate subprocess setup.

### Expected impact

- Model-health JSON is now protected against cross-field summary drift, not just malformed JSON shape.
- Future route-model changes get faster feedback if a summary row or total stops matching source data.
- Tool consumers can rely on stronger invariants from `model-audit-json` without adding their own duplicate count checks.

### Risks

- The new checks verify emitted consistency, not semantic quality of every role weighting.
- Full dependency-backed JSON Schema validation is still not installed; the local schema subset remains intentionally minimal.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 52 tests passed.
- `python scripts/score_route.py --format model-audit-json | python -m json.tool`: generated parseable JSON model health.

### Remaining weaknesses

- Profile-specific compact audit JSON is still not implemented.
- Model-health output still summarizes the route model; it is not a full normalized export of every role/skill relationship.
- Independent semantic calibration against real hiring outcomes is still outside the local test suite.

### Next priorities

- Add compact audit JSON only if payload size becomes a real integration constraint.
- Add deeper semantic fixture tests if new roles or skill stages are introduced.
- Keep dependency-backed JSON Schema validation deferred until the lightweight validator stops covering repository needs.

## 2026-06-09 Autonomous Engineering Pass 22

### What was wrong

- `model-audit-json` had structured output and a schema version, but no bundled JSON Schema artifact.
- Integrations could parse the payload, but could not inspect or validate its expected shape without reading tests or Python code.
- Repository contract tests did not yet treat model-health schema as a first-class asset.

### Why it mattered

- Schema-versioned machine output needs an explicit schema to make downstream consumption safer.
- Model-health data is now part of the maintenance interface, so it needs the same contract discipline as audit JSON and route-model data.
- A schema artifact makes future changes to model-health output intentional and reviewable.

### What changed

- Added `assets/model_health_schema.json`.
- The schema covers `model_health_schema_version`, validation status/errors, counts, fixed stage counts, evidence source type counts, role seed coverage rows, and deferred-skill summaries.
- Added repository contract coverage for the new schema file.
- Added schema-subset validation for live `model-audit-json` output.
- Added a negative schema test proving invalid role seed stages are rejected.
- Updated README and `SKILL.md` to list the model-health schema resource.

### Expected impact

- Integrators can validate `model-audit-json` without reading implementation code.
- Future model-health payload changes are more likely to fail tests unless the schema is updated intentionally.
- The skill now has schema artifacts for profile input, route model data, audit JSON, and model health JSON.

### Risks

- The local schema-subset validator still covers only the keywords used by this repository.
- `model_health_schema.json` fixes current evidence source type keys; adding a new source type requires a schema update.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 51 tests passed.
- `python -m json.tool assets/model_health_schema.json`: model-health schema parses as JSON.
- `python scripts/score_route.py --format model-audit-json | python -m json.tool`: generated parseable JSON model health.

### Remaining weaknesses

- Profile-specific compact audit JSON is still not implemented.
- Full dependency-backed JSON Schema validation is still not present.
- The model-health schema does not yet validate cross-field count consistency.

### Next priorities

- Consider compact audit JSON if integration payload size becomes a problem.
- Add count-consistency checks for model-health payloads if downstream tooling depends on exact totals.
- Revisit dependency-backed JSON Schema validation only if the lightweight validator becomes insufficient.

## 2026-06-09 Autonomous Engineering Pass 21

### What was wrong

- `model-audit` made route-model health human-readable, but maintainers and tools still had no structured model-health payload.
- The Markdown report owned the health aggregation logic directly, which would make future JSON output duplicate summary calculations.

### Why it mattered

- Tooling needs stable JSON fields for validation status, counts, seed coverage, and deferred-skill summaries.
- Duplicated health aggregation logic would increase drift risk between Markdown and JSON reports.
- A structured health payload makes route-model review easier to automate.

### What changed

- Added `route_model_health_payload()` as the shared model-health data source.
- Updated `route_model_health_report()` to render Markdown from the shared payload.
- Added `--format model-audit-json`, which does not require `--input`.
- Added structured output with `model_health_schema_version`, validation status/errors, counts, stage counts, evidence source type counts, role seed coverage, and deferred skills.
- Added CLI test coverage for `model-audit-json`.
- Updated README and `SKILL.md` with the structured model-health command.

### Expected impact

- Maintainers can consume route-model health from JSON without parsing Markdown.
- Markdown and JSON model-health outputs now share the same aggregation source.
- Future model-health fields can be added in one place.

### Risks

- `model-audit-json` is schema-versioned but does not yet have a separate JSON Schema artifact.
- The health payload is a summary, not a full route-model dump.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 48 tests passed.
- `python scripts/score_route.py --format model-audit`: generated Markdown model health.
- `python scripts/score_route.py --format model-audit-json | python -m json.tool`: generated parseable JSON model health.

### Remaining weaknesses

- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON for profile-specific audit payloads is still not implemented.
- `model-audit-json` has no bundled schema artifact yet.

### Next priorities

- Add a lightweight schema artifact for `model-audit-json` if integrations start depending on it.
- Consider compact audit JSON if integration payload size becomes a problem.
- Revisit dependency-backed JSON Schema validation only if the lightweight validator becomes insufficient.

## 2026-06-09 Autonomous Engineering Pass 20

### What was wrong

- Route-model validation had many structural and semantic gates, but maintainers still had no human-readable health report.
- Reviewing stage coverage, evidence source mix, role seed coverage, and deferred skills required reading raw JSON or tests.
- The existing audit formats were profile-specific and required a student input file.

### Why it mattered

- `route_model.json` is the skill's decision surface. Maintainers need a fast way to inspect model health before editing weights or seeds.
- A model-level audit reduces dependence on ad hoc JSON inspection.
- The health report makes coverage regressions easier to spot even when tests already protect the hard failure cases.

### What changed

- Added `--format model-audit` to `scripts/score_route.py`.
- `model-audit` does not require `--input`; other formats still require profile input.
- Added `route_model_health_report()` with validation status, role/skill/evidence counts, stage coverage, evidence source type counts, role seed coverage, and defer-stage skill summary.
- Added CLI test coverage for the model-audit output.
- Updated README and `SKILL.md` with the new maintenance command.

### Expected impact

- Maintainers can inspect route-model health with one command.
- Role seed stage/evidence coverage is now visible without writing a custom script.
- The default user-facing Markdown and JSON route outputs remain unchanged.

### Risks

- The health report is a summary, not a replacement for the enforced loader and repository tests.
- The report is Markdown-only; no machine-readable model health output exists yet.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 47 tests passed.
- `python scripts/score_route.py --format model-audit`: generated validation status, stage coverage, evidence source types, role seed coverage, and deferred skills without requiring an input profile.

### Remaining weaknesses

- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON is still not implemented.
- Model health output is not available as JSON.

### Next priorities

- Decide whether dependency-backed JSON Schema validation is worth the installation overhead.
- Consider compact audit JSON if integration payload size becomes a problem.
- Consider `--format model-audit-json` if maintainers need machine-readable model health data.

## 2026-06-09 Autonomous Engineering Pass 19

### What was wrong

- Role seeds were aligned individually, but a role seed list could still be incomplete as a set.
- A role could lose screening, application, or proof-stage coverage while every remaining seed still looked valid.
- A role seed list could collapse to too few evidence sources or accidentally duplicate a seed skill.

### Why it mattered

- Role seeds define the shortest route anchors. They need to cover the route lifecycle, not only point to valid skills.
- Screening proof, project/interview proof, and application execution are all required for a realistic minimum offer path.
- Evidence diversity prevents a role's seed path from depending on a single narrow hiring signal.

### What changed

- Added per-role seed coverage validation to `scripts/score_route.py`.
- Every role seed list must include at least one `screening` seed.
- Every role seed list must include at least one `application` seed.
- Every role seed list must include at least one `project` or `interview` proof seed.
- Every role seed list must reference at least 5 distinct evidence sources across its seeds.
- Duplicate seed skills are now rejected.
- Added repository tests for missing screening, missing application, missing project/interview proof, low evidence diversity, and duplicate seeds.
- Updated README to document seed coverage checks.

### Expected impact

- Role-model edits are less likely to remove a critical route phase without a test failure.
- Minimum route anchors better preserve screening, proof, and application coverage.
- Seed lists are more reviewable because coverage failures produce targeted validation errors.

### Risks

- The evidence diversity threshold is heuristic. It protects against narrow seed sets but does not prove the best possible evidence mix.
- Data-oriented roles can satisfy proof coverage with interview-stage evidence rather than project-stage evidence; this is intentional but should be revisited if project expectations change.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 46 tests passed.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python -m json.tool assets/route_model_schema.json`: route-model schema parses as JSON.

### Remaining weaknesses

- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON is still not implemented.
- Route-model validation now covers many structural and semantic rules, but market calibration still needs periodic human review.

### Next priorities

- Decide whether dependency-backed JSON Schema validation is worth the installation overhead.
- Consider compact audit JSON if integration payload size becomes a problem.
- Add a lightweight route-model audit command if maintainers need a human-readable model health report.

## 2026-06-09 Autonomous Engineering Pass 18

### What was wrong

- Role seeds were checked for existence, but not for alignment with the target role.
- A role seed could point to a skill that was technically valid but weakly relevant to that role.
- A role seed could also point to a defer-stage or `fake_productivity` skill, contradicting seed semantics.

### Why it mattered

- Role seeds influence the minimum route. They should represent strong role-specific anchors, not merely valid skill names.
- Weak or deferred seeds can distort the shortest-path recommendation and make the route model harder to reason about.
- Seed integrity is a cross-field semantic rule, so schema shape validation alone cannot prove it.

### What changed

- Added role-seed alignment validation to `scripts/score_route.py`.
- Every role seed must now have role relevance of at least `3` for its target role.
- Role seeds cannot use defer-stage skills.
- Role seeds cannot use skills tagged `fake_productivity`.
- Added repository tests for low-relevance seeds, defer seeds, and fake-productivity seeds.
- Updated README to document seed alignment checks alongside route-weight checks.

### Expected impact

- Future route-model edits are less likely to accidentally seed a role with a weak or deferred skill.
- Minimum-route generation is better protected against cross-field model drift.
- Maintainers get clearer validation errors when role seeds and skill relevance disagree.

### Risks

- The `>= 3` threshold is intentionally conservative. It catches weak seeds but still allows moderate anchors when a role needs foundational coverage.
- The validator does not yet require every role to include a particular mix of stages.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 45 tests passed.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python -m json.tool assets/route_model_schema.json`: route-model schema parses as JSON.

### Remaining weaknesses

- Role seeds are aligned individually, but there is no automated coverage check for stage mix or evidence diversity per role.
- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON is still not implemented.

### Next priorities

- Add per-role seed coverage checks for stage mix and evidence diversity.
- Decide whether dependency-backed JSON Schema validation is worth the installation overhead.
- Consider compact audit JSON if integration payload size becomes a problem.

## 2026-06-09 Autonomous Engineering Pass 17

### What was wrong

- Pass 16 added numeric 0-5 bounds, but route weights could still be semantically suspicious while staying in range.
- A non-defer skill could have no strong role relevance, making it hard to justify why the skill exists in the active route model.
- A defer skill could be marked highly relevant for a supported role, contradicting the route-pruning semantics.
- Specialized project/interview skills could be assigned nearly identical relevance across all roles, hiding poor calibration.

### Why it mattered

- The route model is a decision matrix, not only a JSON document. Valid numbers can still produce bad priorities.
- ROI ranking depends on role relevance; suspiciously flat or mis-staged weights can degrade recommendations without failing schema checks.
- The skill's differentiator is route pruning, so defer-stage semantics need explicit protection.

### What changed

- Added semantic route-weight validation to `scripts/score_route.py`.
- Non-defer skills must now have at least one role relevance of `3` or higher.
- Defer skills must not have any role relevance above `3`, and their average role relevance must stay at or below `2.5`.
- Project and interview skills now fail validation when their role relevance is suspiciously flat.
- Project and interview skills now fail validation when every role relevance is high.
- Skills tagged `fake_productivity` must use the `defer` stage.
- Added repository tests covering all-low active skills, high-relevance defer skills, flat project skills, all-high interview skills, and `fake_productivity` stage mistakes.
- Updated README to document the semantic route-weight checks.

### Expected impact

- Bad route-model edits are more likely to fail before they distort ROI ranking.
- Defer-stage route pruning is better protected.
- Future maintainers get faster feedback when role relevance values look valid numerically but questionable semantically.

### Risks

- The semantic thresholds are conservative heuristics. They catch obvious problems but are not a complete substitute for expert review.
- A future supported role such as GPU systems engineer may require revisiting defer-stage rules for CUDA-like skills.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 44 tests passed.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python -m json.tool assets/route_model_schema.json`: route-model schema parses as JSON.

### Remaining weaknesses

- Semantic checks do not yet compare route weights against role seed expectations.
- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON is still not implemented.

### Next priorities

- Add role-seed alignment checks so each role's seed skills remain strongly relevant to that role.
- Decide whether dependency-backed JSON Schema validation is worth the installation overhead.
- Consider compact audit JSON if integration payload size becomes a problem.

## 2026-06-09 Autonomous Engineering Pass 16

### What was wrong

- The route model now had a schema, but role relevance values and skill impact values did not yet have an upper-bound contract.
- Runtime route-model validation rejected non-positive impact but did not reject impact or role weights above the intended 0-5 scoring scale.
- The schema-subset validator did not support `maximum`, so a schema-level upper bound would not have been tested.

### Why it mattered

- ROI ranking depends directly on `impact * role relevance`. A stray value such as 8 or 50 could dominate the route and silently distort priorities.
- Route weights are manually curated; guardrails need to catch obvious calibration mistakes before packaging.
- Schema and runtime validation should agree on the basic numeric scale used by the route model.

### What changed

- Added `maximum` support to `tests/schema_subset.py`.
- Updated `assets/route_model_schema.json` so skill `impact` must be `> 0` and `<= 5`.
- Updated `assets/route_model_schema.json` so every role relevance weight must be between `0` and `5`.
- Added runtime validation in `scripts/score_route.py` for impact values above `5`, non-numeric role weights, and role weights outside `0-5`.
- Added repository contract coverage proving the schema rejects high impact and high role weights.
- Added loader coverage proving malformed route models with out-of-range weights fail before scoring.
- Updated README to document the 0-5 impact/relevance scale as a formal contract.

### Expected impact

- Accidental out-of-scale route weights are now caught by both schema tests and runtime loader validation.
- ROI ranking is less vulnerable to single-field data-entry mistakes in `route_model.json`.
- The route-model contract is clearer for future maintainers and integrations.

### Risks

- Bounds catch obvious numeric errors but do not prove that each valid 0-5 value is semantically calibrated.
- A role may still have technically valid but strategically questionable relevance values; deeper semantic checks remain separate work.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 43 tests passed.
- `python -m json.tool assets/route_model_schema.json`: route-model schema parses as JSON.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python -m json.tool assets/audit_schema.json`: audit schema parses as JSON.

### Remaining weaknesses

- No automated semantic detector yet flags suspicious but in-range relevance patterns.
- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON is still not implemented.

### Next priorities

- Add semantic route-weight checks for suspiciously flat, all-low, or all-high role relevance patterns.
- Decide whether dependency-backed JSON Schema validation is worth the added installation burden.
- Consider compact audit JSON if integration payload size becomes a problem.

## 2026-06-09 Autonomous Engineering Pass 15

### What was wrong

- `route_model.json` had runtime validation, but no bundled machine-readable schema artifact.
- Integrations and maintainers could inspect the route data, but not a standalone contract for route aliases, labels, evidence metadata, skill records, role seeds, or project playbooks.
- The schema-subset validator lived inside one test module, making it harder to reuse for new schema artifacts.

### Why it mattered

- `route_model.json` is the skill's core decision surface. It needs a contract that can be reviewed independently from Python code.
- A schema artifact makes future route-model changes safer for both maintainers and downstream tooling.
- Reusable schema validation prevents audit schema and route-model schema checks from drifting into separate partial implementations.

### What changed

- Added `assets/route_model_schema.json`.
- The new schema constrains top-level route-model fields, fixed schema version, role maps, evidence source metadata, skill records, stage enums, numeric floors, non-empty arrays, and unknown fields.
- Extracted the schema-subset validator into `tests/schema_subset.py`.
- Extended the validator with `minProperties`, `minItems`, `minLength`, `minimum`, and `exclusiveMinimum`.
- Added repository contract tests for route-model schema JSON validity, current route-model schema conformance, and schema rejection of invalid stages and unexpected skill fields.
- Updated README and `SKILL.md` to list and explain the route-model schema artifact.

### Expected impact

- Future route-model shape changes now require explicit schema/test updates.
- Accidental malformed fields in skills are more likely to fail tests before packaging.
- Integrators can inspect both `route_model.json` and `route_model_schema.json` without reading Python.

### Risks

- The schema-subset validator remains intentionally partial; it covers the schema keywords used by this repository, not the full JSON Schema specification.
- Cross-field rules such as exact role coverage and evidence-ref consistency still depend on runtime/repository contract tests.
- Cross-field semantics remain in code/tests because the lightweight validator intentionally covers only the repository's schema subset.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 42 tests passed.
- `python -m json.tool assets/route_model_schema.json`: route-model schema parses as JSON.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python -m json.tool assets/audit_schema.json`: audit schema parses as JSON.

### Remaining weaknesses

- Role-weight semantic calibration still needs dedicated review checks.
- Full dependency-backed JSON Schema validation is still not present.
- Compact audit JSON is still not implemented.

### Next priorities

- Add route-weight sanity checks for suspicious role relevance and impact values.
- Decide whether to add a full JSON Schema dependency or keep the lightweight subset validator.
- Consider compact audit JSON if payload size becomes a real integration problem.

## 2026-06-09 Autonomous Engineering Pass 14

### What was wrong

- `route_model.json` had evidence labels and rationale text, but no structured source metadata.
- Maintainers could not tell which evidence labels were calibrated from official occupational profiles, career-readiness frameworks, or internal route heuristics.
- `audit-json` exposed evidence rationales but did not expose source/ref/date metadata for integration audit trails.

### Why it mattered

- SkillGap Navigator makes prioritization decisions that affect student time allocation. Evidence labels need provenance, not only wording.
- Without source metadata, future reviewers cannot quickly distinguish stable occupational signals from faster-moving AI/LLM route heuristics.
- Machine consumers need a versioned payload that includes source metadata when auditing route decisions.

### What changed

- Added `evidence_source_metadata` to `assets/route_model.json` for all 15 evidence sources.
- Each evidence source now includes `source_type`, `source_title`, `source_ref`, `reviewed_on`, and `calibration_note`.
- Added runtime route-model validation for metadata coverage, unknown metadata keys, required metadata fields, allowed source types, non-empty values, and `YYYY-MM-DD` review dates.
- Exposed `evidence_source_metadata` in full JSON analysis output.
- Upgraded `audit-json` to `audit_schema_version: 2` and added top-level evidence source metadata to the payload.
- Updated `assets/audit_schema.json` with metadata schema rules and reviewed-date pattern coverage.
- Extended tests for route-model metadata integrity, missing metadata rejection, invalid date rejection, JSON output metadata, audit-json metadata, and audit schema date validation.
- Updated README and `SKILL.md` to describe the stricter metadata contract.

### Expected impact

- Route-model evidence is more reviewable: each evidence label has a source/ref/date record.
- Future route-model edits that forget evidence metadata now fail before runtime.
- Integrations can audit why a route used a given evidence label without scraping Markdown or reverse-engineering the route model.

### Risks

- Some AI/LLM-specialized evidence still uses internal route references because official occupational taxonomies lag fast-moving role categories.
- `audit_schema_version` changed from 1 to 2; strict consumers need to read the bundled schema before consuming new audit payloads.
- Source metadata improves provenance but does not by itself prove each ROI weight is perfectly calibrated.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 39 tests passed.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python -m json.tool assets/audit_schema.json`: audit schema parses as JSON.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json`: generated schema version 2 with evidence source metadata.

### Remaining weaknesses

- Evidence source metadata now has provenance, but individual role weights still need deeper semantic review.
- Full JSON Schema validation still uses the local subset validator rather than a dependency-backed validator.
- Compact audit JSON is still not implemented.

### Next priorities

- Add a route-model schema artifact for `assets/route_model.json` itself.
- Add role-weight calibration review checks for unusually high or low role relevance values.
- Decide whether compact audit JSON is worth adding for integrations that do not need full evidence metadata.

## 2026-06-09 Autonomous Engineering Pass 13

### What was wrong

- `assets/audit_schema.json` verified required fields and basic types, but key routing classifications still accepted arbitrary strings.
- The local schema-subset validator did not understand JSON Schema `enum` or `additionalProperties`, so it could not reject invalid priority, stage, ROI label, or unknown stage-count keys.

### Why it mattered

- `audit-json` is meant to be consumed by tools. Loose enum fields let downstream integrations receive values such as `P0`, `portfolio`, or `Extreme` without a failing contract test.
- Flexible `stage_counts` keys could hide route-model drift or malformed stage names even when the generated payload looked structurally valid.

### What changed

- Tightened `assets/audit_schema.json` with `additionalProperties: false` for fixed-shape objects.
- Added explicit enums for audit item `priority`, `stage`, and `hiring_roi_label`.
- Constrained `route_summary.stage_counts` to the allowed stages: `screening`, `interview`, `project`, `application`, and `defer`.
- Allowed dynamic `evidence_rationales` keys while enforcing string rationale values.
- Extended the test schema-subset validator to support `enum` and `additionalProperties`.
- Added regression tests proving invalid audit enums and unknown stage-count keys are rejected.
- Updated README and `SKILL.md` to document the stricter audit schema contract.

### Expected impact

- Integrations get a clearer and safer contract for machine-readable audit payloads.
- Future route-model or output changes that introduce unsupported classification values should fail tests before packaging.
- The schema now better matches the existing runtime route-model validation around allowed stages and priority labels.

### Risks

- The local validator remains a practical subset, not a complete JSON Schema implementation.
- Tight `additionalProperties` makes future audit payload additions intentional: tests and schema need to be updated together.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 36 tests passed.
- `python -m json.tool assets/audit_schema.json`: schema parses as JSON.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json`: generated a schema-valid audit payload.
- `python scripts/score_route.py --input examples/ai-pm-student.json --format audit-json`: generated a schema-valid audit payload.
- `python scripts/score_route.py --input examples/backend-ai-student.json --format audit-json`: generated a schema-valid audit payload.
- `quick_validate.py <skill-folder>`: Skill is valid.
- Residual scan for template markers, encoding artifacts, and Python cache paths: no matches.
- `python -m project_guardian . --history-dir reports/history --format progress`: unavailable, `No module named project_guardian`.

### Remaining weaknesses

- Evidence sources still lack external citation/source/timestamp metadata.
- Full JSON Schema validation would require adding a dependency or implementing more schema keywords locally.
- The audit schema does not yet expose a compact JSON projection for smaller integrations.

### Next priorities

- Add citation/source/timestamp metadata to `evidence_sources`.
- Decide whether to add a dependency-backed JSON Schema validation gate or keep the no-dependency subset validator.
- Consider a compact `audit-json` projection if payload size becomes a practical integration concern.

## 2026-06-09 Autonomous Engineering Pass 12

### What was wrong

- `audit-json` created a machine-readable output contract, but the contract lived only in code and tests.
- Integrations had no bundled schema artifact to inspect before consuming audit payloads.

### Why it mattered

- A structured output format needs an explicit schema to reduce ambiguity and make future breaking changes easier to detect.
- Schema-backed tests protect the payload shape across the representative role examples.

### What changed

- Added `assets/audit_schema.json` for `audit-json` payloads.
- Added a no-dependency schema-subset validator in tests.
- Added coverage that validates weak LLM, AI Product Manager, and Backend AI audit payloads against the schema subset.
- Added repository contract coverage for the audit schema file.
- Updated README and `SKILL.md` with the audit schema resource.

### Expected impact

- Integrations can inspect a bundled schema before consuming `audit-json`.
- Future audit payload changes are more likely to fail tests if required fields or types drift.
- The schema gives maintainers a clearer versioned contract around `audit_schema_version: 1`.

### Risks

- The test validator intentionally covers a practical JSON Schema subset, not the full JSON Schema specification.
- The schema does not yet constrain every enum value or every nested `stage_counts` key.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 34 tests passed.
- `python -m json.tool assets/audit_schema.json`: schema parses as JSON.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json`: generated a schema-valid audit payload.

### Remaining weaknesses

- Evidence sources still lack external citation/source/timestamp metadata.
- `stage_counts` remains a flexible object in the schema.
- Full JSON Schema validation would require adding a dependency or a more complete local validator.

### Next priorities

- Add citation/source/timestamp metadata to `evidence_sources`.
- Tighten enum constraints for priority, stage, and ROI labels.
- Consider a compact audit JSON projection if payload size becomes a concern.

## 2026-06-09 Autonomous Engineering Pass 11

### What was wrong

- Audit output existed only as Markdown, so downstream tools would need to parse human-readable tables and bullets.
- Compact audit improved terminal readability but still was not a stable machine contract.

### Why it mattered

- Route evidence and priority rationale are useful for integrations, regression checks, and external review workflows.
- Structured audit output reduces coupling to Markdown formatting and makes future automation safer.

### What changed

- Added `--format audit-json` to `scripts/score_route.py`.
- Added `audit_payload()` and `audit_item()` to emit structured audit data with schema version, counts, route summary, minimum path, P1 decisions, P4 defer decisions, route correction, warnings, evidence refs, and evidence rationales.
- Added tests for structured audit JSON and role-specific audit JSON evidence preservation.
- Updated README and `SKILL.md` with the structured audit command.

### Expected impact

- Integrations can consume audit data without scraping Markdown.
- Audit output now has both human-readable and machine-readable forms.
- AI PM and Backend AI evidence paths are protected in structured audit output.

### Risks

- `audit_schema_version` is new and only at version 1; future schema changes need explicit versioning discipline.
- Structured audit currently duplicates rationale text from the route model, increasing JSON payload size.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 32 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit-json`: generated schema version 1 with minimum path, P1 decisions, and P4 defer decisions.
- `python scripts/score_route.py --input examples/ai-pm-student.json --format audit-json`: preserved `product_metrics` evidence for the AI PM route.
- `python scripts/score_route.py --input examples/backend-ai-student.json --format audit-json`: preserved `backend_service` evidence for the Backend AI route.

### Remaining weaknesses

- Audit JSON has no separate JSON Schema file.
- Evidence entries still do not include external citations or timestamps.
- Large audit payloads may be verbose for small integrations.

### Next priorities

- Add a lightweight `assets/audit_schema.json` or repository contract checks for audit payload shape.
- Add optional citation/source/timestamp metadata to evidence sources.
- Consider a compact JSON audit projection if payload size matters.

## 2026-06-09 Autonomous Engineering Pass 10

### What was wrong

- Full audit output was useful but wide, making it harder to review in narrow terminals.
- Audit coverage was centered on the weak LLM internship example, leaving AI Product Manager and Backend AI audit behavior less protected.

### Why it mattered

- Audit mode is meant to make prioritization decisions reviewable. If it is hard to scan, maintainers are less likely to use it.
- Role-specific audit regressions could hide broken evidence routing for product or backend paths even when the generic audit test passed.

### What changed

- Added `--audit-style compact` for concise audit output.
- Added `compact_audit_report()` with minimum path, top P1 checks, defer checks, and warning count.
- Added AI Product Manager audit coverage for `product_metrics`.
- Added Backend AI audit coverage for `backend_service`.
- Updated README and `SKILL.md` with compact audit usage.

### Expected impact

- Maintainers can choose full evidence tables or compact terminal-friendly audit output.
- Audit contract coverage now spans weak LLM internship, AI Product Manager, and Backend AI examples.
- The default Markdown route remains unchanged.

### Risks

- Compact audit intentionally omits full rationale text, so it is best for scanning rather than deep review.
- Audit formatting is still plain Markdown and may need further refinement if users consume it in strict table renderers.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 30 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit --audit-style compact`: generated compact audit output.
- `python scripts/score_route.py --input examples/ai-pm-student.json --format audit`: generated product evidence audit output.
- `python scripts/score_route.py --input examples/backend-ai-student.json --format audit`: generated backend evidence audit output.

### Remaining weaknesses

- Evidence entries still do not include external citations or timestamps.
- Compact audit is not available as JSON.
- Audit coverage is still line/assertion based rather than full snapshot based.

### Next priorities

- Add citation/source/timestamp metadata if market-calibration requirements increase.
- Add a JSON audit mode if downstream integrations need audit data without parsing Markdown.
- Consider role-specific audit snapshots if wording stability becomes important.

## 2026-06-09 Autonomous Engineering Pass 9

### What was wrong

- Evidence metadata was present in JSON output, but there was no concise CLI report for reviewing why the route chose P1 items or deferred P4 items.
- Maintainers had to inspect raw JSON manually to audit route-model evidence.

### Why it mattered

- The skill's core promise is prioritization. Priority decisions need a human-readable audit trail, especially when route weights or evidence references change.
- A dedicated audit report reduces the chance that evidence metadata becomes write-only data.

### What changed

- Added `--format audit` to `scripts/score_route.py`.
- Added `audit_report()` with route-model evidence counts, minimum-path evidence, P1 decision audit, P4 defer audit, and route risks.
- Added `test_audit_output_explains_priority_evidence` to lock the audit report contract.
- Updated README and `SKILL.md` with the audit command.

### Expected impact

- Maintainers can review priority and defer rationale without reading raw JSON.
- User-facing Markdown remains unchanged, preserving the nine-section route contract.
- Evidence metadata is now visible in both machine-readable JSON and human-readable audit output.

### Risks

- Audit output is intended for maintainers/debugging, not as the default user-facing report.
- Audit rows can become wide because evidence rationales are intentionally explicit.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 27 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format audit`: generated the audit report with evidence sources, minimum path evidence, P1 audit, and P4 defer audit.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format markdown`: preserved the existing nine-section route output.

### Remaining weaknesses

- Audit output does not yet include external citations or timestamps.
- Audit output is not snapshot-tested across AI PM and Backend AI examples.
- Long evidence descriptions may be verbose in narrow terminals.

### Next priorities

- Add role-specific audit tests for AI PM and Backend AI.
- Add optional source/citation fields if current-market calibration becomes required.
- Consider a compact audit mode if terminal readability becomes a problem.

## 2026-06-09 Autonomous Engineering Pass 8

### What was wrong

- `route_model.json` had structural validation, but skill weights still lacked an explicit evidence trail.
- A maintainer could change a skill's role relevance or priority assumptions without tying the change to a reviewable hiring signal.

### Why it mattered

- The route model is the decision surface users rely on. Weight changes should be auditable, not just syntactically valid.
- Evidence references make future changes easier to review and reduce the risk of arbitrary-seeming recommendations.

### What changed

- Added top-level `evidence_sources` to `assets/route_model.json`.
- Added `evidence_refs` to every skill so each skill now points to hiring, interview, project, product, service, communication, or opportunity-cost rationale.
- Extended runtime route-model validation to reject missing evidence references and unknown evidence source ids.
- Extended repository contract tests with evidence-source coverage and negative loader tests for missing/unknown evidence references.
- Exposed top-level `evidence_sources` and per-skill `evidence_refs` in JSON analysis output while leaving Markdown output unchanged.
- Updated README and `SKILL.md` resource descriptions.

### Expected impact

- Route-model edits now require both structural correctness and a visible evidence rationale.
- The scorer remains deterministic because evidence metadata is additive and does not change scoring behavior.
- Future reviewers can inspect why a skill is present or weighted without reading scoring code.

### Risks

- Evidence references are still internal rationale labels, not live market citations.
- The current tests verify evidence linkage, not the external truth of each rationale.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 26 tests passed.
- `python -m json.tool assets/route_model.json`: route model parses as JSON.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format json`: generated the expected LLM intern route.
- `python -m project_guardian . --history-dir reports/history --format progress`: unavailable, `No module named project_guardian`.

### Remaining weaknesses

- Evidence labels do not yet include external citations or timestamps.
- Semantic weight calibration still depends on manual review.

### Next priorities

- Add role-specific semantic tests for expected evidence coverage.
- Consider adding source/citation fields if the skill evolves toward current-market calibration.

## 2026-06-09 Autonomous Engineering Pass 7

### What was wrong

- Role aliases, role labels, skill weights, role seeds, and project playbooks were embedded directly in `scripts/score_route.py`.
- Adding or changing a supported route required editing a large Python file, increasing regression risk and making content review harder.
- Repository contract tests did not verify skill/role cross-references independently of the scorer.

### Why it mattered

- The route model is the product's main decision surface. Keeping it mixed with code makes role expansion slower and easier to break.
- A typo in a seed skill or missing role weight could silently degrade route quality.

### What changed

- Added `assets/route_model.json` as the source of role aliases, labels, skills, project playbooks, and role seeds.
- Refactored `scripts/score_route.py` to load the route model and build `Skill` objects from data while preserving deterministic output behavior.
- Added route-model contract tests for JSON validity, supported role coverage, seed-skill references, required skill fields, positive effort/impact values, allowed stages, and alias consistency.
- Added no-dependency runtime route-model validation in the loader, including readable failures for unknown seed skills and incomplete role-weight coverage.
- Updated README and `SKILL.md` so maintainers know where to edit route data.

### Expected impact

- Future role or skill updates can be reviewed as data changes instead of mixed code/data edits.
- The test suite and loader now catch malformed route-model references before packaging or runtime use.
- The scorer remains deterministic and backward compatible with the existing examples and snapshots.

### Risks

- The model loader performs focused structural validation, not a full JSON Schema implementation.
- Route content is still manually curated; the next weak point is deeper validation of semantic quality, not only reference integrity.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 23 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format markdown`: generated the expected nine-section route.
- `python scripts/score_route.py --input examples/weak-ai-student.json --validate-only`: returned `valid: true`.
- `python scripts/score_route.py --input examples/ai-pm-student.json --format json`: generated the expected AI Product Manager route.
- `python scripts/score_route.py --input examples/backend-ai-student.json --format json`: generated the expected Backend AI Engineer route.
- `python -m project_guardian . --history-dir reports/history --format progress`: unavailable, `No module named project_guardian`.

### Remaining weaknesses

- `route_model.json` validation is structural; it does not yet verify the evidence quality behind every weight.
- The route model does not yet support market/source annotations per skill.
- Packaging and residual checks still need to be rerun after this pass.

### Next priorities

- Add optional evidence/source fields for skill weights.
- Add semantic review checks for skill weights and role-specific assumptions.
- Keep expanding representative examples only when a new supported role or scenario is added.

## 2026-06-09 Autonomous Engineering Pass 6

### What was wrong

- Fall-behind route correction had JSON tests but no Markdown snapshot coverage.
- The user-facing reroute contract could drift: behind detection, keep list, cut list, freeze-new-courses instruction, and project-scope reduction strategy.

### Why it mattered

- Dynamic route correction is one of the skill's differentiators.
- The Markdown output is the artifact users read; JSON-only tests do not protect the final reroute guidance.

### What changed

- Added `tests/snapshots/fall-behind-critical-lines.txt`.
- Added the `progress_update_template.json` scenario to the representative Markdown snapshot matrix.
- Updated README and repository contract tests to include the fall-behind snapshot.

### Expected impact

- Markdown snapshot coverage now spans weak AI internship, AI Product Manager, Backend AI Engineer, and fall-behind rerouting.
- Future changes that weaken dynamic route correction should fail tests before packaging.

### Risks

- Snapshot coverage remains line-based rather than full-document, so it protects the most important contract lines but not every sentence.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 19 tests passed.
- `quick_validate.py <skill-folder>`: Skill is valid.
- Fall-behind route inspection confirmed `Behind schedule detected: True`, keep/cut lists, freeze-new-courses action, and scope-reduction instruction.

### Remaining weaknesses

- Role and skill matrices remain embedded in Python.
- The schema remains descriptive rather than fully enforced.

### Next priorities

- Extract role/skill matrices into a data file.
- Add no-dependency schema conformance tests.

## 2026-06-09 Autonomous Engineering Pass 5

### What was wrong

- Markdown snapshot coverage protected only the weak LLM internship profile.
- AI Product Manager and Backend AI Engineer routes could drift without snapshot failure.
- The snapshot test name implied one profile even though representative coverage was the intended direction.

### Why it mattered

- The skill supports multiple target roles, and route logic differs materially by role.
- AI PM output should preserve product-case-study and metrics emphasis.
- Backend AI output should preserve Linux/backend-service/RAG/DS&A emphasis.

### What changed

- Added `tests/snapshots/ai-pm-student-critical-lines.txt`.
- Added `tests/snapshots/backend-ai-student-critical-lines.txt`.
- Generalized the Markdown snapshot test to run over weak AI, AI PM, and Backend AI examples.
- Updated README and repository contract tests to include the new snapshot files.

### Expected impact

- Representative Markdown contract coverage increased from 1 profile to 3 profiles.
- Future route changes are more likely to catch accidental role-specific regressions.
- The test suite now protects the three main user-facing route archetypes currently represented by examples.

### Risks

- Snapshot tests still check critical lines rather than complete documents. They are targeted regression gates, not exhaustive review.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 19 tests passed.
- AI PM route verification included `First move: Product case study for AI PM`, `Estimated readiness: about 8 focused week(s) for 56 route hour(s)`, and the expected cut list.
- Backend AI route verification included `First move: Linux + CLI basics`, `Backend API for AI app`, `FastAPI`, and the expected keep/cut lists.

### Remaining weaknesses

- Role and skill matrices remain embedded in Python.
- Snapshot coverage still does not cover fall-behind rerouting Markdown.
- The schema remains descriptive rather than fully enforced by a JSON Schema engine.

### Next priorities

- Add snapshot coverage for fall-behind route correction.
- Extract role/skill matrices into a data file.
- Add a no-dependency schema subset validator or explicit schema conformance tests.

## 2026-06-09 Autonomous Engineering Pass 4

### What was wrong

- Markdown route output only had broad section-presence tests.
- Critical output behavior, including first action, route estimate, section order, route item rows, and prior `current_projects` regression, could drift without a test failure.
- Project Guardian was requested when useful, but it is not installed in the current environment.

### Why it mattered

- The skill's main deliverable is Markdown. If its key contract drifts, users see degraded output even when JSON tests pass.
- Snapshot-style assertions provide a cheap regression gate for the most important user-facing route behavior.
- Recording unavailable quality tooling avoids treating an unrun gate as evidence.

### What changed

- Added `tests/snapshots/weak-ai-student-critical-lines.txt`.
- Added `tests/test_markdown_snapshot.py`.
- Added assertions for critical Markdown lines, section order, and the explicit-empty-projects regression.
- Updated README repository structure and repository contract tests to include snapshot files.

### Expected impact

- Future changes to route wording, ordering, or key recommendations are more likely to be caught before packaging.
- The test suite now covers JSON behavior, CLI validation, repository structure, and representative Markdown output.

### Risks

- The snapshot intentionally checks critical lines rather than the entire Markdown report. This avoids brittle tests but will not catch every wording change.

### Test and verification evidence

- `python -m project_guardian . --history-dir reports/history --format progress`: unavailable, `No module named project_guardian`.
- `python -m unittest discover -s tests -v`: 19 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --format markdown`: generated the route covered by the snapshot.

### Remaining weaknesses

- Role and skill matrices remain embedded in Python.
- The schema is descriptive and not enforced by a full JSON Schema engine.
- Snapshot coverage currently targets one representative profile only.

### Next priorities

- Add snapshot coverage for AI Product Manager and Backend AI Engineer profiles.
- Extract role/skill matrices into a data file.
- Consider a no-dependency JSON Schema subset validator.

## 2026-06-09 Autonomous Engineering Pass 3

### What was wrong

- There was no standalone way to validate a profile before generating a route.
- Integrations had no machine-readable profile schema.
- Input validation behavior existed inside route generation but was not exposed as a CLI workflow.

### Why it mattered

- Upstream tools need to fail fast on missing or invalid input before producing a long Markdown route.
- A schema makes expected profile shape explicit and reduces integration drift.
- Validation output gives concrete errors, warnings, profile flags, and capacity without mixing them into a full career plan.

### What changed

- Added `--validate-only` to `scripts/score_route.py`.
- Added `validate_profile()` returning `valid`, `errors`, `warnings`, input contract, role mapping, profile flags, and capacity.
- Added `assets/profile_schema.json`.
- Added regression tests for valid and invalid validation mode.
- Updated `SKILL.md`, `README.md`, and `references/input_contract.md`.

### Expected impact

- Integrators can run a cheap profile check before route generation.
- Invalid profile states are easier to diagnose and test.
- The skill is closer to a reusable tool rather than only a prompt bundle.

### Risks

- `assets/profile_schema.json` documents expected shape but the CLI does not yet enforce the full JSON Schema specification. The executable validator remains the source of truth for current behavior.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 15 tests passed.
- `python scripts/score_route.py --input examples/weak-ai-student.json --validate-only`: returned `valid: true`.
- `quick_validate.py <skill-folder>`: Skill is valid.

### Remaining weaknesses

- Role and skill matrices are still embedded in Python.
- Markdown output lacks snapshot tests.
- The schema is descriptive and not yet enforced by a JSON Schema engine.

### Next priorities

- Extract skill and role matrices into a data file.
- Add snapshot tests for Markdown output.
- Optionally add a JSON Schema validation command if dependency policy allows.

## 2026-06-09 Autonomous Engineering Pass 2

### What was wrong

- JSON files written with a UTF-8 BOM crashed the CLI with `JSONDecodeError`.
- Natural-language weekly study time values such as `10 hours/week` could not be parsed by numeric conversion.
- Invalid weekly study time values could silently fall into confusing downstream behavior instead of being reported as invalid input.

### Why it mattered

- Windows tooling commonly writes UTF-8 BOM files, so this was a realistic broken workflow.
- The skill explicitly accepts student-provided structured input, but students often write availability as prose.
- Route capacity is a core correctness input; bad parsing can invalidate the weekly plan.

### What changed

- Changed profile loading to `utf-8-sig`.
- Added `coerce_weekly_hours()` and `parse_weekly_hours()` for numeric and natural-language weekly availability.
- Added `invalid_fields` to the input contract.
- Lower route confidence and add an explicit assumption when weekly study time is invalid.
- Added regression tests for BOM JSON, natural-language weekly hours, and invalid weekly hours.
- Updated README and input contract reference.

### Expected impact

- The CLI handles more realistic Windows and user-authored JSON inputs.
- Weekly plans are less likely to crash or silently use misleading capacity.
- The output makes invalid availability visible through input confidence and assumptions.

### Risks

- Range inputs such as `5-8 hours` use the lower bound to avoid overcommitting. This is conservative but may underuse capacity for users who reliably study near the upper bound.

### Test and verification evidence

- `python -m unittest discover -s tests -v`: 13 tests passed.
- `python scripts/score_route.py --input ..\..\work\messy-hours-profile.json --format json`: BOM JSON loaded successfully and parsed `10 hours/week` as 10.0 hours.
- `quick_validate.py <skill-folder>`: Skill is valid.

### Remaining weaknesses

- Timeline parsing still handles common English durations only; non-English duration strings should be normalized by Codex before calling the CLI.
- The CLI still uses embedded role and skill data rather than a separate editable data file.

### Next priorities

- Add a JSON schema or validation helper for complete profile validation.
- Extract the role/skill matrix from Python into a data file.
- Add snapshot tests for Markdown output.

## 2026-06-09 Autonomous Engineering Pass

### What was wrong

- Explicit empty structured fields, especially `current_projects: []`, were treated as missing context.
- The repository had no changelog, so autonomous maintenance work had no durable audit trail.
- Test runs could leave Python bytecode cache artifacts in the deliverable folder if verification was run without bytecode suppression.

### Why it mattered

- An empty project list is meaningful evidence: it should trigger "no project proof," not "missing context."
- A route optimizer should distinguish weak profile signals from incomplete input. Conflating them makes the diagnosis feel less trustworthy.
- Long-running engineering mode needs a clear record of changes, risks, verification, and next priorities.

### What changed

- Added `field_is_missing()` to separate absent fields from explicit empty lists.
- Updated input contract behavior so `current_projects: []` no longer appears as missing recommended context.
- Added a regression test for explicit empty project lists.
- Added `CHANGELOG.md` and included it in repository contract tests.
- Updated `README.md` repository structure to include `CHANGELOG.md` and both test files.

### Expected impact

- Cleaner diagnosis for weak-resume students who explicitly report having no projects.
- Better confidence labeling and less noisy "missing context" output.
- More maintainable autonomous improvement history.

### Risks

- Empty lists for recommended fields are now treated as explicit user-provided context. If a user accidentally leaves a template blank, Codex should still use judgment and ask for clarification when that field materially affects the route.

### Test and verification evidence

- Added/updated unit tests:
  - `test_input_contract_and_capacity_are_reported`
  - `test_required_files_exist`
- Verification completed:
  - `python -m unittest discover -s tests -v`: 11 tests passed.
  - `python scripts/score_route.py --input examples/weak-ai-student.json --format markdown`: output no longer reports `current_projects` as missing context.
  - `quick_validate.py <skill-folder>`: Skill is valid.

### Remaining weaknesses

- The CLI still uses a fixed internal skill catalog rather than loading role/skill data from an editable JSON or YAML reference.
- Weekly plan allocation is heuristic and does not yet model prerequisite completion at a fine-grained level.
- No packaging manifest or installer script is included beyond the Codex Skill folder structure.

### Next priorities

- Move skill and role matrices into a data file to make updates easier.
- Add a compact JSON schema for profile validation.
- Add snapshot tests for representative Markdown sections.

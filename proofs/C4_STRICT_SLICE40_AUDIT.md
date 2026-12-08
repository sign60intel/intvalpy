# C4-strict slice 40 — narrow audit (cross-binade neg-neg division)

Дата: 2026-12-08.
Тип: сороковой slice строгого пути C4 (cross-binade division, оба
операнда negative, положительный результат).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `fdba229` (slice 39 + CI-deviation note; slice 39 CI: Tests +
Proof ubuntu/windows зелёные, macOS infra-blocked).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeNegativeNormalDivision.lean : new (структура slice 14 + neg_div_neg_eq; rounding-ядро)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeNegativeNormalDivision
proofs/theorem_registry.json            : +1 теорема (146 → 147)
proofs/toolchain.json                   : +1 allowed claim (141 → 142)
proofs/theorem_manifest.json            : регенерация (147 теорем, 140 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_negative_normal_division_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (117 → 118)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE40_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE40_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–39 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока slice 14 с узким scope
  [slice14, slice15) + guard-ассёртами неизменности префикса/суффикса.
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов
  (с проверкой вхождений).
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeNegativeNormalDivision`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 14 скриптом; CASES те же
  (частное положительно при любых знаках — scaled не зависит от знаков);
  остаток проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 147, proof files 140.
- Registry: 147 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 142 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (118) == workflow.
- Live checker'ов/claims: 165 / 165 (164 + 1).
- `conclusion`-токен
  `exact_cross_binade_negative_normal_quotient_enclosed_by_binary64_floor_ceil`
  уникален (проверено grep'ом: ровно 1 вхождение).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeNegativeNormalDivision (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 208 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4577 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов (18 зеркальных + container-sign) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точное
  положительное частное (`−mL / −mR = mL / mR`), scaled-диапазон,
  positive контейнеры, оба неравенства.
- Знаки операндов НЕ влияют на scaled: частное магнитуд то же, что в
  slice 14; CASES переиспользуют slice 14 без пересчёта.
- Финал: `rw [hleft, hright, neg_div_neg_eq]` + `exact`.
- Знаки в тесте: операнды — дефолтный `sign=True` (negative), контейнеры —
  явный `sign=False`; мутации невалидны по паттерну, знаковых ловушек нет
  (проверено чтением). 19/19 с первого прогона.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign остатки, automatic
  policy F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 147
proof files           : 140 (Binary64CrossBinadeNegativeNormalDivision.lean)
toolchain claims      : 142 (141 + kernel.binary64_cross_binade_negative_normal_division.v1)
live checkers/claims  : 165 / 165 (164 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
GATE-3 strict         : BLOCKER (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

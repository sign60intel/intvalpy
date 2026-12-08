# C4-strict slice 38 — narrow audit (cross-binade neg-neg subtraction)

Дата: 2026-12-08.
Тип: тридцать восьмой slice строгого пути C4 (cross-binade subtraction,
оба операнда negative, отрицательный результат). Зеркало slice 37 по знакам
операндов.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `b49c9a8` (C4-strict slice 37, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeNegativeNormalSubtraction.lean : new (структура slice 37 + negative операнды; rounding-ядро)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeNegativeNormalSubtraction
proofs/theorem_registry.json            : +1 теорема (144 → 145)
proofs/toolchain.json                   : +1 allowed claim (139 → 140)
proofs/theorem_manifest.json            : регенерация (145 теорем, 138 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_negative_normal_subtraction_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (115 → 116)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE38_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE38_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–37 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока slice 37 с узким scope
  [slice37, slice19) + guard-ассёртами неизменности префикса/суффикса
  (урок инцидента slice 37 — scope проверять по фактической смежности).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов
  (после инцидента ниже — с проверкой свежести).
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeNegativeNormalSubtraction`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 37 скриптом; CASES —
  зеркало slice 12 по знакам; остаток проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 145, proof files 138.
- Registry: 145 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 140 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (116) == workflow.
- Live checker'ов/claims: 163 / 163 (162 + 1).
- `conclusion`-токен
  `exact_cross_binade_negative_normal_difference_enclosed_by_binary64_negative_floor_ceil`
  уникален (проверено grep'ом: ровно 1 вхождение).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeNegativeNormalSubtraction (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 206 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4537 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов (18 зеркальных + container-sign) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точная
  отрицательная разность (`−mL + mR = −(mL − mR)`), scaled-диапазон
  магнитудной разности, negative контейнеры, оба неравенства.
- Входные экспоненты несут только normal-ограничения (как в slice 12/37);
  вся сила — в checked scaled-диапазоне.
- Сборка с первой попытки.
- По ходу: устаревшая копия `proof_carrying.py` в dev-venv дала ImportError
  нового claim (копия делалась до финального применения скрипта);
  пересинхронизировано с проверкой счётчика вхождений. После фикса —
  19/19. Также по ходу перепроверена структура канона: suffix — 28 строк,
  `compiled_*` токены живут в `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS`
  (11 токенов); итого 39 — сходится с политикой canon-39.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign остатки, neg/neg
  multiplication/division, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 145
proof files           : 138 (Binary64CrossBinadeNegativeNormalSubtraction.lean)
toolchain claims      : 140 (139 + kernel.binary64_cross_binade_negative_normal_subtraction.v1)
live checkers/claims  : 163 / 163 (162 + 1)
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

# C4-strict slice 37 — narrow audit (cross-binade negative subtraction)

Дата: 2026-12-08.
Тип: тридцать седьмой slice строгого пути C4 (cross-binade subtraction,
positive operands, negative result). Зеркало slice 12 по знаку результата.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `0c96538` (C4-strict slice 36, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeNegativeSubtraction.lean : new (структура slice 36 + магнитудная разность; rounding-ядро)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeNegativeSubtraction
proofs/theorem_registry.json            : +1 теорема (143 → 144)
proofs/toolchain.json                   : +1 allowed claim (138 → 139)
proofs/theorem_manifest.json            : регенерация (144 теоремы, 137 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_negative_subtraction_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (114 → 115)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE37_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE37_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–36 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока slice 12: идентификаторы
  переименованы, non-claims подменены побайтовой копией тела slice 33
  (проверено программно: byte-identical), логика отзеркалена
  (positive шейпы операндов, магнитудная scaled, negative контейнеры).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeNegativeSubtraction`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Ядро применяется напрямую к магнитудной разности (как в slice 12, пара
  не переставляется — магнитуды симметричны): проверено чтением
  Lean-файла.
- Тестовый модуль сгенерирован из теста slice 12 скриптом; CASES зеркальные
  с пересчётом scaled (не blind swap — проверено вычислением: scaled=0/6);
  остаток проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 144, proof files 137.
- Registry: 144 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 139 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (115) == workflow.
- Live checker'ов/claims: 162 / 162 (161 + 1).
- `conclusion`-токен
  `exact_cross_binade_negative_difference_enclosed_by_binary64_negative_floor_ceil`
  уникален (проверено grep'ом: ровно 1 вхождение).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeNegativeSubtraction (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 205 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4517 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов (18 зеркальных + container-sign) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`false`/`false`), бит-паттерны, декоды, точная
  отрицательная разность (`mL − mR = −(mR − mL)`), scaled-диапазон
  магнитудной разности, negative контейнеры, оба неравенства.
- Входные экспоненты несут только normal-ограничения (как в slice 12);
  вся сила — в checked scaled-диапазоне.
- Отличие от slice 12 — знаки контейнеров и негация магнитудной разности;
  сборка с первой попытки.
- По ходу генерации Python: две неточные строки замен пойманы ассёртами
  скрипта до записи (лидирующий апостроф в split-литерале; docstring с
  `(positive result)`).
- ИНЦИДЕНТ И ВОССТАНОВЛЕНИЕ: первая версия скрипта брала transform-scope
  от slice 12 до slice 13, но между ними в файле лежат slice 19+ — замены
  (`sign = True`, negative шейпы, знаки в holds/dict) расползлись по чужим
  функциям диапазона. Поймано полным сьютом: 51 failure + 128 errors в
  соседних модулях (focused 5 модулей при этом был зелёным).
  Восстановление: `git checkout -- intvalpy/kernel/proof_carrying.py`
  (потеряны только slice-37 правки Python, остальное в других файлах),
  скрипт переписан на scope [slice12, slice19) со вставкой перед slice 19
  + guard-ассёрты неизменности префикса/суффикса + проверка отсутствия
  протечек в slice 19. После повторного применения: focused зелёный,
  соседние модули зелёные. Урок: transform-scope проверять по фактической
  смежности блоков, а не по номерам slice'ов; guard'ы неизменности
  остального файла — обязательны.
- Тесты нового модуля — 19/19 с первого прогона (на чистом применении).
- GATE-3 strict остаётся `BLOCKER`: negative-operand ориентации
  cross-binade вычитания, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 144
proof files           : 137 (Binary64CrossBinadeNegativeSubtraction.lean)
toolchain claims      : 139 (138 + kernel.binary64_cross_binade_negative_subtraction.v1)
live checkers/claims  : 162 / 162 (161 + 1)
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

# C4-strict slice 57 — narrow audit (same-binade positive subtraction, positive result)

Дата: 2026-12-09.
Тип: второй slice G-кластера (C4-остаток, ячейка G2 по
`proofs/C4_COVERAGE_MAP.md`): same-binade pos-pos sub pos-результат,
зеркало сл. 3.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `fecc777` (slice 56, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64PositiveSameBinadeSubtractionPositive.lean : new (рестейтмент принятого 3c2 без swap, мост — тождество)
proofs/lakefile.toml                    : +root kernel.Binary64PositiveSameBinadeSubtractionPositive (после сл.-3)
proofs/theorem_registry.json            : +1 теорема (163 → 164)
proofs/toolchain.json                   : +1 allowed claim (158 → 159)
proofs/theorem_manifest.json            : регенерация (164 теоремы, 157 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_positive_same_binade_subtraction_positive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (134 → 135)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE57_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE57_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–56 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 3 с узким scope
  [slice3, slice4) + guard-ассёртами (проверено: между сл. 3 и сл. 4
  нет других slice-маркеров; сл.-56 блок лежит перед 3c2-remainder, вне
  scope'а); вставка — только новый блок перед заголовком сл. 4.
- Якоря сл.-3 учтены явно: lower-5/upper-7 (conclusion-токен содержит
  `positive_negative_operand_difference`, правится отдельным шагом;
  после замены non-claims upper 7→6 — как в сл.-56); hyphen
  `negative positive-result subtraction` ×2 + split-строки
  `positive `/`negative subtraction fact` и
  `positive negative subtraction `/`certificate`; sign-rename ×5+5;
  `_binary64_negative_bits_shape` ×3 (helper-def в этом блоке НЕТ —
  живёт в сл. 1, повторение ошибки сл.-56 исключено чтением);
  swap-линии (`right − left` ×2, `right_bits[1] − left_bits[1]`,
  `left_bits[1] < right_bits[1]`) — по одному вхождению каждая.
- Генератор падал 5 раз на якорях до записи файла (upper 7→6,
  префикс-суффикс sanity: `shift_nonnegative_holds` — ложное срабатывание
  проверки `negative` (внутри `nonnegative`), header-фраза
  `negative-operand`; sign-mutation ×3 а не ×2 — третий
  `bits(2, 0, sign=False)` это binade-mismatch probe, знак НЕ меняется;
  строковый якорь claim/theorem — порядок замен; non-dict якорь —
  путаница proof_carrying vs test-файл) — файл правился только скриптом.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл написан вручную по образцу сл. 3 (рестейтмент 3c2 БЕЗ swap'а
  и БЕЗ wrapper-def'ов — `subtractionDownBits/UpBits` уже positive;
  мост — тождество, eup/edn rfl-леммы не нужны — прямое `exact`);
  проверка локально
  (`lake build kernel.Binary64PositiveSameBinadeSubtractionPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 3 скриптом; CASES —
  swap мантисс (валидность проверена фактом `difference_positive_holds`);
  знаковая ловушка input-flip инвертирована, output-flip сохранён;
  tight-probe и substituted-payloads swap'нуты; остаток проверен чтением.
  20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 164, proof files 157.
- Registry: 164-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 159 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (135) == workflow.
- Live checker'ов/claims: 182 / 182 (181 + 1).
- `conclusion`-токен
  `exact_positive_same_binade_difference_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- Non-claims: канон-39, побайтовое равенство телу сл. 55 проверено в
  генераторе (осознанное отличие от старого списка сл. 3 — см. SPEC §2).
- В новом блоке нет `_binary64_negative_bits_shape`;
  `negat` — только в канон-токенах (`nonnegative` отфильтрован),
  `negative` — только там же + header-фраза `negative-operand (slice 3)`.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64PositiveSameBinadeSubtractionPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 226 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4937 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + tight-enclosure probe) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `1 ≤ E ≤ 2044`, `1 ≤ F ≤ 2045`, `E = F + k`, знаки (`false`/`false`),
  бит-паттерны, строгий порядок мантисс, shifted-диапазон, positive
  контейнеры, оба неравенства.
- Знаковый мост — тождество; swap'а операндов нет (разность уже
  `mL − mR > 0`) — зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: G3/G4, G5/G6, G7a/G7b, policy выбора
  F, связь с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 164
proof files           : 157 (Binary64PositiveSameBinadeSubtractionPositive.lean)
toolchain claims      : 159 (158 + kernel.binary64_positive_same_binade_subtraction_positive.v1)
live checkers/claims  : 182 / 182 (181 + 1)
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
Следующий кандидат G-кластера — G3 (зеркало сл. 4).

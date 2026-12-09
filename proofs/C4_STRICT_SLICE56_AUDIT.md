# C4-strict slice 56 — narrow audit (same-binade positive addition)

Дата: 2026-12-09.
Тип: первый slice G-кластера (C4-остаток, ячейка G1 по
`proofs/C4_COVERAGE_MAP.md`): same-binade positive add, зеркало сл. 1.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `9c09ca2` (slice 55, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64PositiveSameBinadeAddition.lean : new (рестейтмент принятого 3c1 через decodeSigned_of_sign_false)
proofs/lakefile.toml                    : +root kernel.Binary64PositiveSameBinadeAddition (после сл.-1)
proofs/theorem_registry.json            : +1 теорема (162 → 163)
proofs/toolchain.json                   : +1 allowed claim (157 → 158)
proofs/theorem_manifest.json            : регенерация (163 теоремы, 156 файлов)
proofs/C4_COVERAGE_MAP.md               : new (карта остатка, измерение — вне slice-diff)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_positive_same_binade_addition_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (133 → 134)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE56_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE56_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–55 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 1 с узким scope
  [slice1, 3c2-facts) + guard-ассёртами (проверено: между сл. 1 и
  3c2-remainder нет других slice-маркеров; сл.-2 блок лежит дальше, вне
  scope'а); вставка — только новый блок перед 3c2-remainder.
- Якоря сл.-1 учтены явно: lower-5/upper-7 (conclusion-токен содержит
  `negative_sum`, правится отдельным шагом); hyphen `negative addition`
  ×5 + `negative-normal addition` ×2; sign-rename ×5+5; shared helper
  `_binary64_negative_bits_shape` (def внутри блока сл. 1!) — НЕ
  дублируется, из зеркала удалён, использования переведены на
  `_binary64_bits_shape` (проверено: 0 остатков, def-дубля нет).
- Генератор падал 4 раза на якорях до записи файла (upper 7→6 после
  замены non-claims; строковые якоря claim/theorem/other.v1 — порядок
  замен; sign-mutations ×2 а не ×1; docstring witness_payload) — файл
  правился только скриптом.
- Отдельный инцидент генератора тестов (не блока): строковые якоря
  claim/theorem/other.v1 уже переписаны глобальным rename — якоря
  переставлены до rename; sign-mutation ×2. Поймано ассёртами до записи.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл написан вручную по образцу сл. 1 (рестейтмент 3c1, мост —
  тождество `decodeSigned_of_sign_false` вместо `neg_*`; swap'а нет);
  проверка локально (`lake build kernel.Binary64PositiveSameBinadeAddition`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 1 скриптом; CASES те же;
  знаковая ловушка инвертирована; остаток проверен чтением. 19/19.
- `C4_COVERAGE_MAP.md` — отдельный измерительный артефакт (не часть
  slice-diff; baseline зафиксирован внутри).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 163, proof files 156.
- Registry: 163-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 158 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (134) == workflow.
- Live checker'ов/claims: 181 / 181 (180 + 1).
- `conclusion`-токен
  `exact_positive_sum_enclosed_by_binary64_positive_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- Non-claims: канон-39, побайтовое равенство телу сл. 55 проверено в
  генераторе (осознанное отличие от старого списка сл. 1 — см. SPEC §2).
- В новом блоке нет `_binary64_negative_bits_shape` и `inputs.get('output_exponent')`;
  `negat` — только в канон-токенах и фразе `negative-operand` заголовка.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64PositiveSameBinadeAddition (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 224 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4916 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов (18 зеркальных + floor/ceil-версия symmetry) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, `1 ≤ E ≤ 2044`,
  знаки (`false`/`false`), бит-паттерны, декоды, точная сумма,
  average-диапазон, positive контейнеры в E+1, оба неравенства.
- Знаковый мост — тождество (`decodeSigned_of_sign_false`); swap'а
  контейнеров нет — зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: G2–G7, policy выбора F, связь
  с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 163
proof files           : 156 (Binary64PositiveSameBinadeAddition.lean)
toolchain claims      : 158 (157 + kernel.binary64_positive_same_binade_addition.v1)
live checkers/claims  : 181 / 181 (180 + 1)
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
Следующий кандидат G-кластера — G2 (зеркало сл. 3).

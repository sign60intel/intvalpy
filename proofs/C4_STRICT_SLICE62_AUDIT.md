# C4-strict slice 62 — narrow audit (positive-normal zero difference, G7a)

Дата: 2026-12-10.
Тип: седьмой slice G-кластера (C4-остаток, ячейка G7a по
`proofs/C4_COVERAGE_MAP.md`): same pos-pos zero-difference, зеркало сл. 6.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `588511b` (slice 61, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64PositiveNormalZeroDifference.lean : new (зеркало сл.-6, positive operands)
proofs/lakefile.toml                    : +root kernel.Binary64PositiveNormalZeroDifference (после сл.-6)
proofs/theorem_registry.json            : +1 теорема (168 → 169)
proofs/toolchain.json                   : +1 allowed claim (163 → 164)
proofs/theorem_manifest.json            : регенерация (169 теорем, 162 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_positive_normal_zero_difference_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (139 → 140)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE62_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE62_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (38, набор сл. 6),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–61 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 6 с узким scope + guard-ассёртами;
  uppercase-идентификаторы и claim-def/__all__/registry-mapping добавлены
  отдельными точечными правками.
- Lean-файл написан вручную по образцу сл. 6; проверка локально
  (`lake build kernel.Binary64PositiveNormalZeroDifference`, exit 0,
  4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Тестовый модуль сгенерирован из теста сл. 6 скриптом; одна правка:
  invalid-input мутация `sign=False` → `sign=True` (иначе это валидный
  positive-контейнер, а не ошибка). 20/20 с первого прогона после правки.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 169, proof files 162.
- Registry: 169 теорем, новая — с `external_hypotheses = []`, allowed
  axioms и non-empty `excluded_claims` (38 токенов, порядок = spec,
  проверено программно).
- Toolchain: 164 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (140) == workflow.
- Live checker'ов/claims: 187 / 187 (186 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64PositiveNormalZeroDifference (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 230 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5041 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, знаковые
  bit-паттерны (`sign = false` на входах, `sign = false` на
  контейнерах), magnitude/signed-декоды, равенство мантисс, нулевая
  разность, канонический zero-контейнер `(0, 0)`, `kind = 'zero'`,
  `decodeSubnormal`-значения, оба неравенства — точные
  `Fraction`/`bool`-пересчёты.
- Алгебра: `mL − mL = 0` при равных экспоненте и мантиссе;
  `decodeSubnormal {sign:=false, exponent:=0, mantissa:=0} = 0`.
- Signed-zero семантика вне slice (`signed_zero_semantics` — non-claim);
  модель хранит только `Bool`/натуральные поля, `−0` не различается.
- GATE-3 strict остаётся `BLOCKER`: nonzero-разность в других
  конфигурациях, mixed-sign, signed-zero, cross-binade, связь с
  реальным `double`, G7b открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 169
proof files           : 162 (Binary64PositiveNormalZeroDifference.lean)
toolchain claims      : 164 (163 + kernel.binary64_positive_normal_zero_difference.v1)
live checkers/claims  : 187 / 187 (186 + 1)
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

Slice принят к push. GATE-3 strict НЕ пройден этим slice. Дальше:
CI-оракул на 3 ОС; затем G7b (mixed zero-sums, проектная точка) или
решение владельца об исключении. Level 3/4 не объявляется.

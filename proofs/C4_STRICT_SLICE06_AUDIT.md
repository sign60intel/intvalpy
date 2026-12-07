# C4-strict slice 6 — narrow audit (negative-normal zero difference)

Дата: 2026-12-08.
Тип: шестой slice строгого пути C4 (negative operands, subtraction,
точная нулевая разность).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `fae2b35` (slice 5, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64NegativeNormalZeroDifference.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64NegativeNormalZeroDifference
proofs/theorem_registry.json            : +1 теорема (108 → 109)
proofs/toolchain.json                   : +1 allowed claim (103 → 104)
proofs/theorem_manifest.json            : регенерация (109 теорем, 102 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_negative_normal_zero_difference_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (79 → 80)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE06_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE06_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 3c1–3c4/3d/3e и 1–5 не тронуты. KernelMathlib
НЕ тронут.

Non-claims slice 6 (38 токенов) = subtraction-база с
`division_support`, из которой удалён теперь покрытый
`binary64_zero_difference` и добавлены явные
`binary64_positive_result_difference`,
`binary64_negative_result_difference`, `signed_zero_semantics`.
Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64NegativeNormalZeroDifference`, exit 0,
  4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`; lint-предупреждение
  об unused simp-аргументе устранено).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 109, proof files 102.
- Registry: 109 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (38 токенов, порядок =
  spec).
- Toolchain: 104 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (80) == workflow.
- Live checker'ов/claims: 127 / 127 (126 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64NegativeNormalZeroDifference (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 170 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3818 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +19 тестов
(3798 → 3817) плюс 1 документационный (входит в 3818).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, знаковые
  bit-паттерны (`sign = true` на входах, `sign = false` на
  контейнерах), magnitude/signed-декоды, равенство мантисс, нулевая
  разность, канонический zero-контейнер `(0, 0)`, `kind = 'zero'`,
  `decodeSubnormal`-значения, оба неравенства — точные
  `Fraction`/`bool`-пересчёты; `sign=False` входы и неканонические
  выходные контейнеры отвергаются.
- Алгебра: `(−mL) − (−mL) = 0` при равных экспоненте и мантиссе;
  `decodeSubnormal {sign:=false, exponent:=0, mantissa:=0} = 0`.
  Нормальные floor/ceil контейнеры не могут представить ноль, поэтому
  используется принятый zero/subnormal decode — это явно зафиксировано
  в non-claims (`binary64_exact_subnormal`,
  `normal_subnormal_transition` остаются non-claim).
- Signed-zero семантика вне slice: `signed_zero_semantics` — non-claim;
  модель хранит только `Bool`/натуральные поля, `−0` не различается.
- Границы slice: неравные мантиссы → `equal_mantissas_hold = false` и
  reject; nonzero `difference_value` → reject; nonzero endpoint,
  неверный exponent/mantissa/kind → reject.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign (все операции),
  nonzero-разность в других конфигурациях, signed-zero, cross-binade,
  связь с реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 109
proof files           : 102 (Binary64NegativeNormalZeroDifference.lean)
toolchain claims      : 104 (103 + kernel.binary64_negative_normal_zero_difference.v1)
live checkers/claims  : 127 / 127 (126 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 7 (mixed-sign addition,
cross-binade или negative addition в других бинадах). Level 3/4 не
объявляется.

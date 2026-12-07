# C4-strict slice 4 — narrow audit (negative-normal multiplication)

Дата: 2026-12-08.
Тип: четвёртый slice строгого пути C4 (negative operands, multiplication).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `848c635` (slice 3, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64NegativeNormalMultiplication.lean : new
proofs/lakefile.toml                    : +root kernel.Binary64NegativeNormalMultiplication
proofs/theorem_registry.json            : +1 теорема (106 → 107)
proofs/toolchain.json                   : +1 allowed claim (101 → 102)
proofs/theorem_manifest.json            : регенерация (107 теорем, 100 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_negative_normal_multiplication_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (77 → 78)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE04_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE04_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, Level 3/4 closure-документов. Slices 3c1–3c4/3d/3e и 1–3
не тронуты. KernelMathlib НЕ тронут.

Non-claims slice 4 (32 токена) = список 3c3 (28) плюс явные
`binary64_negative_addition`, `binary64_negative_subtraction`,
`binary64_negative_division`, `mixed_sign_binary64_arithmetic`.
Порядок = spec, проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64NegativeNormalMultiplication`, exit 0,
  4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 107, proof files 100.
- Registry: 107 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (32 токена, порядок =
  spec).
- Toolchain: 102 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (78) == workflow.
- Live checker'ов/claims: 125 / 125 (124 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64NegativeNormalMultiplication (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 169 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3777 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +20 тестов
(3756 → 3776) плюс 1 документационный (входит в 3777).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `F + 1075 = 2E + k`, бит-паттерны (`sign = true` на входах,
  `sign = false` на контейнерах), magnitude/signed декоды,
  положительное произведение, output-свидетель, shifted
  significand-product range, контейнеры без swap, оба неравенства —
  точные `Fraction`/`bool`-пересчёты; `sign=False` входы и `sign=True`
  контейнеры отвергаются.
- Алгебра: `(−mL)·(−mR) = mL·mR > 0`; контейнеры — обычные positive
  floor/ceil magnitude-произведения, без sign flip. Проверка `hprod`
  в Lean — `ring`, в Python — прямое умножение magnitudes.
- Guard `shift ∈ [−3012, 1075]` зеркалит positive core; `shift >= 0`
  остаётся отдельным checked-фактом, как в 3c3.
- GATE-3 strict остаётся `BLOCKER`: mixed-sign multiplication, division,
  cross-binade, zero, связь с реальным `double` открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 107
proof files           : 100 (Binary64NegativeNormalMultiplication.lean)
toolchain claims      : 102 (101 + kernel.binary64_negative_normal_multiplication.v1)
live checkers/claims  : 125 / 125 (124 + 1)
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
CI-оракул на 3 ОС; затем C4-strict slice 5 (negative division или
mixed-sign addition). Level 3/4 не объявляется.

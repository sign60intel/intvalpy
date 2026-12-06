# C3-strict slice 1 — narrow audit (sin/cos period reduction)

Дата: 2026-12-06.
Тип: первый slice строгого пути C3 (WP-4-расширение).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `7fce70a` (C3-strict spike D3; CI green).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosPeriodReduction.lean : new (defs twoPiLo/twoPiHi,
                                              2 bound-леммы, theorem)
proofs/kernel/KernelMathlib.lean         : +import Real.Pi.Bounds (по правилу файла)
proofs/lakefile.toml                     : +root kernel.SinCosPeriodReduction
proofs/theorem_registry.json             : +1 теорема (94 → 95)
proofs/toolchain.json                    : +1 allowed claim (89 → 90)
proofs/theorem_manifest.json             : регенерация (95 теорем, 88 файлов)
doc/generate_proof_specs.py              : +section
doc/src/proof_specs.rst                  : регенерация
intvalpy/kernel/proof_carrying.py        : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py              : экспорт 4 символов
test/test_sin_cos_period_reduction_core.py : new (20 тестов)
test/test_generated_proof_specs.py       : +документационный контракт
test/test_proof_ci_workflow_contract.py  : PROOF_MODULES +1 (65 → 66)
test/test_theorem_manifest.py            : EXPECTED_CLAIMS +1
test/test_trusted_base.py                : expected claims +1
.github/workflows/proof.yml              : proof matrix +1 модуль
proofs/C3_STRICT_SLICE01_SPEC.md         : spec (new)
proofs/C3_STRICT_SLICE01_AUDIT.md        : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов;
  Cython-расширение не пересобиралось.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 95, proof files 88.
- Registry: 95 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 90 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (66) == workflow (контракт-тест).
- Live checker'ов/claims: 113 / 113 (112 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
focused unittest (6 модулей)    : Ran 178 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3536 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +19 тестов
(3517 → 3536) плюс 1 документационный (входит в 3536).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: period-bounds против
  фиксированных d20-литералов (сами литералы — заявлением теоремы,
  доказанным Mathlib `pi_gt_d20`/`pi_lt_d20`, как Mathlib-часть;
  checker пересчитывает применимость `q`, а не аксиому о π).
- Синус/косинус-равенства — Mathlib `sin_sub_int_mul_two_pi` /
  `cos_sub_int_mul_two_pi` (та же модель доверия, что `exp_eq_tsum`
  в slice 35).
- `n` любого знака (включая отрицательный и ноль) покрыт тестами;
  non-plain int (bool, SpoofInt, float, str, Fraction) отвергается.
- `global_argument_reduction` остаётся excluded: slice — только stripping
  целых периодов, не global reduction.
- НЕ заявлены: зелёность CI, enclosure на приведённом аргументе, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 95
proof files           : 88 (KernelMathlib.lean + SinCosPeriodReduction.lean)
toolchain claims      : 90 (89 + kernel.sin_cos_period_reduction.v1)
live checkers/claims  : 113 / 113 (112 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice принят к push (KernelMathlib-расширение — главный CI-риск:
новый транзитивный импорт Real.Pi.Bounds; Windows-кеш проверяется
proof job). Дальше: CI-оракул на 3 ОС; при зелени — slice 2 (симметрия
→ [-π/2, π/2]). Level 3/4 не объявляется.

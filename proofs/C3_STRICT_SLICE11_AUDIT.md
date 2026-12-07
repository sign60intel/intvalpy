# C3-strict slice 11 — narrow audit (sqrt tight full outward enclosure)

Дата: 2026-12-08.
Тип: одиннадцатый slice строгого пути C3 (tight full-range на sqrt).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `cb14f31` (slice 10, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/SqrtTightFullOutwardEnclosure.lean : new (scaling + tight bracket)
proofs/lakefile.toml                    : +root kernel.SqrtTightFullOutwardEnclosure
proofs/theorem_registry.json            : +1 теорема (119 → 120)
proofs/toolchain.json                   : +1 allowed claim (114 → 115)
proofs/theorem_manifest.json            : регенерация (120 теорем, 113 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_sqrt_tight_full_outward_enclosure_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (90 → 91)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE11_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE11_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
`sqrt_outward`, `sqrt_rational_witness`, `sqrt_outward_rounding`,
`sqrt_full_outward_enclosure`, `sqrt_tight_outward_enclosure`
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.SqrtTightFullOutwardEnclosure`, exit 0, 4609 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).
- Сборка с первой попытки: переиспользование `sqrt_scaling_reduction`
  (slice 9) и `sqrt_tight_bracket` (slice 10) без новых cast-проблем;
  переходы `3/2` через умножение на 2 (прецедент slice 10).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 120, proof files 113.
- Registry: 120 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов, порядок =
  spec, проверено программно).
- Toolchain: 115 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (91) == workflow.
- Live checker'ов/claims: 138 / 138 (137 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SqrtTightFullOutwardEnclosure (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 180 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4025 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 18 тестов
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: split `x = y·4^k`
  (shift ≤ 16), `x ≥ 1`, `1 ≤ y ≤ 4`, tight-комбинации
  `2^k·low/high` (ветка вычисляется из `y`), `inRange` — точные
  `Fraction`-пересчёты.
- Точное масштабирование: `sqrt x = 2^k·sqrt y` (slice 9);
  tight-ветка `[1, 3/2]`/`[3/2, 2]` (slice 10);
  `mul_le_mul_of_nonneg_left` с `2^k ≥ 0`.
- `global_argument_reduction` остаётся non-claim.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 120
proof files           : 113 (SqrtTightFullOutwardEnclosure.lean)
toolchain claims      : 115 (114 + kernel.sqrt_tight_full_outward_enclosure.v1)
live checkers/claims  : 138 / 138 (137 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

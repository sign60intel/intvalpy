# C3-strict slice 7 — narrow audit (exp full-range outward enclosure)

Дата: 2026-12-07.
Тип: седьмой slice строгого пути C3 (перенос full-range на exp).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `89d0673` (slice 6, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/ExpFullOutwardEnclosure.lean : new (doubling + full enclosure)
proofs/lakefile.toml                    : +root kernel.ExpFullOutwardEnclosure
proofs/theorem_registry.json            : +1 теорема (100 → 101)
proofs/toolchain.json                   : +1 allowed claim (95 → 96)
proofs/theorem_manifest.json            : регенерация (101 теорема, 94 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_exp_full_outward_enclosure_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (71 → 72)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE07_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE07_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
`exp_outward_rounding` (unit-ball claim) не тронут. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.ExpFullOutwardEnclosure`, exit 0, 4605 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 101, proof files 94.
- Registry: 101 теорема, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 96 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (72) == workflow.
- Live checker'ов/claims: 119 / 119 (118 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build ExpFullOutwardEnclosure (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 162 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3653 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +19 тестов
(3633 → 3652) плюс 1 документационный (входит в 3653).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: split `x = y·2^k`,
  `|y| ≤ 1`, Taylor/remainder, power-bracket, `inRange` — точные
  `Fraction`-пересчёты.
- Точное удвоение: `exp x = exp y^(2^k)` (`Real.exp_natCast_mul`);
  монотонность степени `pow_le_pow_left₀`; `0 ≤ lo_y` нужно для нижней
  границы, `0 < exp y` — для верхней.
- `doubling_shift_bounded` (`k ≤ 8`) — checker-only resource bound для
  точной степени; Lean-теорема общая по `k` (прецедент `endpoint_order`).
- НЕ заявлены: libm-style global reduction, compiled/IEEE-754/fenv,
  зелёность CI, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 101
proof files           : 94 (ExpFullOutwardEnclosure.lean)
toolchain claims      : 96 (95 + kernel.exp_full_outward_enclosure.v1)
live checkers/claims  : 119 / 119 (118 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС; при зелени — slice 8
(log full-range через `log x = log y + k·log 2`). Level 3/4 не
объявляется.

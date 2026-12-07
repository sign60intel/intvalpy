# C3-strict slice 8 — narrow audit (log full-range outward enclosure)

Дата: 2026-12-07.
Тип: восьмой slice строгого пути C3 (перенос full-range на log).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `493d123` (slice 7, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/LogFullOutwardEnclosure.lean : new (dyadic + full enclosure)
proofs/lakefile.toml                    : +root kernel.LogFullOutwardEnclosure
proofs/theorem_registry.json            : +1 теорема (101 → 102)
proofs/toolchain.json                   : +1 allowed claim (96 → 97)
proofs/theorem_manifest.json            : регенерация (102 теоремы, 95 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_log_full_outward_enclosure_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (72 → 73)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE08_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE08_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
`log_outward_rounding` (`[1, 2]` claim) не тронут. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.LogFullOutwardEnclosure`, exit 0, 4605 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу slice исправлены: разрыв `rw [Real.log_mul ...]` на две строки
  (второй аргумент парсился как отдельная команда) и deprecated
  `if_pos`/`if_neg` → `ite_eq_left`/`ite_eq_right`.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 102, proof files 95.
- Registry: 102 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 97 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (73) == workflow.
- Live checker'ов/claims: 120 / 120 (119 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build LogFullOutwardEnclosure (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 164 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3674 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +20 тестов
(3653 → 3673) плюс 1 документационный (входит в 3674).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: split `x = y·2^k`
  (отрицательные `k` — точные `Fraction(2)**k`), artanh-tail brackets
  при `y` и при `2` (дословно формулы свидетеля), sign-selected
  комбинации, `inRange` — точные `Fraction`-пересчёты.
- Точная dyadic-редукция: `log x = log y + k·log 2` (`Real.log_mul` с
  `y ≠ 0`, `2^k ≠ 0` через `zpow_ne_zero k`, `Real.log_zpow`); cast через
  `Rat.cast_mul`/`Rat.cast_zpow`.
- Знак `k`: при `0 ≤ k` нижняя использует `lo2`, верхняя `hi2`; при
  `k < 0` — наоборот (`mul_le_mul_of_nonpos_left`). Тест
  `test_negative_shift_uses_the_flipped_endpoint` фиксирует flip:
  ослабление `hi2` ломает нижнюю комбинацию.
- `dyadic_shift_bounded` (`|k| ≤ 32`) — checker-only resource bound;
  Lean-теорема общая по `k` (прецедент `endpoint_order`).
- НЕ заявлены: libm-style global reduction, compiled/IEEE-754/fenv,
  зелёность CI, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 102
proof files           : 95 (LogFullOutwardEnclosure.lean)
toolchain claims      : 97 (96 + kernel.log_full_outward_enclosure.v1)
live checkers/claims  : 120 / 120 (119 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

# C3-strict slice 9 — narrow audit (sqrt full-range outward enclosure)

Дата: 2026-12-08.
Тип: девятый slice строгого пути C3 (full-range на sqrt).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `142a67d` (WP-3 + WP-4 scoped re-confirmation, ACCEPTED).

## 1. Diff под аудитом

```text
proofs/kernel/SqrtFullOutwardEnclosure.lean : new (scaling + full enclosure)
proofs/lakefile.toml                    : +root kernel.SqrtFullOutwardEnclosure
proofs/theorem_registry.json            : +1 теорема (102 → 103)
proofs/toolchain.json                   : +1 allowed claim (97 → 98)
proofs/theorem_manifest.json            : регенерация (103 теоремы, 96 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_sqrt_full_outward_enclosure_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (73 → 74)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE09_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE09_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
`sqrt_outward_rounding` не тронут. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.SqrtFullOutwardEnclosure`, exit 0, 4605 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу slice: `Real.sqrt_mul` требует гипотезу о первом множителе —
  взят вариант `Real.sqrt_mul y_nn`; `ring` не закрывает `4^k = (2^k)^2`
  при переменном `k` — доказано через `pow_mul`; `4^k`-ветвь `Real.sqrt_mul`
  заменена корректным порядком аргументов.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 103, proof files 96.
- Registry: 103 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 98 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (74) == workflow.
- Live checker'ов/claims: 121 / 121 (120 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SqrtFullOutwardEnclosure (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 165 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3695 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +20 тестов
(3674 → 3694) плюс 1 документационный (входит в 3695).
По ходу тестов: ветвь `higher` (x=160, lo=12) вышла за дефолтный
limit=10 — шаги формата в тесте подняты до `STEPS=10**8` (limit=100).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: split `x = y·4^k`,
  `0 ≤ y`, square brackets `lo_y² ≤ y ≤ hi_y²`, scaled комбинации
  `2^k·lo_y` / `2^k·hi_y`, `inRange` — точные `Fraction`-пересчёты.
- Точное масштабирование: `sqrt x = 2^k·sqrt y` (`Real.sqrt_mul`,
  `4^k = (2^k)²` через `pow_mul`, `Real.sqrt_sq_eq_abs`).
- `1 ≤ x`, `1 ≤ y ≤ 4`, `k ≤ 16` — checker-only сужения (Lean-теорема
  общая по `y ≥ 0`, `k`; прецедент `endpoint_order` / shift bounds).
  `[0, 1]` покрыт принятым witness без масштабирования — зафиксировано
  в spec §2.
- НЕ заявлены: libm-style global reduction, compiled/IEEE-754/fenv,
  зелёность CI, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 103
proof files           : 96 (SqrtFullOutwardEnclosure.lean)
toolchain claims      : 98 (97 + kernel.sqrt_full_outward_enclosure.v1)
live checkers/claims  : 121 / 121 (120 + 1)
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

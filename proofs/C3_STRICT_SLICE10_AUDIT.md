# C3-strict slice 10 — narrow audit (sqrt tight outward enclosure)

Дата: 2026-12-08.
Тип: десятый slice строгого пути C3 (tight bracket на sqrt).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `42ed7e6` (C4-strict slice 15, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/SqrtTightEnclosure.lean : new (bracket + enclosure)
proofs/lakefile.toml                    : +root kernel.SqrtTightEnclosure
proofs/theorem_registry.json            : +1 теорема (118 → 119)
proofs/toolchain.json                   : +1 allowed claim (113 → 114)
proofs/theorem_manifest.json            : регенерация (119 теорем, 112 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_sqrt_tight_outward_enclosure_core.py : new (16 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (89 → 90)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE10_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE10_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
`sqrt_outward_rounding`, `sqrt_full_outward_enclosure` не тронуты.
KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.SqrtTightEnclosure`, exit 0, 4603 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу slice: `exact_mod_cast` напрямую не закрывает цели вида
  `(y:ℝ) ≤ 9/4` и `(3/2:ℝ) ≤ hi` при гипотезах `(9:ℚ)/4`; применён
  обход через умножение на 4/2 + `nlinarith`/`linarith`
  (прецедент — явные рациональные пересчёты, не доверие).
  `Real.sqrt_le_sqrt` требует явной формы `Real.sqrt_le_sqrt hle`
  (apply с неявными аргументами не унифицируется); `one_le_sqrt`
  закрывает левую границу `1 ≤ sqrt y`.
  `simp [h]` для `if_pos`/`if_neg` НЕ пригоден: simp-набор содержит
  `one_le_sqrt` и переписывает цель `1 ≤ sqrt y` в `1 ≤ y`
  (обнаружено локально, возвращён явный `rw [if_pos h]`/`rw [if_neg h]`).
  Остались deprecation-предупреждения `if_neg` (безвредны, build exit 0;
  прецедент — KernelMathlib import warnings).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 119, proof files 112.
- Registry: 119 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов, порядок =
  spec, проверено программно).
- Toolchain: 114 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (90) == workflow.
- Live checker'ов/claims: 137 / 137 (136 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SqrtTightEnclosure (локально) : exit 0 (4603 jobs)
focused unittest (5 модулей)    : Ran 177 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4006 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 16 тестов
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `1 ≤ y ≤ 4`,
  ветка `y ≤ 9/4`, концы `lo/hi`, `inRange` — точные
  `Fraction`-пересчёты; ветка вычисляется, а не доверяется.
- Точное разбиение: `Real.sqrt (9/4) = 3/2` через `(3/2)² = 9/4`
  и `Real.sqrt_sq`; монотонность `Real.sqrt_le_sqrt`.
- `global_argument_reduction` остаётся non-claim: full-range
  композиция tight-бракета с масштабированием slice 9 — отдельный
  кандидат (slice 11), не часть этого slice.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 119
proof files           : 112 (SqrtTightEnclosure.lean)
toolchain claims      : 114 (113 + kernel.sqrt_tight_outward_enclosure.v1)
live checkers/claims  : 137 / 137 (136 + 1)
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

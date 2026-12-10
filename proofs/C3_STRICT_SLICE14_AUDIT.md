# C3-strict slice 14 — narrow audit (exp tight full-range enclosure)

Дата: 2026-12-10.
Тип: четырнадцатый slice строгого пути C3 (WP-4, элементарные функции);
первый из остатка «exp/log tight», названного в SPEC slice 13.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `de88faa` (C3-strict slice 13, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/ExpTightFullOutwardEnclosure.lean : new (fixed branch + rounded computed endpoints)
proofs/lakefile.toml                    : +root kernel.ExpTightFullOutwardEnclosure
proofs/theorem_registry.json            : +1 теорема (170 → 171)
proofs/toolchain.json                   : +1 allowed claim (165 → 166)
proofs/theorem_manifest.json            : регенерация (171 теорема, 164 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + branch helper + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_exp_tight_full_outward_enclosure_core.py : new (23 теста)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (141 → 142)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE14_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE14_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, Level 3/4 closure-документов. Slices 1–13 не тронуты.
KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Проектное решение «tight = фиксированный branch-бракет + округление
  вычисленных концов» зафиксировано в SPEC §1 (семантика, оставленная
  открытой в slice 13, теперь определена).
- Lean-файл: 4-веточный branch, `exp_half_bounds`, `exp_neg_one_bounds`,
  `exp_neg_half_bounds`, `exp_tight_bracket`, full-range теорема.
  Узкий импорт `Mathlib.Analysis.Complex.ExponentialBounds` (не
  umbrella `Mathlib`; tripwire проходит). Ловушка `Real.exp (-1/2)` ↔
  `(-1)/2` решена явным `show`; без неё — whnf-timeout (зафиксировано).
- Локальная сборка: `lake build kernel.ExpTightFullOutwardEnclosure`,
  exit 0, 4613 jobs; `sorry/admit/axiom/unsafe` — 0.
- Python-блок вставлен перед маркером slice 8 (log full), использует
  уже определённые `_exp_witness_rational`, `_exp_witness_order`,
  `_exp_full_shift`, `_format_limit`.
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Тестовый модуль: 23 теста; одна правка после первого прогона
  (tamper `lower_power = 1` совпадал с корректным значением branch 3).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 171, proof files 164.
- Registry: 171 теорема, новая — `external_hypotheses = []`, allowed
  axioms, `excluded_claims` = 7 токенов (порядок = spec, проверено
  программно).
- Toolchain: 166 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (142) == workflow.
- Live checker'ов/claims: 189 / 189 (188 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build ExpTightFullOutwardEnclosure (локально) : exit 0 (4613 jobs)
focused unittest (5 модулей)    : Ran 236 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5086 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `x`, `y`, `k`,
  split `x = y·2^k`, `|y| ≤ 1`, branch-концы и `inRange` — точные
  `Fraction`/`bool`-пересчёты; концы не принимаются на веру.
- Branch-бракет доказан из Mathlib-оценок `e` и half-angle identity;
  не является новой аксиомой или внешней гипотезой.
- Округление `roundDown`/`roundUp` — принятая bounded-модель Stage 3;
  overflow не заявляется: `inRange` — явная гипотеза.
- Non-claims: 7 токенов, те же что у slice 7; `transcendental_operations`
  и `global_argument_reduction` остаются (домен ограничен rational
  split + branch, не libm-global-reduction).
- GATE-3 strict остаётся `BLOCKER`: log tight, strict C5/C9, compiled
  conformance открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 171
proof files           : 164 (ExpTightFullOutwardEnclosure.lean)
toolchain claims      : 166 (165 + kernel.exp_tight_full_outward_enclosure.v1)
live checkers/claims  : 189 / 189 (188 + 1)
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

Slice принят к push. Дальше: CI-оракул на 3 ОС; затем log tight
(slice 15) по плану SPEC §7. Level 3/4 не объявляется.

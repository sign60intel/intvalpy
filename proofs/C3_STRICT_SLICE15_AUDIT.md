# C3-strict slice 15 — narrow audit (log tight full-range enclosure)

Дата: 2026-12-10.
Тип: пятнадцатый slice строгого пути C3 (WP-4, элементарные функции);
второй из остатка «exp/log tight», названного в SPEC slice 13.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `6d4a7d4` (C3-strict slice 14, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/LogTightFullOutwardEnclosure.lean : new (fixed branch + rounded computed endpoints)
proofs/lakefile.toml                    : +root kernel.LogTightFullOutwardEnclosure
proofs/theorem_registry.json            : +1 теорема (171 → 172)
proofs/toolchain.json                   : +1 allowed claim (166 → 167)
proofs/theorem_manifest.json            : регенерация (172 теоремы, 165 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + branch helper + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_log_tight_full_outward_enclosure_core.py : new (24 теста)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (142 → 143)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE15_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE15_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, Level 3/4 closure-документов. Slices 1–14 не тронуты.
KernelMathlib НЕ тронут (узкий импорт `Mathlib.Analysis.Complex.ExponentialBounds`).

## 2. N1 — diff и чистое дерево

- Проектное решение «tight = фиксированный branch-бракет + округление
  вычисленных концов» зафиксировано в SPEC §1 (семантика из slice 13).
- Lean-файл: 2-веточный branch, `log_two_tight_bounds`,
  `log_three_halves_bounds`, `log_tight_bracket`,
  `log_tight_full_outward_enclosure`. Узкий импорт
  `Mathlib.Analysis.Complex.ExponentialBounds`. Ловушки:
  - `Real.log (2 * 3/2)` переписывался глобально и ломал RHS; решено
    через `conv_lhs => rw [h3]`.
  - строгая верхняя граница `log(3/2)` требует
    `Real.log_lt_sub_one_of_pos` (не нестрогий `log_le_sub_one_of_pos`).
  - `log 1 = 0` нужен явно для нижней границы ветки `[1, 3/2]`.
  - `↑(693/1000 : ℚ)` не совпадал с `(693/1000 : ℝ)` при `exact_mod_cast`;
    решено через `norm_num [logTightLow2] at h ⊢`.
- Локальная сборка: `lake build kernel.LogTightFullOutwardEnclosure`,
  exit 0, 4613 jobs; `sorry/admit/axiom/unsafe` — 0.
- Python-блок вставлен перед маркером slice 9 (sqrt full), использует
  уже определённые `_log_artanh_tail_witness_rational`,
  `_log_artanh_tail_witness_order`, `_log_full_shift`, `_format_limit`.
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Тестовый модуль: 24 теста; 24/24 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 172, proof files 165.
- Registry: 172 теорема, новая — `external_hypotheses = []`, allowed
  axioms, `excluded_claims` = 7 токенов (порядок = spec, проверено
  программно).
- Toolchain: 167 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (143) == workflow.
- Live checker'ов/claims: 190 / 190 (189 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build LogTightFullOutwardEnclosure (локально) : exit 0 (4613 jobs)
focused unittest (5 модулей)    : Ran 238 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5111 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `x`, `y`, `k`,
  split `x = y·2^k`, `0 < x`, `1 ≤ y ≤ 2`, branch-концы, sign-selected
  combined концы и `inRange` — точные `Fraction`/`bool`-пересчёты.
- `log (3/2) ≥ 3/10` доказан из `exp 1 < 3` и `log 2 < 7/10`,
  не из численного доверия.
- `log 2` фиксируется рациональным бракетом `[693/1000, 7/10]` из
  Mathlib-оценок.
- Округление `roundDown`/`roundUp` — принятая bounded-модель Stage 3;
  overflow не заявляется: `inRange` — явная гипотеза.
- Non-claims: 7 токенов, те же что у slice 8; `transcendental_operations`
  и `global_argument_reduction` остаются.
- `machine_checked_transcendental_theorems` (системный уровень) не снят.
- GATE-3 strict остаётся `BLOCKER`: governance и compiled conformance
  открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 172
proof files           : 165 (LogTightFullOutwardEnclosure.lean)
toolchain claims      : 167 (166 + kernel.log_tight_full_outward_enclosure.v1)
live checkers/claims  : 190 / 190 (189 + 1)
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

Slice принят к push. Дальше: CI-оракул на 3 ОС; затем WP-4 elementary
completeness / governance по `machine_checked_transcendental_theorems`.
Level 3/4 не объявляется.

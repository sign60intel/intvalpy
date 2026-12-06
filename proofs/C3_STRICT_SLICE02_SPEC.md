# C3-strict slice 2 — sin/cos symmetry reduction (spec)

Дата: 2026-12-06.
Baseline: `8f9c481` (slice 1 fixup-цепочка зелёная на 3 ОС;
`LEAN_VERDICT_GREEN` для slice 1).
Второй proof slice строгого пути C3: сведение period-stripped аргумента
(`|r| ≤ q/2`) в первичный интервал `[-π/2, π/2]`.

## 1. Что уже есть (измерено, не предполагается)

Slice 1 даёт рациональные `r`, `q` с `twoPiLo ≤ q ≤ twoPiHi`,
`r = x − n·q`, `|r| ≤ q/2` и residual-рамку. Mathlib покрывает симметрии
(проверено grep в spike): `sin_pi_sub`, `cos_pi_sub`, `sin_sub_pi`,
`cos_sub_pi` и липшицевы оценки `abs_sin_sub_sin_le`,
`abs_cos_sub_cos_le`.

**Не доказано**: machine-checked перевод `r` в `s ∈ [-π/2, π/2]` с
рациональной ошибкой, знаками ветвей и выходной рамкой.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosSymmetryReduction.lean`:
- `symmDelta : ℚ := (twoPiHi − twoPiLo) / 2` (половина d20-ширины);
- теорема `sin_cos_symmetry_reduction`:

```text
r s q : ℚ, k : ℕ, twoPiLo ≤ q ≤ twoPiHi, k ≤ 2,
s = (k=0 ? r : k=1 ? q/2−r : q/2+r),
quality: (k=0 → |r| ≤ q/4) ∧ (k=1 → q/4<r≤q/2) ∧ (k=2 → −q/2≤r<−q/4)
────────────────────────────────────────────────────────────
∃ ds dc, |ds|,|dc| ≤ symmDelta ∧
  sin r = σs(k)·(sin s + ds) ∧ cos r = σc(k)·(cos s + dc) ∧ |s| ≤ q/4,
  σs = (+1,+1,−1), σc = (+1,−1,−1)
```

Доказательство: `obtain rfl|rfl|rfl` по `k ≤ 2` (через `omega`),
`if`-ветви чистятся `simp` **только на гипотезах** (гол держит форму
через `show` — иначе `simp` реструктурирует `Exists` в `And`, баг найден
и исправлен локально); ветви закрываются Mathlib-симметриями +
Липшиц + `ring`/`linarith`/`exact_mod_cast`. Без `sorry`/`admit`/`axiom`.

### Python

- `SIN_COS_SYMMETRY_REDUCTION_CLAIM = 'kernel.sin_cos_symmetry_reduction.v1'`.
- `_SYMMETRY_SPEC` (`external_hypotheses = ()`, 8 checked facts).
- `sin_cos_symmetry_reduction_facts`: точный `Fraction`-пересчёт
  period-bounds, case (`_symmetry_case`: strict nonneg int),
  case-уравнения, per-case quality и независимого output-range
  `|s| ≤ q/4`.
- `check_sin_cos_symmetry_reduction_proof` + запись в
  `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 96.
- `proofs/toolchain.json`: +1 allowed claim, 90 → 91.
- `proofs/lakefile.toml`: root `kernel.SinCosSymmetryReduction`.
- manifest и `doc/src/proof_specs.rst` регенерированы.
- `KernelMathlib.lean`: +`import Trigonometric.Bounds`
  (по правилу файла; CI-риск — Windows-кеш).

### Тесты

`test/test_sin_cos_symmetry_reduction_core.py` (21 тест): экспорт,
spec, trusted-base, все три ветви (k=0: r=1/2; k=1: r=2; k=2: r=−2),
отрицательные (period-bounds, case-range, case-equation, quality,
output-range, count-тип, wire hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded — это симметрия внутри `[-π, π]`, не global reduction).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет enclosure на приведённом `s` (следующие slices:
  монотонный кусок + outward enclosure) и НЕ является series-оценкой.

## 4. Дальнейший шаг (после зелёного CI)

Slice 3: монотонный enclosure на `[-π/2, π/2]` (кусочная монотонность +
`alternating_tail` для `|s| ≤ 1` + грубая рамка `±1` вне unit-ball).
Затем композиция slice 1+2+3 с outward-моделью.

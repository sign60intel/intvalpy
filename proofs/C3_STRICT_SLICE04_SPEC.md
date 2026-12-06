# C3-strict slice 4 — full sin/cos outward enclosure (spec)

Дата: 2026-12-06.
Baseline: `047091d` (slice 3 зелёный на 3 ОС; `LEAN_VERDICT_GREEN`).
Четвёртый proof slice строгого пути C3: композиция period stripping
(slice 1), symmetry reduction (slice 2), primary enclosure (slice 3) и
bounded directed-rounding модели (`OutwardRounding.lean`) — полный
strict-C3 enclosure для `Real.sin`/`Real.cos` на всей рациональной прямой.

## 1. Что уже есть (измерено, не предполагается)

- `sin_cos_period_reduction` (slice 1): `sin x = sin (x − n·2π)`,
  `cos x = cos (x − n·2π)` + residual `|(x − n·2π) − r| ≤ |n|·(twoPiHi − twoPiLo)`.
- `sin_cos_symmetry_reduction` (slice 2): `sin r = σ_k·(sin s + ds)`,
  `cos r = τ_k·(cos s + dc)`, `|ds|, |dc| ≤ symmDelta`.
- `sin_cos_primary_enclosure` (slice 3): точные alternating-tail brackets
  на `|s| ≤ 1`, грубая рамка `±1` снаружи.
- `roundDown_le` / `le_roundUp` (`OutwardRounding.lean`): направленное
  округление вниз/вверх при `inRange`.

**Не доказано**: enclosure `sin`/`cos` для произвольного рационального `x`
с явными outward-концами.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosFullOutwardEnclosure.lean`, теорема
`sin_cos_full_outward_enclosure`:

```text
x q r s : ℚ, n : ℤ, k order : ℕ, 0 < order, format : RoundingFormat,
twoPiLo ≤ q ≤ twoPiHi, r = x − n·q, |r| ≤ q/2, k ≤ 2,
s = (k=0 ? r : k=1 ? q/2 − r : q/2 + r),
symm_qual (k=0: |r| ≤ q/4; k=1: q/4 < r ≤ q/2; k=2: −q/2 ≤ r < −q/4),
sin_lo/hi, cos_lo/hi : ℚ,
E = symmDelta + |n|·(twoPiHi − twoPiLo),
sin_lower / sin_upper / cos_lower / cos_upper  (см. ниже),
inRange format sin_lo/hi/cos_lo/hi
────────────────────────────────────────────────────────────
roundDown sin_lo ≤ sin x ≤ roundUp sin_hi ∧
roundDown cos_lo ≤ cos x ≤ roundUp cos_hi
```

Гипотезы-концы (дословно; `S`, `R` — суммы свидетеля с `|s|`, `C`, `Rc` —
с `|s|`, `NC`, `NRc` — с `−s`):

```text
|s| ≤ 1, s ≥ 0, k = 2 :  sin: −(S+R)−E ≤ … ,  −(S−R)+E ≥ …
|s| ≤ 1, s ≥ 0, k ≠ 2 :  sin:  (S−R)−E ≤ … ,   (S+R)+E ≥ …
|s| ≤ 1, s < 0, k = 2 :  sin:  (S−R)−E ≤ … ,   (S+R)+E ≥ …
|s| ≤ 1, s < 0, k ≠ 2 :  sin: −(S+R)−E ≤ … ,  −(S−R)+E ≥ …
|s| > 1               :  sin:      −1−E ≤ … ,      1+E ≥ …
|s| ≤ 1, s ≥ 0, k = 0 :  cos:  (C−Rc)−E ≤ … ,  (C+Rc)+E ≥ …
|s| ≤ 1, s ≥ 0, k ≠ 0 :  cos: −(C+Rc)−E ≤ … , −(C−Rc)+E ≥ …
|s| ≤ 1, s < 0, k = 0 :  cos: (NC−NRc)−E ≤ … , (NC+NRc)+E ≥ …
|s| ≤ 1, s < 0, k ≠ 0 :  cos:−(NC+NRc)−E ≤ … ,−(NC−NRc)+E ≥ …
|s| > 1               :  cos:      −1−E ≤ … ,      1+E ≥ …
```

(«…≤…» означает `sin_lo ≤ lower` для `sin_lower` и `upper ≤ sin_hi` для
`sin_upper`; аналогично cos.)

Доказательство: `by_cases |s| ≤ 1`; внутри — `by_cases 0 ≤ s`, затем
`k = 0/1/2`; для каждого листа — точный alternating-tail witness на `|s|`
(cos при `s < 0` идёт через `−s` + `Real.cos_neg`), transfer-Lipschitz
`|sin x − sin r| ≤ E_s`, `|cos x − cos r| ≤ E_s` и симметрийные ошибки
`|ds|, |dc| ≤ symmDelta`, сведение `linarith`; снаружи — грубая рамка
`−1 ≤ sin/cos ≤ 1`; финал — `roundDown_le`/`le_roundUp`. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Исправление знака в черновике постановки

Черновик slice 4 использовал `−(S−R)` для нижних концов в ветвях со
сменой знака (`k = 2` для sin; `k ≠ 0` для cos; `s < 0` для sin).
Это математически неверно: нижняя граница `σ·sin s` при `σ = −1` есть
`−(S+R)`, а не `−(S−R)`. Контрпример: `order = 1`, `s = 1/2`, `k = 2`,
`n = 0` даёт `−S+R ≈ −0.4792`, тогда как истинная нижняя граница
`−S−R ≈ −0.5208`; черновик допускал `sin_lo = −0.4793`, для которого
заключение ложно. Исправлены только нижние концы sign-flipped ветвей
(верхние уже были корректны); доказательство подтверждает
исправленную постановку.

### Python

- `SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.sin_cos_full_outward_enclosure.v1'`.
- `_FULL_OUTWARD_SPEC` (`external_hypotheses = ()`, 19 checked facts).
- `sin_cos_full_outward_enclosure_facts`: точный `Fraction`-пересчёт
  period bounds, `r = x − n·q`, `|r| ≤ q/2`, `s` и `symm_qual`, серий
  `S/R/C/Rc/NC/NRc`, `E = symmDelta + |n|·(twoPiHi − twoPiLo)`, четырёх
  концов и `inRange` для bounded format.
- `check_sin_cos_full_outward_enclosure_proof` + запись в
  `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 98.
- `proofs/toolchain.json`: +1 allowed claim, 92 → 93.
- `proofs/lakefile.toml`: root `kernel.SinCosFullOutwardEnclosure`.
- manifest (91 proof file, 98 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sin_cos_full_outward_enclosure_core.py` (21 тест): экспорт,
spec, trusted-base, 6 ветвей (case0_pos/case0_neg/case1/case2/
case0_outer/case0_n1), отрицательные (концы, transfer error, coarse
frame, period/case equations, period bounds, format range, order,
`period_multiple`, wire hardening, envelope, hash), документационный
контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет tight-монотонную рамку на кольце `(1, π/2]` (там `±1`;
  tightening — отдельный slice) и НЕ является series-оценкой вне ball.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Slice 5 (кандидат): tight-монотонная рамка на кольце `(1, π/2]` или
перенос той же outward-композиции на `exp`/`log`. Level 3/4 не
объявляется без отдельного решения владельца.

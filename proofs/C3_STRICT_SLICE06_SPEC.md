# C3-strict slice 6 — tight full outward enclosure (spec)

Дата: 2026-12-07.
Baseline: `b63a21e` (slice 5 зелёный на 3 ОС; `LEAN_VERDICT_GREEN`).
Шестой proof slice строгого пути C3: композиция tight-монотонного кольца
(slice 5) в полный outward enclosure (slice 4).

## 1. Что уже есть (измерено, не предполагается)

- Slice 1: period stripping + residual `|n|·(twoPiHi − twoPiLo)`.
- Slice 2: symmetry `sin r = σ_k(sin s + ds)`, `cos r = τ_k(cos s + dc)`,
  `|ds|,|dc| ≤ symmDelta`, `|s| ≤ q/4`.
- Slice 3: primary enclosure (in-ball series, coarse outer).
- Slice 4: full outward enclosure (coarse `±1` на `|s| > 1`).
- Slice 5: tight monotone ring `1 ≤ |s| ≤ piHalfLo`,
  `piHalfLo = twoPiLo/4 ≤ π/2`, brackets `[sin1_lo, 1]` / `[0, cos1_hi]`.
- `twoPiLo ≤ 2π` (slice 1), `roundDown_le`/`le_roundUp`.

**Не доказано**: full outward enclosure с tight ring вместо грубого `±1`
на outer-ветви.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosTightFullOutwardEnclosure.lean`, теорема
`sin_cos_tight_full_outward_enclosure`:

```text
x q r s : ℚ, n : ℤ, k order : ℕ, 0 < order, format : RoundingFormat,
twoPiLo ≤ q ≤ twoPiLo  (то есть q = twoPiLo),
r = x − n·q, |r| ≤ q/2, k ≤ 2,
s = (k=0 ? r : k=1 ? q/2 − r : q/2 + r), symm_qual,
sin1_lo/hi, cos1_lo/hi : ℚ  (witness-границы при 1),
sin_lo/hi, cos_lo/hi : ℚ,
E = symmDelta + |n|·(twoPiHi − twoPiLo),
sin_lower / sin_upper / cos_lower / cos_upper  (см. ниже),
inRange format sin_lo/hi/cos_lo/hi
────────────────────────────────────────────────────────────
roundDown sin_lo ≤ sin x ≤ roundUp sin_hi ∧
roundDown cos_lo ≤ cos x ≤ roundUp cos_hi
```

Endpoints:
- `|s| ≤ 1` — те же alternating-tail brackets, что в slice 4.
- `|s| > 1` — tight ring, с эффективным знаком симметрии:
  - sin lower: `(if k = 2 then −1 else if 0 ≤ s then sin1_lo else −1) − E`;
  - sin upper: `(if k = 2 then −sin1_lo else if 0 ≤ s then 1 else −sin1_lo) + E`;
  - cos lower: `(if k = 0 then 0 else −cos1_hi) − E`;
  - cos upper: `(if k = 0 then cos1_hi else 0) + E`.

(`k ≠ 2 ∧ 0 ≤ s` — эффективный знак sine: `+1`; `k = 0` — знак cosine: `+1`.)

Следует из `q = twoPiLo`: `|s| ≤ q/4 = piHalfLo`, поэтому outer-ветвь
`|s| > 1` целиком попадает в ring `1 < |s| ≤ piHalfLo`. Доказательство:
slices 1+2 (с `period_hi' : q ≤ twoPiHi`), `hs_hi` из `q ≤ twoPiLo`,
`by_cases |s| ≤ 1`; внутри — серии (как slice 4), снаружи — вызов
`sin_cos_monotone_ring_enclosure` + перенос ошибок `E_s`, `symmDelta`
и `linarith` по `k = 0/1/2` и знаку `s`. Без `sorry`/`admit`/`axiom`/
`unsafe`.

### Python

- `SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM =
  'kernel.sin_cos_tight_full_outward_enclosure.v1'`.
- `_TIGHT_FULL_SPEC` (`external_hypotheses = ()`, 23 checked facts).
- `sin_cos_tight_full_outward_enclosure_facts`: точный `Fraction`-пересчёт
  `q = twoPiLo`, `r`, `s`, `symm_qual`, endpoint-1 witnesses, in-ball
  brackets, tight ring brackets со знаком симметрии, `E`, четырёх концов
  и `inRange`.
- `check_sin_cos_tight_full_outward_enclosure_proof` + запись в
  `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 100.
- `proofs/toolchain.json`: +1 allowed claim, 94 → 95.
- `proofs/lakefile.toml`: root `kernel.SinCosTightFullOutwardEnclosure`.
- manifest (93 proof file, 100 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sin_cos_tight_full_outward_enclosure_core.py` (18 тестов):
экспорт, spec, trusted-base, 7 ветвей (in-ball pos/neg, ring pos/neg,
k=1/k=2 ring, transfer n=1), отрицательные (концы, endpoint-1 witnesses,
tight-vs-coarse lower, period, order, wire hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает slice 4 claim (остаётся с грубым `±1`); новый claim —
  отдельная tight-версия.
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: перенос той же tight-композиции на `exp`/`log`, либо
q-независимая tight-версия (с `piHalfLo` как отдельной гипотезой
checker'а). Level 3/4 не объявляется без отдельного решения владельца.

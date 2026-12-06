# C3-strict slice 3 — sin/cos primary enclosure (spec)

Дата: 2026-12-06.
Baseline: `5efa9f7` (slice 2 зелёный на 3 ОС; `LEAN_VERDICT_GREEN`).
Третий proof slice строгого пути C3: enclosure sin/cos на первичном
интервале `[-π/2, π/2]` (выход slice 2: `s`, `|s| ≤ q/4`).

## 1. Что уже есть (измерено, не предполагается)

- `sin_rational_witness_enclosure` / `cos_rational_witness_enclosure`
  (точные alternating-tail brackets; cos — только для `≥ 0`).
- Mathlib: `sin_pi_sub`, `cos_pi_sub`, `sin_sub_pi`, `cos_sub_pi`,
  `abs_sin_sub_sin_le`, `abs_cos_sub_cos_le` (slice 2);
  `neg_one_le_sin`, `sin_le_one`, `neg_one_le_cos`, `cos_le_one`.
- Slice 2 выдаёт `s` с `|s| ≤ q/4`.

**Не доказано**: machine-checked enclosure `sin`/`cos` на всём первичном
интервале с рациональными свидетелями.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosPrimaryEnclosure.lean`, теорема
`sin_cos_primary_enclosure`:

```text
s : ℚ, n : ℕ, 0 < n, sin_lo/hi, cos_lo/hi : ℚ,
sin_lower : sin_lo ≤ (if |s|≤1 then (if 0≤s then S(s)−R(s)
                                     else −(S(s)+R(s))) else −1),
sin_upper : (if |s|≤1 then (if 0≤s then S(s)+R(s)
                                     else −(S(s)−R(s))) else 1) ≤ sin_hi,
cos_lower : cos_lo ≤ (if |s|≤1 then (if 0≤s then C(s)−Rc(s)
                                     else C(−s)−Rc(−s)) else −1),
cos_upper : (if |s|≤1 then (if 0≤s then C(s)+Rc(s)
                                     else C(−s)+Rc(−s)) else 1) ≤ cos_hi
────────────────────────────────────────────────────────────
sin_lo ≤ sin s ∧ sin s ≤ sin_hi ∧ cos_lo ≤ cos s ∧ cos s ≤ cos_hi
```

где `S`/`R` — дословно суммы свидетелей (`|s|^(2m+1)/(2m+1)!`,
`s^(2m)/(2m)!`). Доказательство: `by_cases |s| ≤ 1` —
внутри композиция принятых witness-теорем (отрицательный cos идёт через
`−s` + `Real.cos_neg`), снаружи грубая рамка `±1`. Без `sorry`/`admit`/
`axiom`; `if_pos/if_neg` заменены на `ite_eq_left/ite_eq_right`
(deprecated-алиасы убраны до CI).

### Python

- `SIN_COS_PRIMARY_ENCLOSURE_CLAIM = 'kernel.sin_cos_primary_enclosure.v1'`.
- `_PRIMARY_SPEC` (`external_hypotheses = ()`, 10 checked facts).
- `sin_cos_primary_enclosure_facts`: точный `Fraction`-пересчёт серий
  (reuse `_sin/_cos_witness_*`), обеих ветвей и output-range `|s| ≤ q/4`
  (валидация входа из slice 2; Lean-гипотезой не является — прецедент
  `endpoint_order`).
- `check_sin_cos_primary_enclosure_proof` + запись в `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 97.
- `proofs/toolchain.json`: +1 allowed claim, 91 → 92.
- `proofs/lakefile.toml`: root `kernel.SinCosPrimaryEnclosure`
  (дубликат из отладочной правки убран).
- manifest и `doc/src/proof_specs.rst` регенерированы.

### Тесты

`test/test_sin_cos_primary_enclosure_core.py` (18 тестов): экспорт, spec,
trusted-base, 5 ветвей (in_pos/in_neg/zero/out_pos/out_neg),
отрицательные (series, sign-flip, coarse-frame, input-range, order,
wire hardening, envelope, hash), документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет tight-монотонную рамку на кольце `(1, π/2]` (там `±1`;
  tightening — отдельный slice) и НЕ является series-оценкой вне ball.

## 4. Дальнейший шаг (после зелёного CI)

Slice 4: композиция slices 1+2+3 с outward-моделью
(`roundDown`/`roundUp` поверх enclosure) — полный strict-C3 enclosure
для sin/cos на всей прямой.

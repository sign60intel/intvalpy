# C4-strict slice 3 — negative-normal subtraction, positive result (spec)

Дата: 2026-12-08.
Baseline: `60d4152` (C4-strict slice 2 зелёный на 3 ОС).
Третий slice строгого пути C4: outward для точной разности двух negative
normal binary64-паттернов в одном бинаде, положительный случай
(`mL < mR`). Дополняет slice 2, который закрывал неположительный случай
(`mR ≤ mL`).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slice 1: `decodeSigned`, знаковая симметрия сложения.
- C4-strict slice 2: negative subtraction при `mR ≤ mL`, sign-flip
  контейнеры со swap.
- WP-3 slice 3c2: positive subtraction core
  (`subtraction_scaled_nonneg`, `subtraction_scaled_le`,
  `subtractionDownBits/UpBits`) + slice 3b rounding.
- 3c1–3c4 покрывают только `sign = false` в одном бинаде.

**Не доказано**: zero difference (`mL = mR`); negative mul/div; mixed-sign;
cross-binade; связь с реальным `double`; positive-result для
mixed-sign/other binades.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64NegativeNormalSubtractionPositive.lean`:

```text
theorem binary64_negative_normal_subtraction_positive_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, E = F + k,
    left.sign = right.sign = true,
    left.exponent = right.exponent = E,
    left.mantissa < right.mantissa,
    2^52 ≤ (mR − mL)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left − decodeSigned right
  ∧ decodeSigned left − decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — positive `subtractionDownBits/UpBits` на переставленной
паре `(right, left)`, без отрицания (down держит magnitude floor, up —
magnitude ceil). Доказательство: подписанная разность
`(−mL) − (−mR) = mR − mL > 0`; прямой вызов accepted slice 3b на
`decodePositiveNormal right − decodePositiveNormal left`; `eup`/`edn`
связывают контейнеры; финал — `linarith`. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM =
  'kernel.binary64_negative_normal_subtraction_positive.v1'`.
- `_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_SPEC`
  (`external_hypotheses = ()`, 24 checked facts: зеркало 3c2 +
  `left/right_sign_negative` + `difference_positive_holds`).
- Facts: точный `Fraction`-пересчёт magnitude-декодов, подписанных
  декодов, положительной разности `mR − mL`, output-свидетеля, shifted
  range, положительных контейнеров без swap, обоих неравенств.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 106
  (`excluded_claims` = 33: список slice 2 без
  `binary64_positive_result_difference`, плюс
  `binary64_negative_result_difference` и `binary64_zero_difference`;
  порядок = spec).
- `proofs/toolchain.json`: +1 allowed claim, 100 → 101.
- `proofs/lakefile.toml`: root
  `kernel.Binary64NegativeNormalSubtractionPositive`.
- manifest (99 proof files, 106 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_negative_normal_subtraction_positive_core.py`
(20 тестов): зеркало CASES slice 2 с `mL < mR`, положительные
контейнеры без swap, tight-случай (`scaled = 2`),
`nonpositive_result_differences_are_rejected` и
`equal_mantissas_are_rejected` (границы slice), отрицательные (split,
endpoints, exponents, patterns incl. `sign=false` reject, output bits
со `sign=true` reject, wire hardening, envelope, hash),
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  zero difference, negative mul/div, mixed-sign, cross-binade,
  связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (33 excluded; добавлены явные маркеры
  `binary64_negative_result_difference` и `binary64_zero_difference`).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–2, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Slice 2 + slice 3 вместе покрывают same-binade negative subtraction для
всех ненулевых разностей с checked shifted range. Кандидат slice 4:
negative-normal multiplication (знак `+`, модули перемножаются) или
zero-difference boundary. Level 3/4 не объявляется без отдельного
решения владельца.

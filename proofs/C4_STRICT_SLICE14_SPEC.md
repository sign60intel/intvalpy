# C4-strict slice 14 — cross-binade division (spec)

Дата: 2026-12-08.
Baseline: `4d2e30d` (C4-strict slice 13 зелёный на 3 ОС).
Четырнадцатый slice строгого пути C4: outward для точного частного двух
positive normal binary64-паттернов в (возможно) разных входных бинадах,
с проверенным выходным бинадом F.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–13: same-binade (все операции, оба знака, zero),
  mixed-sign addition/subtraction (positive + negative + zero для
  addition, positive + negative для subtraction), cross-binade addition,
  subtraction и multiplication (positive result, checked output binade).
- WP-3 slice 3b: `binary64_positive_normal_outward_rounding`
  (floor/ceil в заданном бинаде F).

**Не доказано**: automatic binade selection, связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeDivision.lean`:

```text
theorem binary64_cross_binade_division_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.exponent = E1, right.exponent = E2,
    left.mantissa < 2^52, right.mantissa < 2^52,
    0 ≤ scaledMantissa F (decodePositiveNormal left / decodePositiveNormal right)
    scaledMantissa F (…) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodePositiveNormal down ≤ decodePositiveNormal left / decodePositiveNormal right
  ∧ … ≤ decodePositiveNormal up
```

где `down`/`up` — `roundDownPositiveNormal`/`roundUpPositiveNormal` в
бинаде F. Доказательство — прямой вызов принятого 3b. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_CROSS_BINADE_DIVISION_CLAIM =
  'kernel.binary64_cross_binade_division.v1'`.
- `_BINARY64_CROSS_BINADE_DIVISION_SPEC`
  (`external_hypotheses = ()`, 19 checked facts: зеркало slice 10 с
  `quotient_matches_recomputed`, `down_le_quotient`/`quotient_le_up`,
  включая `division_by_zero_enclosure`, `improper_denominator_division`,
  `binary64_zero_divisor` в non-claims).
- Facts: точный `Fraction`-пересчёт декодов обоих операндов, частного,
  масштабированного значения в выходном бинаде, floor/ceil контейнеров.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 118
  (`excluded_claims` = 43).
- `proofs/toolchain.json`: +1 allowed claim, 111 → 112.
- `proofs/lakefile.toml`: root `kernel.Binary64CrossBinadeDivision`.
- manifest (110 proof files, 118 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_division_core.py`
(18 тестов): CASES с разными входными бинадами, positive контейнеры,
границы exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: автоматический
  выбор выходного бинада, связь с реальным `double` (WP-5, C5 strict
  `OPEN`).
- НЕ снимает non-claims (43 excluded).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–13, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict покрывает same-binade (все операции, оба знака, zero),
mixed-sign addition/subtraction (positive + negative + zero для
addition, positive + negative для subtraction) и cross-binade
addition/subtraction/multiplication/division (positive result, checked
output binade). Кандидаты slice 15: automatic binade selection или
IEEE rounding-mode conformance (требует fenv-модель). Level 3/4 не
объявляется без отдельного решения владельца.

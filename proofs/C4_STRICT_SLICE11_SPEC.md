# C4-strict slice 11 — mixed-sign subtraction, negative result (spec)

Дата: 2026-12-08.
Baseline: `9a70f75` (C4-strict slice 10 зелёный на 3 ОС).
Одиннадцатый slice строгого пути C4: outward для точной разности операндов
разных знаков в одном бинаде, отрицательный результат
(`(-a) - b = -(a + b)`, left negative, right positive).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–10: `decodeSigned`, negative addition/subtraction
  (оба знака результата), negative multiplication/division, zero
  difference, mixed-sign addition (positive + nonpositive + zero),
  mixed-sign subtraction (positive result), cross-binade addition.
- WP-3 slice 3c1: positive addition core
  (`addition_scaled_nonneg`, `addition_scaled_le`,
  `additionDownBits/UpBits`) + slice 3b rounding.

**Не доказано**: mixed-sign subtraction nonpositive результат (zero
случай), mixed-sign multiplication/division, cross-binade subtraction,
связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл
`proofs/kernel/Binary64MixedSignSubtractionNegative.lean`:

```text
theorem binary64_mixed_sign_subtraction_negative_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044,
    left.sign = true, right.sign = false,
    left.exponent = right.exponent = E,
    left.mantissa < 2^52, right.mantissa < 2^52
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left − decodeSigned right
  ∧ decodeSigned left − decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — sign-flipped контейнеры принятого 3c1 на
sign-stripped паре (binade `E + 1`): `down = {additionUpBits … with
sign := true}`, `up = {additionDownBits … with sign := true}`. Ключевое
тождество: `(-a) − b = -(a + b)`. Доказательство: прямой вызов 3c1 на
sign-stripped паре; `decodeSigned_of_sign_true/false` связывают знаки;
`sub_neg_eq_add`/`ring` переводят разность в сумму; финал —
`neg_le_neg`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM =
  'kernel.binary64_mixed_sign_subtraction_negative.v1'`.
- `_BINARY64_MIXED_SIGN_SUBTRACTION_NEGATIVE_SPEC`
  (`external_hypotheses = ()`, 19 checked facts: зеркало 3c1 +
  `left_sign_negative`, `right_sign_positive`).
- Facts: точный `Fraction`-пересчёт magnitude/signed-декодов,
  отрицательной разности, output-свидетеля `E + 1`, среднего
  масштабированного значения, sign-flipped контейнеров, обоих
  неравенств; входы negative-shape для left, positive-shape для right;
  контейнеры negative-shape.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 115
  (`excluded_claims` = 39: тот же список, что slice 10, включая
  `mixed_sign_binary64_subtraction`).
- `proofs/toolchain.json`: +1 allowed claim, 108 → 109.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignSubtractionNegative`.
- manifest (107 proof files, 115 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_subtraction_negative_core.py`
(17 тестов): CASES 3c1, negative контейнеры, границы
exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  subtraction zero результат, mixed-sign
  multiplication/division, cross-binade subtraction, связь с реальным
  `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–10, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign покрытие: addition (positive + nonpositive + zero) и
subtraction (positive + negative). Кандидаты slice 12: mixed-sign
subtraction zero результат, cross-binade subtraction или automatic
binade selection. Level 3/4 не объявляется без отдельного решения
владельца.

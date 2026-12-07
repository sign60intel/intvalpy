# C4-strict slice 9 — mixed-sign subtraction, positive result (spec)

Дата: 2026-12-08.
Baseline: `99f7767` (C4-strict slice 8 зелёный на 3 ОС).
Девятый slice строгого пути C4: outward для точной разности операндов
разных знаков в одном бинаде, положительный результат
(`a - (-b) = a + b`, left positive, right negative).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–8: `decodeSigned`, negative addition/subtraction
  (оба знака результата), negative multiplication/division, zero
  difference, mixed-sign addition (positive + nonpositive + zero).
- WP-3 slice 3c1: positive addition core
  (`addition_scaled_nonneg`, `addition_scaled_le`,
  `additionDownBits/UpBits`) + slice 3b rounding.

**Не доказано**: mixed-sign subtraction nonpositive результат; mixed-sign
multiplication/division; cross-binade; связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл
`proofs/kernel/Binary64MixedSignSubtractionPositive.lean`:

```text
theorem binary64_mixed_sign_subtraction_positive_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044,
    left.sign = false, right.sign = true,
    left.exponent = right.exponent = E,
    left.mantissa < 2^52, right.mantissa < 2^52
────────────────────────────────────────────────────────────
decodePositiveNormal down ≤ decodeSigned left − decodeSigned right
  ∧ decodeSigned left − decodeSigned right ≤ decodePositiveNormal up
```

где `down`/`up` — принятые `additionDownBits/UpBits` на
sign-stripped правом операнде (binade `E + 1`). Ключевое тождество:
`a − (−b) = a + b`. Доказательство: sign-stripped копия `rightPos`;
прямой вызов accepted 3c1 на `(left, rightPos)`; `decodeSigned_of_sign_false/true`
связывают знаки; `sub_neg_eq_add` переводит разность в сумму; финал —
`exact hlo/hhi`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM =
  'kernel.binary64_mixed_sign_subtraction_positive.v1'`.
- `_BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_SPEC`
  (`external_hypotheses = ()`, 19 checked facts: зеркало 3c1 +
  `left_sign_positive`, `right_sign_negative`).
- Facts: точный `Fraction`-пересчёт magnitude/signed-декодов,
  положительной разности, output-свидетеля `E + 1`, среднего
  масштабированного значения, positive контейнеров, обоих неравенств;
  входы positive-shape для left, negative-shape для right; контейнеры
  positive-shape.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 113
  (`excluded_claims` = 39: тот же список, что slice 8, включая
  `mixed_sign_binary64_subtraction`).
- `proofs/toolchain.json`: +1 allowed claim, 106 → 107.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignSubtractionPositive`.
- manifest (105 proof files, 113 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_subtraction_positive_core.py`
(17 тестов): CASES 3c1, positive контейнеры, границы
exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  subtraction nonpositive результат, mixed-sign
  multiplication/division, cross-binade, связь с реальным `double`
  (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–8, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign покрытие: addition (positive + nonpositive + zero) и
subtraction (positive). Кандидаты slice 10: mixed-sign subtraction
nonpositive результат, cross-binade renormalization или negative
addition в других бинадах. Level 3/4 не объявляется без отдельного
решения владельца.

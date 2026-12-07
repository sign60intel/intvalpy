# C4-strict slice 5 — negative-normal division (spec)

Дата: 2026-12-08.
Baseline: `13a6407` (C4-strict slice 4 зелёный на 3 ОС).
Пятый slice строгого пути C4: outward для точного частного двух
negative normal binary64-паттернов в одном бинаде. Завершает
negative-покрытие по всем четырём базовым операциям.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–4: `decodeSigned`, negative addition, negative
  subtraction (оба знака результата), negative multiplication.
- WP-3 slice 3c4: positive division core
  (`division_scaled_nonneg`, `division_scaled_le`,
  `divisionDownBits/UpBits`) + slice 3b rounding.
- 3c1–3c4 покрывают только `sign = false` в одном бинаде.

**Не доказано**: mixed-sign division; division by zero; improper
denominators; cross-binade; связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64NegativeNormalDivision.lean`:

```text
theorem binary64_negative_normal_division_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045,
    F + k = 1023,
    left.sign = right.sign = true,
    left.exponent = right.exponent = E,
    left.mantissa < 2^52, right.mantissa < 2^52,
    2^52 ≤ 2^(52+k) · (2^52+mL)/(2^52+mR) ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left / decodeSigned right
  ∧ decodeSigned left / decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — positive `divisionDownBits/UpBits` на той же паре,
без sign flip. Ключевое тождество: `(−mL)/(−mR) = mL/mR`.
Доказательство: прямой вызов accepted slice 3b на magnitude-частном;
`eup`/`edn` связывают контейнеры; `hquot : (−L)/(−R) = L/R` через
`ring`; финал — `linarith`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM =
  'kernel.binary64_negative_normal_division.v1'`.
- `_BINARY64_NEGATIVE_NORMAL_DIVISION_SPEC`
  (`external_hypotheses = ()`, 23 checked facts: зеркало 3c4 +
  `left/right_sign_negative`).
- Facts: точный `Fraction`-пересчёт magnitude-декодов, подписанных
  декодов, положительного частного, output-свидетеля, shifted
  significand-quotient range, positive контейнеров без swap, обоих
  неравенств; guard на мантиссы и shift.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 108
  (`excluded_claims` = 35: положительный division-список плюс явные
  `binary64_negative_addition`, `binary64_negative_subtraction`,
  `binary64_negative_multiplication`,
  `mixed_sign_binary64_arithmetic`).
- `proofs/toolchain.json`: +1 allowed claim, 102 → 103.
- `proofs/lakefile.toml`: root `kernel.Binary64NegativeNormalDivision`.
- manifest (101 proof files, 108 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_negative_normal_division_core.py`
(20 тестов): CASES 3c4 с `sign=True` на входах, positive контейнеры
(`sign=false`), inexact/tight-случаи, границы (invalid exponents,
patterns, output bits), wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  (все операции), division by zero, improper denominators, cross-binade,
  zero difference, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (35 excluded; 4 явных negative/mixed маркера).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–4, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict покрывает negative-операнды для addition, subtraction,
multiplication и division в одном бинаде. Кандидаты slice 6:
zero-difference boundary, mixed-sign addition или cross-binade
renormalization. Level 3/4 не объявляется без отдельного решения
владельца.

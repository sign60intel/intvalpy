# C4-strict slice 4 — negative-normal multiplication (spec)

Дата: 2026-12-08.
Baseline: `848c635` (C4-strict slice 3 зелёный на 3 ОС).
Четвёртый slice строгого пути C4: outward для точного произведения двух
negative normal binary64-паттернов в одном бинаде. Первый
multiplication-slice для negative-операндов.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–3: `decodeSigned`, negative addition, negative
  subtraction в обоих знаках результата.
- WP-3 slice 3c3: positive multiplication core
  (`multiplication_scaled_nonneg`, `multiplication_scaled_le`,
  `multiplicationDownBits/UpBits`) + slice 3b rounding.
- 3c1–3c4 покрывают только `sign = false` в одном бинаде.

**Не доказано**: mixed-sign multiplication; division; negative addition
в других бинадах; cross-binade; связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64NegativeNormalMultiplication.lean`:

```text
theorem binary64_negative_normal_multiplication_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045,
    F + 1075 = 2·E + k,
    left.sign = right.sign = true,
    left.exponent = right.exponent = E,
    2^52 ≤ ((2^52+mL)·(2^52+mR)) / 2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left · decodeSigned right
  ∧ decodeSigned left · decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — positive `multiplicationDownBits/UpBits` на той же
паре, без sign flip. Ключевое тождество: `(−mL)·(−mR) = mL·mR`.
Доказательство: прямой вызов accepted slice 3b на magnitude-произведении;
`eup`/`edn` связывают контейнеры; `hprod : (−L)·(−R) = L·R` через `ring`;
финал — `linarith`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM =
  'kernel.binary64_negative_normal_multiplication.v1'`.
- `_BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_SPEC`
  (`external_hypotheses = ()`, 23 checked facts: зеркало 3c3 +
  `left/right_sign_negative`).
- Facts: точный `Fraction`-пересчёт magnitude-декодов, подписанных
  декодов, положительного произведения, output-свидетеля, shifted
  significand-product range, positive контейнеров без swap, обоих
  неравенств.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 107
  (`excluded_claims` = 32: список 3c3 плюс явные
  `binary64_negative_addition`, `binary64_negative_subtraction`,
  `binary64_negative_division`, `mixed_sign_binary64_arithmetic`).
- `proofs/toolchain.json`: +1 allowed claim, 101 → 102.
- `proofs/lakefile.toml`: root
  `kernel.Binary64NegativeNormalMultiplication`.
- manifest (100 proof files, 107 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_negative_normal_multiplication_core.py`
(20 тестов): CASES 3c3 с `sign=True` на входах, positive контейнеры
(`sign=false`), inexact/tight-случаи, границы (invalid exponents,
patterns, output bits), wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  multiplication, division, negative addition в других бинадах,
  cross-binade, zero, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (32 excluded; 4 явных negative/mixed маркера).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–3, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict покрывает negative-операнды для addition, subtraction и
multiplication в одном бинаде. Кандидаты slice 5: negative-normal
division (знак `+`, модули делятся) или mixed-sign addition
(сравнение модулей). Level 3/4 не объявляется без отдельного решения
владельца.

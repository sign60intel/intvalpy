# C4-strict slice 8 — mixed-sign addition, nonpositive result (spec)

Дата: 2026-12-08.
Baseline: `97f36a6` (C4-strict slice 7 зелёный на 3 ОС).
Восьмой slice строгого пути C4: outward для точной суммы операндов
разных знаков в одном бинаде, неположительный результат
(`left.mantissa > right.mantissa`, left negative, right positive).
Закрывает mixed-sign addition полностью (вместе со slice 7 positive и
slice 6 zero).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–7: `decodeSigned`, negative addition/subtraction
  (оба знака результата), negative multiplication/division, zero
  difference, mixed-sign addition positive result.
- WP-3 slice 3c2: positive subtraction core
  (`subtraction_scaled_nonneg`, `subtraction_scaled_le`,
  `subtractionDownBits/UpBits`) + slice 3b rounding.
- Случай `mL = mR` (zero) уже покрыт slice 6.

**Не доказано**: mixed-sign subtraction/multiplication/division;
cross-binade; связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл
`proofs/kernel/Binary64MixedSignAdditionNonpositive.lean`:

```text
theorem binary64_mixed_sign_addition_nonpositive_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045,
    E = F + k,
    left.sign = true, right.sign = false,
    left.exponent = right.exponent = E,
    right.mantissa ≤ left.mantissa,
    2^52 ≤ (mL − mR)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left + decodeSigned right
  ∧ decodeSigned left + decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — sign-flipped контейнеры принятого 3c2 на
`(left, right)`: `down = {subtractionUpBits … with sign := true}` (более
отрицательный), `up = {subtractionDownBits … with sign := true}`
(менее отрицательный). Доказательство: sign-stripped копии
`leftPos`/`rightPos`; прямой вызов 3c2 на `(leftPos, rightPos)` даёт
`downPos ≤ D ≤ upPos` (D = mL − mR); сумма = −D; контейнеры = −upPos и
−downPos; финал через `neg_le_neg`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM =
  'kernel.binary64_mixed_sign_addition_nonpositive.v1'`.
- `_BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_SPEC`
  (`external_hypotheses = ()`, 24 checked facts: зеркало slice 2 с
  `left_sign_negative`, `right_sign_positive`, `sum_nonpositive_holds`).
- Facts: точный `Fraction`-пересчёт magnitude/signed-декодов,
  неположительной суммы, output-свидетеля, shifted difference range,
  sign-flipped контейнеров, обоих неравенств; входы negative-shape для
  left, positive-shape для right, контейнеры negative-shape.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 111
  (`excluded_claims` = 39: тот же список, что slice 7, включая
  `mixed_sign_binary64_addition`).
- `proofs/toolchain.json`: +1 allowed claim, 105 → 106.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignAdditionNonpositive`.
- manifest (104 proof files, 111 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_addition_nonpositive_core.py`
(19 тестов): CASES slice 2 с left negative/right positive и
`mL > mR`, negative контейнеры, positive/equal rejection, границы
exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  subtraction/multiplication/division, cross-binade, связь с реальным
  `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–7, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign addition полностью покрыта (positive + nonpositive + zero).
Кандидаты slice 9: mixed-sign subtraction, cross-binade renormalization
или negative addition в других бинадах. Level 3/4 не объявляется без
отдельного решения владельца.

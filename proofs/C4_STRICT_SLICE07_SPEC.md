# C4-strict slice 7 — mixed-sign addition, positive result (spec)

Дата: 2026-12-08.
Baseline: `7f55790` (C4-strict slice 6 зелёный на 3 ОС).
Седьмой slice строгого пути C4: outward для точной суммы операндов
разных знаков в одном бинаде, положительный результат
(`left.mantissa < right.mantissa`, left negative, right positive). Первый
mixed-sign slice.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–6: `decodeSigned`, negative addition/subtraction
  (оба знака результата), negative multiplication/division, zero
  difference.
- WP-3 slice 3c2: positive subtraction core
  (`subtraction_scaled_nonneg`, `subtraction_scaled_le`,
  `subtractionDownBits/UpBits`) + slice 3b rounding.
- Mixed-sign операнды раньше не покрывались.

**Не доказано**: mixed-sign nonpositive результат; mixed-sign
subtraction/multiplication/division; cross-binade; связь с реальным
`double`.

## 2. Что добавляет slice

### Lean

Новый файл
`proofs/kernel/Binary64MixedSignAdditionPositive.lean`:

```text
theorem binary64_mixed_sign_addition_positive_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045,
    E = F + k,
    left.sign = true, right.sign = false,
    left.exponent = right.exponent = E,
    left.mantissa < right.mantissa,
    2^52 ≤ (mR − mL)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left + decodeSigned right
  ∧ decodeSigned left + decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — принятые `subtractionDownBits/UpBits` на
sign-stripped паре `(right, left)`. Ключевое тождество:
`(−mL) + mR = mR − mL`. Доказательство: sign-stripped копии
`leftPos`/`rightPos` (обе `sign = false`, экспонента/мантиисса
сохранены); прямой вызов accepted 3c2 на `(rightPos, leftPos)`;
`decodeSigned_of_sign_true/false` связывают знаки; `hdown_eq`/`hup_eq`
через `decodeSigned_of_sign_false`; финал — `linarith`. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM =
  'kernel.binary64_mixed_sign_addition_positive.v1'`.
- `_BINARY64_MIXED_SIGN_ADDITION_POSITIVE_SPEC`
  (`external_hypotheses = ()`, 24 checked facts: зеркало 3c2 +
  `left_sign_negative`, `right_sign_positive`, `sum_positive_holds`).
- Facts: точный `Fraction`-пересчёт magnitude/signed-декодов,
  положительной суммы, output-свидетеля, shifted difference range,
  positive контейнеров, обоих неравенств; входы negative-shape для
  left и positive-shape для right.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 110
  (`excluded_claims` = 39: 3c2-база плюс явные negative/mixed
  маркеры и `binary64_negative_difference`/`binary64_zero_difference`).
- `proofs/toolchain.json`: +1 allowed claim, 104 → 105.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignAdditionPositive`.
- manifest (103 proof files, 110 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_addition_positive_core.py`
(19 тестов): CASES 3c2 с left negative/right positive и
`mL < mR`, positive контейнеры, nonpositive/equal rejection, границы
exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  nonpositive результат, mixed-sign subtraction/multiplication/division,
  cross-binade, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded; 4 явных negative/mixed маркера).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–6, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign покрытие: positive результат для addition. Кандидаты
slice 8: mixed-sign addition nonpositive результат (zero/negative),
mixed-sign subtraction, cross-binade renormalization. Level 3/4 не
объявляется без отдельного решения владельца.

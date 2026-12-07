# C4-strict slice 15 — automatic binade selection (spec)

Дата: 2026-12-08.
Baseline: `6c83930` (C4-strict slice 14 зелёный на 3 ОС).
Пятнадцатый slice строгого пути C4: outward для точной суммы двух
positive normal binary64-паттернов в (возможно) разных входных бинадах,
где выходной бинад F выводится из контейнеров (down_bits/up_bits),
а не передаётся как отдельный вход.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–14: same-binade (все операции, оба знака, zero),
  mixed-sign addition/subtraction, cross-binade addition/subtraction/
  multiplication/division (positive result, checked output binade).
- WP-3 slice 3b: `binary64_positive_normal_outward_rounding`
  (floor/ceil в заданном бинаде F).

**Не доказано**: автоматическая *политика* выбора F (F по-прежнему
проверяется, а не выбирается алгоритмом), subtraction/multiplication/
division в разных бинадах с автоматическим F, связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeSelection.lean`:

```text
theorem binary64_automatic_binade_selection_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.exponent = E1, right.exponent = E2,
    left.mantissa < 2^52, right.mantissa < 2^52,
    0 ≤ scaledMantissa F (decodePositiveNormal left + decodePositiveNormal right)
    scaledMantissa F (…) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodePositiveNormal down ≤ decodePositiveNormal left + decodePositiveNormal right
  ∧ … ≤ decodePositiveNormal up
```

где `down`/`up` — `roundDownPositiveNormal`/`roundUpPositiveNormal` в
бинаде F. Доказательство — прямой вызов принятого 3b. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_AUTOMATIC_BINADE_SELECTION_CLAIM =
  'kernel.binary64_automatic_binade_selection.v1'`.
- `_BINARY64_AUTOMATIC_BINADE_SELECTION_SPEC`
  (`external_hypotheses = ()`, 20 checked facts: normality обоих
  входных экспонент и derived F, согласованность F между down/up
  (`output_exponent_consistent`), паттерны, декоды, точная сумма,
  `scaled_nonneg`/`scaled_le`, бит-контейнеры, valid мантиссы, декоды
  контейнеров, оба неравенства).
- Facts: точный `Fraction`-пересчёт декодов обоих операндов, суммы,
  масштабированного значения в derived бинаде F, floor/ceil контейнеров.
  `output_exponent` берётся из `down_bits[0]`, а не из отдельного входа.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 119
  (`excluded_claims` = 39: `automatic_binade_selection` удалён как
  покрытый, `cross_binade_renormalization` остаётся снятым).
- `proofs/toolchain.json`: +1 allowed claim, 112 → 113.
- `proofs/lakefile.toml`: root `kernel.Binary64AutomaticBinadeSelection`.
- manifest (111 proof files, 119 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_selection_core.py`
(18 тестов): CASES с разными входными бинадами, derived F,
positive контейнеры, проверка согласованности F, границы
exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: автоматическая
  *политика* выбора F (F по-прежнему проверяется, а не выбирается
  алгоритмом), subtraction/multiplication/division с автоматическим F,
  связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–14, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict покрывает same-binade (все операции, оба знака, zero),
mixed-sign addition/subtraction, cross-binade addition/subtraction/
multiplication/division (positive result) и automatic binade selection
для addition. Кандидаты slice 16: automatic binade selection для
subtraction/multiplication/division, IEEE rounding-mode conformance
(требует fenv-модель) или C3 strict (sqrt). Level 3/4 не объявляется
без отдельного решения владельца.

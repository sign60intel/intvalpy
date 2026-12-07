# C4-strict slice 13 — cross-binade multiplication (spec)

Дата: 2026-12-08.
Baseline: `b4f70cf` (C4-strict slice 12 зелёный на 3 ОС).
Тринадцатый slice строгого пути C4: outward для точного произведения двух
positive normal binary64-паттернов в (возможно) разных входных бинадах, с
проверенным выходным бинадом F.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–12: same-binade (все операции, оба знака, zero),
  mixed-sign addition/subtraction (positive + negative + zero для
  addition, positive + negative для subtraction), cross-binade addition и
  subtraction (positive result, checked output binade).
- WP-3 slice 3b: `binary64_positive_normal_outward_rounding`
  (floor/ceil в заданном бинаде F).

**Не доказано**: cross-binade division, automatic binade selection,
связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMultiplication.lean`:

```text
theorem binary64_cross_binade_multiplication_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.exponent = E1, right.exponent = E2,
    left.mantissa < 2^52, right.mantissa < 2^52,
    0 ≤ scaledMantissa F (decodePositiveNormal left * decodePositiveNormal right)
    scaledMantissa F (…) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodePositiveNormal down ≤ decodePositiveNormal left * decodePositiveNormal right
  ∧ … ≤ decodePositiveNormal up
```

где `down`/`up` — `roundDownPositiveNormal`/`roundUpPositiveNormal` в
бинаде F. Доказательство — прямой вызов принятого 3b. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_CROSS_BINADE_MULTIPLICATION_CLAIM =
  'kernel.binary64_cross_binade_multiplication.v1'`.
- `_BINARY64_CROSS_BINADE_MULTIPLICATION_SPEC`
  (`external_hypotheses = ()`, 19 checked facts: зеркало slice 10 с
  `product_matches_recomputed`, `down_le_product`/`product_le_up`).
- Facts: точный `Fraction`-пересчёт декодов обоих операндов,
  произведения, масштабированного значения в выходном бинаде, floor/ceil
  контейнеров.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 117
  (`excluded_claims` = 40: база + явные negative/mixed маркеры +
  `automatic_binade_selection`; `cross_binade_renormalization` снят как
  покрытый).
- `proofs/toolchain.json`: +1 allowed claim, 110 → 111.
- `proofs/lakefile.toml`: root `kernel.Binary64CrossBinadeMultiplication`.
- manifest (109 proof files, 117 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_multiplication_core.py`
(18 тестов): CASES с разными входными бинадами, positive контейнеры,
границы exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: автоматический
  выбор выходного бинада, cross-binade division, связь с реальным
  `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (40 excluded).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–12, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict покрывает same-binade (все операции, оба знака, zero),
mixed-sign addition/subtraction (positive + negative + zero для
addition, positive + negative для subtraction) и cross-binade
addition/subtraction/multiplication (positive result, checked output
binade). Кандидаты slice 14: cross-binade division или automatic
binade selection. Level 3/4 не объявляется без отдельного решения
владельца.

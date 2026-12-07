# C4-strict slice 10 — cross-binade addition (spec)

Дата: 2026-12-08.
Baseline: `a219153` (C4-strict slice 9 зелёный на 3 ОС).
Десятый slice строгого пути C4: outward для точной суммы двух positive
normal binary64-паттернов в (возможно) разных входных бинадах, с
проверенным выходным бинадом F (renormalization).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–9: `decodeSigned`, negative addition/subtraction
  (оба знака результата), negative multiplication/division, zero
  difference, mixed-sign addition/subtraction (positive result).
- WP-3 slice 3b: `binary64_positive_normal_outward_rounding`
  (floor/ceil в заданном бинаде F).
- Все предыдущие addition slices предполагали одинаковый входной
  бинад E (или E и E+1 для positive addition core).

**Не доказано**: автоматический выбор выходного бинада, subtraction/
multiplication/division в разных бинадах, связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeAddition.lean`:

```text
theorem binary64_cross_binade_addition_outward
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

- `BINARY64_CROSS_BINADE_ADDITION_CLAIM =
  'kernel.binary64_cross_binade_addition.v1'`.
- `_BINARY64_CROSS_BINADE_ADDITION_SPEC`
  (`external_hypotheses = ()`, 19 checked facts: normality обоих
  входных экспонент и выходного, паттерны, декоды, точная сумма,
  `scaled_nonneg`/`scaled_le`, бит-контейнеры, valid мантиссы, декоды
  контейнеров, оба неравенства).
- Facts: точный `Fraction`-пересчёт декодов обоих операндов, суммы,
  масштабированного значения в выходном бинаде, floor/ceil контейнеров.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 114
  (`excluded_claims` = 40: база + явные negative/mixed маркеры +
  `automatic_binade_selection`; `cross_binade_renormalization` снят как
  покрытый).
- `proofs/toolchain.json`: +1 allowed claim, 107 → 108.
- `proofs/lakefile.toml`: root `kernel.Binary64CrossBinadeAddition`.
- manifest (106 proof files, 114 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_addition_core.py`
(18 тестов): CASES с разными входными бинадами, positive контейнеры,
границы exponents/patterns/output bits, wire hardening, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: автоматический
  выбор выходного бинада (F поставляется как checked witness),
  subtraction/multiplication/division в разных бинадах, связь с реальным
  `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (40 excluded; `cross_binade_renormalization`
  снят только для addition-enclosure, `automatic_binade_selection`
  остаётся non-claim).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–9, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict покрывает same-binade (все операции, оба знака, zero) и
cross-binade addition (positive, checked output binade). Кандидаты
slice 11: cross-binade subtraction/multiplication/division или
автоматический выбор бинада. Level 3/4 не объявляется без отдельного
решения владельца.

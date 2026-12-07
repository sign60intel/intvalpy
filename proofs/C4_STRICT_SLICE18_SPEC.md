# C4-strict slice 18 — automatic binade selection for division (spec)

Дата: 2026-12-08.
Baseline: `16aa034` (C4-strict slice 17 зелёный на 3 ОС).
Восемнадцатый slice строгого пути C4: outward для точного положительного
частного двух positive normal binary64-паттернов в (возможно) разных
входных бинадах, где выходной бинад F выводится из контейнеров
(down_bits/up_bits), а не передаётся как отдельный вход.

Семейство automatic binade selection тем самым закрыто для всех четырёх
операций: addition (slice 15), subtraction (slice 16), multiplication
(slice 17), division (этот slice).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–17: same-binade (все операции, оба знака, zero),
  mixed-sign addition/subtraction, cross-binade addition/subtraction/
  multiplication/division (positive result, checked output binade),
  automatic binade selection для addition/subtraction/multiplication
  (slices 15–17, derived F).
- WP-3 slice 3b: `binary64_positive_normal_outward_rounding`
  (floor/ceil в заданном бинаде F).
- Slice 3e: `binary64_checker_fenv_independence` — только синтаксическая
  независимость вердикта от абстрактного контекста; НЕ модель `fenv`,
  НЕ rounding-mode, НЕ связь с `double`/LLVM/Cython.

**Не доказано**: автоматическая *политика* выбора F, связь модели
с реальным `double`, IEEE rounding-mode conformance (требует fenv-модель),
compiled conformance.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeSelectionDivision.lean`
(механическая трансформация slice 15, `+` → `/`):

```text
theorem binary64_automatic_binade_selection_division_outward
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
бинаде F. Доказательство — прямой вызов принятого 3b на частном декодов.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4605 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_SELECTION_DIVISION_CLAIM =
  'kernel.binary64_automatic_binade_selection_division.v1'`.
- `_BINARY64_AUTOMATIC_BINADE_SELECTION_DIVISION_SPEC`
  (`external_hypotheses = ()`, 20 checked facts: зеркало slice 15 с
  `quotient_matches_recomputed`, `down_le_quotient`, `quotient_le_up`,
  `outward_division_holds`; вход `quotient_value` вместо `sum_value`).
- Facts/checker — механическая трансформация slice 17 (проверено:
  декоды, scaled, floor/ceil пересчёты идентичны по форме;
  `left_decoded / right_decoded` — единственное арифметическое отличие);
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 125
  (`excluded_claims` = 39, те же что slices 15–17: `automatic_binade_selection`
  остаётся снятым как покрытый, `cross_binade_renormalization` снят).
- `proofs/toolchain.json`: +1 allowed claim, 119 → 120.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeSelectionDivision`.
- manifest (118 proof files, 125 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_selection_division_core.py`
(18 тестов): трансформация теста slice 17 — CASES с левым операндом
больше правого (`(521,520,0,0)`, `(601,600,7,3)`, `(1002,1000,5,9)`),
частные `≈2–4`, derived F `≈1024`; positive контейнеры, проверка
согласованности F, границы exponents/patterns/output bits,
wire hardening, envelope, hash, документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: автоматическая
  *политика* выбора F (F по-прежнему проверяется, а не выбирается
  алгоритмом), связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, включая `IEEE_754_rounding`,
  `rounding_mode_conformance`, `fenv_state`, `compiled_fenv_conformance`,
  `real_double_link`-класс через базовый набор).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–17, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение; НЕ строит
  fenv/rounding-модель.

## 4. Дальнейший шаг (после зелёного CI)

Семейство auto-F закрыто для всех операций. Остатки C4 strict —
автоматическая политика выбора F, IEEE rounding-mode conformance
(требует fenv-модель, governance-тяжёлый), real-double link (WP-5/C5).
Либо возврат к C3 strict (governance по `machine_checked_series_remainders`).
Level 3/4 не объявляется без отдельного решения владельца.

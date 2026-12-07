# C4-strict slice 16 — automatic binade selection for subtraction (spec)

Дата: 2026-12-08.
Baseline: `de88faa` (C3-strict slice 13 зелёный на 3 ОС).
Шестнадцатый slice строгого пути C4: outward для точной положительной
разности двух positive normal binary64-паттернов в (возможно) разных
входных бинадах, где выходной бинад F выводится из контейнеров
(down_bits/up_bits), а не передаётся как отдельный вход.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–15: same-binade (все операции, оба знака, zero),
  mixed-sign addition/subtraction, cross-binade addition/subtraction/
  multiplication/division (positive result, checked output binade),
  automatic binade selection для addition (slice 15, derived F).
- WP-3 slice 3b: `binary64_positive_normal_outward_rounding`
  (floor/ceil в заданном бинаде F).
- Slice 3e: `binary64_checker_fenv_independence` — только синтаксическая
  независимость вердикта от абстрактного контекста; НЕ модель `fenv`,
  НЕ rounding-mode, НЕ связь с `double`/LLVM/Cython.

**Не доказано**: automatic binade selection для subtraction/
multiplication/division, автоматическая *политика* выбора F, связь
модели с реальным `double`, IEEE rounding-mode conformance (требует
fenv-модель), compiled conformance.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeSelectionSubtraction.lean`
(механическая трансформация slice 15, `+` → `−`):

```text
theorem binary64_automatic_binade_selection_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.exponent = E1, right.exponent = E2,
    left.mantissa < 2^52, right.mantissa < 2^52,
    0 ≤ scaledMantissa F (decodePositiveNormal left − decodePositiveNormal right)
    scaledMantissa F (…) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodePositiveNormal down ≤ decodePositiveNormal left − decodePositiveNormal right
  ∧ … ≤ decodePositiveNormal up
```

где `down`/`up` — `roundDownPositiveNormal`/`roundUpPositiveNormal` в
бинаде F. Доказательство — прямой вызов принятого 3b на разности декодов.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4605 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM =
  'kernel.binary64_automatic_binade_selection_subtraction.v1'`.
- `_BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_SPEC`
  (`external_hypotheses = ()`, 20 checked facts: зеркало slice 15 с
  `difference_matches_recomputed`, `down_le_difference`,
  `difference_le_up`, `outward_subtraction_holds`; вход `difference_value`
  вместо `sum_value`).
- Facts/checker — механическая трансформация slice 15 (проверено:
  декоды, scaled, floor/ceil пересчёты идентичны по форме);
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 123
  (`excluded_claims` = 39, те же что slice 15: `automatic_binade_selection`
  остаётся снятым как покрытый, `cross_binade_renormalization` снят).
- `proofs/toolchain.json`: +1 allowed claim, 117 → 118.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeSelectionSubtraction`.
- manifest (116 proof files, 123 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_selection_subtraction_core.py`
(18 тестов): трансформация теста slice 15 — CASES с `left > right`
(`(2,1,0,0)`, `(6,5,7,3)`, `(101,100,0,0)`), derived F, positive
контейнеры, проверка согласованности F, границы exponents/patterns/
output bits, wire hardening, envelope, hash, документационный контракт
и CI matrix. Мутации паттернов перенастроены под `(2,1)` (в slice 15
были под `(1,2)`).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: автоматическая
  *политика* выбора F (F по-прежнему проверяется, а не выбирается
  алгоритмом), automatic selection для multiplication/division,
  nonpositive разности, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, включая `IEEE_754_rounding`,
  `rounding_mode_conformance`, `fenv_state`, `compiled_fenv_conformance`,
  `real_double_link`-класс через базовый набор).
- НЕ трогает 3c1–3c4/3d/3e, slices 1–15, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение; НЕ строит
  fenv/rounding-модель (это потребовало бы новой модели и отдельного
  governance-решения).

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты slice 17: automatic binade selection для multiplication/
division (тот же шаблон), либо spike по IEEE rounding-mode conformance
(требует fenv-модель — governance-тяжёлый), либо real-double link
(WP-5/C5). Level 3/4 не объявляется без отдельного решения владельца.

# C4-strict slice 52 — automatic-binade neg/neg subtraction, negative difference (spec)

Дата: 2026-12-09.
Baseline: `3f73933` (slice 51, CI 3/3 — без отклонений).
Второй slice семейства auto neg/neg: оба операнда negative,
`(−mL) − (−mR) = −(mL − mR) ≤ 0` при `mL ≥ mR` — отрицательная разность,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 38 без `output_exponent`-witness'а (схема derived-F
сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 38: cross-binade neg/neg subtraction, negative difference,
  witnessed F (21 checked fact, те же CASES) — шаблон Python/теста.
- Slice 51: auto neg/neg addition — тот же derived-F приём.
- Slice 38 Lean-ядро (через accepted positive-normal rounding core) —
  переиспользовано напрямую.
- Scope-анализ сл. 37/38: сл. 37 — positive операнды с отрицательной
  разностью (mL < mR); сл. 38 — оба negative, отрицательная разность
  (mL ≥ mR). Сл. 52 зеркалит сл. 38 как член auto neg/neg семейства.

**Не доказано**: positive-difference вариант neg/neg вычитания
(mL < mR — нет witnessed cross-binade зеркала; потребует отдельного
решения), auto neg/neg mul/div, automatic *policy* выбора F сверх
checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeNegativeNormalSubtraction.lean`
(теорема
`binary64_automatic_binade_negative_normal_subtraction_outward`;
финал — прямое применение сл.-38 ядра со всеми гипотезами; контейнеры —
сл.-38 дефы `crossBinadeNegNormalSubDownBits/UpBits` через импорт):

```text
theorem binary64_automatic_binade_negative_normal_subtraction_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL − mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL−mR) ≤ (−mL) − (−mR) ≤ −floorPos(F, mL−mR)   (negative контейнеры)
```

Нулевой случай (`mL = mR`) исключён scaled-диапазоном
(`scaledMantissa F 0 = −2^52 < 0`) — домен сл. 6, как в сл. 38.
Честная оговорка (как в сл. 41–51): на уровне Lean `F` — параметр;
derived-F живёт в чекере. Дублирования def'ов нет.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM =
  'kernel.binary64_automatic_binade_negative_normal_subtraction.v1'`.
- Spec: 22 checked facts (21 сл.-38 + `output_exponent_consistent`);
  F выводится из `down_bits[0]`; `down_magnitude`/`up_magnitude`
  с neg-сверкой сохранены.
- Checker: negative шейпы всех битов; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 159 (после
  `cross_binade_negative_normal_subtraction`).
- `proofs/toolchain.json`: +1 allowed claim, 153 → 154.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeNegativeNormalSubtraction`.
- manifest (152 proof files, 159 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_negative_normal_subtraction_core.py`
(20 тестов): сгенерирован из теста сл. 38 скриптом; `components()` с
F-loop (witnessed-F == loop-F — проверяется фактом
`output_exponent` в `test_facts_recompute`, зелёный), CASES — 4-ки;
`test_positive_container_sign_is_rejected` сохранён (изолирован знак
через dict-flip); добавлен `test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  positive-difference neg/neg вычитание (нет witnessed зеркала),
  auto neg/neg mul/div, automatic policy F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–51, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 38: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: positive-difference neg/neg sub (новое, без witnessed
зеркала — на решение владельца), auto neg/neg mul (зеркало сл. 39) или
аудит остатка. Level 3/4 не объявляется без отдельного решения владельца.

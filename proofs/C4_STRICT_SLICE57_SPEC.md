# C4-strict slice 57 — same-binade positive subtraction, positive result (spec)

Дата: 2026-12-09.
Baseline: `fecc777` (slice 56, CI 3/3 — без отклонений).
Второй slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
same-binade pos-pos sub pos-результат — ячейка **G2**, зеркало сл. 3.

## 1. Что уже есть (измерено, не предполагается)

- Slice 3: same-binade neg-neg sub pos-результат (single-`exponent` +
  shift-witness E = F + k, swapped operands, positive контейнеры).
- WP-3 slice 3c2: `binary64_positive_normal_subtraction_outward` —
  accepted same-binade positive core с E = F + k (Lean-only).
- Slice 35: same-binade pos-pos sub nonpos-результат (другая ветвь).
- Slice 56: same-binade pos add (первый G-кластер, канон-39 подтверждён).

**Не доказано**: G3/G4 (same pos mul/div), G5 (cross neg-neg sub pos),
G6 (auto pos-pos sub neg), G7a/G7b (zero-семейство), automatic policy F,
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64PositiveSameBinadeSubtractionPositive.lean`,
теорема `binary64_positive_same_binade_subtraction_positive_outward` —
рестейтмент принятого ядра 3c2 без swap'а операндов, через тождественный
знаковый мост:

```text
theorem binary64_positive_same_binade_subtraction_positive_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, E = F + k,
    left.sign = false, right.sign = false,
    exponents = E, mantissas < 2^52,
    right.mantissa < left.mantissa,
    2^52 ≤ (mL − mR)·2^k ≤ 2^53 − 1
────────────────────────────────────────────
downPos ≤ decodeSigned left − decodeSigned right ≤ upPos
```

Финал — `rw [decodeSigned_of_sign_false × 2]` + `exact 3c2` (параллель
сл. 56; сл. 3 дополнительно менял роли операндов — здесь swap не нужен,
разность уже `mL − mR > 0`). Без wrapper-def'ов: контейнеры
`subtractionDownBits/UpBits` уже positive.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_POSITIVE_SAME_BINADE_SUBTRACTION_POSITIVE_CLAIM =
  'kernel.binary64_positive_same_binade_subtraction_positive.v1'`.
- Spec: 26 checked facts (зеркало 26 фактов сл. 3;
  `left/right_sign_positive` вместо negative); single-`exponent` +
  shift-witness форма; разность БЕЗ swap'а (`mL − mR`).
- Checker: positive шейпы операндов; trusted-base, экспорт.
- Non-claims: **канон-39** (стандарт слайсов 15+ — осознанно отличается
  от старого списка сл. 3, где 24 suffix-токена включая
  `binary64_negative_result_difference` и `cross_binade_renormalization`).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 164 (после
  `negative_normal_subtraction_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 158 → 159.
- `proofs/lakefile.toml`: root
  `kernel.Binary64PositiveSameBinadeSubtractionPositive` (после сл.-3).
- manifest (157 proof files, 164 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_positive_same_binade_subtraction_positive_core.py`
(20 тестов): сгенерирован из теста сл. 3 скриптом; CASES — swap
мантисс (pos-результат требует `mL > mR`); `bits()` дефолт `sign=False`;
знаковая ловушка: input-flip теперь `sign=True`, output-flip
(`sign=True`) сохранён; tight-enclosure probe и substituted-payloads —
swap'нуты; spec-тест проверяет канон-список + 3 assertNotIn
(positive-result / automatic / cross — зеркало intent'а сл. 3).
20/20 с первого прогона (генератор падал 5 раз на якорях до записи
файла — файл правился только скриптом, ручных правок нет).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: G3/G4,
  G5/G6, G7a/G7b, automatic policy выбора F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–56, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 3, сл. 35 и ядра 3c2.

## 4. Дальнейший шаг (после зелёного CI)

Следующий кандидат G-кластера — G3 (same pos-pos mul, зеркало сл. 4) —
по решению владельца. Level 3/4 не объявляется без отдельного решения
владельца.

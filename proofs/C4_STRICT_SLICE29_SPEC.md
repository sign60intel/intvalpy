# C4-strict slice 29 — same-binade mixed-sign multiplication negative (spec)

Дата: 2026-12-08.
Baseline: `5368f0c` (C4-strict slice 28 зелёный на 3 ОС с первой попытки).
Двадцать девятый slice строгого пути C4 открывает новое семейство —
same-binade mixed-sign mul/div: outward для точного отрицательного
произведения в одном бинаде — левый negative (`sign = true`), правый
positive (`sign = false`), общий экспонент `E` — с проверенным выходным
бинадом F и shift-свидетелем `F + 1075 = 2E + k`. Зеркало slice 4
(neg*neg → positive) со знаком: `(-mL) * mR = −(mL*mR) < 0`, мост поверх
positive-normal multiplication-ядра (slice 3c3) с sign-flipped
order-swapped контейнерами.

## 1. Что уже есть (измерено, не предполагается)

- Slice 4: same-binade neg*neg multiplication (k-relation,
  `multiplicationDown/UpBits` reuse, positive контейнеры).
- Slice 21: cross-binade left-negative mixed multiplication
  (sign-flipped мост + slice-13 ядро, `product_negative_holds`).
- Ревизия остатка C4 (по реестру, 39 теорем `kernel.binary64*`):
  same-binade mixed mul/div обеих ориентаций отсутствуют; same-binade
  reversed addition отсутствует; остальное покрыто slices 1–28.

**Не доказано**: reversed-ориентация (зеркало — кандидат slice 30),
same-binade mixed division, same-binade reversed addition, negative
differences позитивов, cross-binade neg/neg, automatic policy F, связь
с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignMultiplicationNegative.lean`
(структура slice 4: дефы `mixedMulDown/UpBits` поверх
`multiplicationUp/DownBits` с `sign := true`, decode-леммы через `simp`,
теорема с `rw [...]` + `constructor <;> linarith`):

```text
theorem binary64_mixed_sign_multiplication_negative_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, F + 1075 = 2E + k,
    left.sign = true, right.sign = false,
    exponents = E, 2^52 ≤ P/2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left * decodeSigned right ≤ decodeSigned negDown
```

где `negUp = {multiplicationUpBits … with sign := true}` (down-контейнер),
финал — `(-mL) * mR = −(mL*mR)` (`ring`) + `neg_le_neg` обеих частей
`henc` из `binary64_positive_normal_outward_rounding`.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM =
  'kernel.binary64_mixed_sign_multiplication_negative.v1'`.
- Spec: 24 checked facts (23 как в slice 4 с `right_sign_positive`
  вместо `right_sign_negative`, плюс `product_negative_holds` —
  строгим `< 0`, как в slices 21/22).
- Facts: k-relation (`shift`, `exponent_relation_holds`,
  `shifted_product_in_range`, `scaled_matches_shifted_product`,
  `scaled_in_range`); scaled считается от magnitude-произведения
  (как Lean-`scaledMantissa`); контейнеры — negative shape
  (sign-flipped order-swapped: down хранит ceil, up — floor);
  `down_signed = −down_magnitude`, `up_signed = −up_magnitude`.
- Checker: negative шейп left/down/up, positive шейп right; mapping на
  signed-декоды для value-полей; trusted-base, экспорт.

### Non-claims (решение)

Slice 4 использует собственный 33-токенный набор; slices 15–28 —
канон-39. Для slice 29 взят **канон-39 побайтово** (14 слайсов подряд +
ремонт erratum): консистентность словаря важнее родства механики;
точные исключения same-binade характера (`cross-binade
renormalization`, `exact product representability`, reversed
orientation, same-sign mul) зафиксированы в прозе formal_statement.
Глобального теста, требующего канон, нет (проверено); внутренняя
согласованность registry == spec проверена программно.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 136
  (`excluded_claims` = 39, канонический набор; вставлена после
  same-binade `mixed_sign_addition_nonpositive`).
- `proofs/toolchain.json`: +1 allowed claim, 130 → 131.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignMultiplicationNegative` (в конце mixed-sign
  блока, после cross-binade семейства).
- manifest (129 proof files, 136 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_multiplication_negative_core.py`
(21 тест): сгенерирован из теста slice 4 скриптом; CASES переиспользованы
побайтово (k-relation от знаков не зависит). По ходу: (а) scaled в
`components` сначала считался от знакового произведения — поймано 17
падениями (`Fraction(0) != Fraction(−2^52…)`); исправлено на magnitude
scaled с ceil/floor-разворотом контейнеров; (б) non-dict message остался
slice-4 — поймано 1 падением. Добавлен `test_positive_container_sign_is_rejected`
(точная мантисса down=4, мутирован только знак — изолирует причину).
Подмены `Fraction(1, 2)` genuine. 21/21 после фиксов.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  mixed mul, same-binade mixed div (обе ориентации), same-binade
  reversed addition, negative differences позитивов, cross-binade
  neg/neg, automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–28, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 30: same-binade reversed mixed multiplication
(зеркало). Level 3/4 не объявляется без отдельного решения владельца.

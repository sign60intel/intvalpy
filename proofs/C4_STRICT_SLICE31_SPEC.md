# C4-strict slice 31 — same-binade mixed-sign division negative (spec)

Дата: 2026-12-08.
Baseline: `bf93d93` (C4-strict slice 30 зелёный на 3 ОС после одного
инфра-рерана Tests).
Тридцать первый slice строгого пути C4: outward для точного
отрицательного частного в одном бинаде — левый negative
(`sign = true`), правый positive (`sign = false`), общий экспонент `E` —
с проверенным выходным бинадом F и shift-свидетелем `F + k = 1023`.
Зеркало slice 5 (neg/neg → positive) со знаком: `(-mL) / mR = −(mL/mR)`,
мост поверх positive-normal division-ядра (slice 3c4) с sign-flipped
order-swapped контейнерами. Открывает same-binade mixed-sign division
(вторая половина семейства same-binade mixed mul/div).

ВАЖНО: исходный запрос («same-binade neg div, зеркало slice 4») указывал
на уже закрытый slice 5 (`binary64_negative_normal_division_outward`,
проверен чтением Lean-файла целиком — дубли исключены). Slice 31 —
следующая открытая клетка матрицы: mixed-sign division left-negative.

## 1. Что уже есть (измерено, не предполагается)

- Slice 5: same-binade neg/neg division (k-relation `F + k = 1023`,
  `divisionDown/UpBits` reuse, positive контейнеры).
- Slice 30: same-binade reversed mixed multiplication (знаковый мост +
  3c3-ядро, `product_negative_holds`).
- Ревизия остатка C4: same-binade mixed div обеих ориентаций —
  открыто; slice 31 закрывает первую.

**Не доказано**: reversed mixed division, same-binade reversed addition,
negative differences позитивов, cross-binade neg/neg, automatic policy F,
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignDivisionNegative.lean`
(структура slice 5: дефы `mixedDivDown/UpBits` поверх
`divisionUp/DownBits` с `sign := true`, decode-леммы через `simp`,
теорема с `rw [...]` + `constructor <;> linarith`):

```text
theorem binary64_mixed_sign_division_negative_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, F + k = 1023,
    left.sign = true, right.sign = false,
    exponents = E, 2^52 ≤ 2^(52+k)·(2^52+mL)/(2^52+mR) ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left / decodeSigned right ≤ decodeSigned negDown
```

Делитель ненулевой структурно (правая магнитуда — positive normal
decode). Финал — `(-mL) / mR = −(mL/mR)` (`ring`) + `neg_le_neg`.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM =
  'kernel.binary64_mixed_sign_division_negative.v1'`.
- Spec: 24 checked facts (23 как slice 5 с `right_sign_positive` вместо
  `right_sign_negative`, плюс `product_negative_holds`→`quotient_negative_holds`
  строгим `< 0`).
- Facts: k-relation (`shift`, `exponent_relation_holds F+k=1023`,
  `shifted_quotient_in_range`, `scaled_matches_shifted_quotient`,
  `scaled_in_range`); mantissa-guard slice 5 сохранён (защита от
  нулевого знаменателя); scaled от magnitude-частного; контейнеры —
  negative shape (sign-flipped); `down_signed`/`up_signed`.
- Checker: negative шейп left/down/up, positive шейп right; mapping на
  signed-декоды; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (решение slices 29–30 в силе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 138 (порядок
  прибран: 29 mul, 30 mul-rev, 31 div — после вставки проверен grep'ом).
- `proofs/toolchain.json`: +1 allowed claim, 132 → 133.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignDivisionNegative`.
- manifest (131 proof file, 138 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_division_negative_core.py` (21 тест):
сгенерирован из теста slice 5 скриптом; CASES переиспользованы
побайтово (k-relation от знаков не зависит). По ходу: (а) inexact-тест
требовал `down < up`, но order-swapped контейнеры дают down=ceil=3 >
floor=2=up — поймано 1 падением; исправлено на `assertGreater` с
комментарием. Точная down-мантисса (3) вычислена заранее и
захардкожена в container-sign тест с изолированным знаком.
Подмены `Fraction(1, 2)` genuine. 21/21 после фикса.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  mixed division, same-binade reversed addition, negative differences
  позитивов, cross-binade neg/neg, automatic policy F, связь с реальным
  `double` (C5 `OPEN`).
- НЕ дублирует slice 5 (проверено чтением: slice 5 — neg/neg,
  slice 31 — mixed).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–30, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 32: same-binade reversed mixed division (зеркало).
Level 3/4 не объявляется без отдельного решения владельца.

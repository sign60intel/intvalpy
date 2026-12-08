# C4-strict slice 34 — same-binade reversed addition nonpositive (spec)

Дата: 2026-12-08.
Baseline: `bca1502` (C4-strict slice 33 зелёный на 3 ОС с первой попытки).
Тридцать четвёртый slice строгого пути C4: outward для точной неположительной
суммы в одном бинаде обратной ориентации — левый positive (`sign = false`),
правый negative (`sign = true`), общий экспонент `E`,
`left.mantissa ≤ right.mantissa` — с проверенным выходным бинадом F и
shift-свидетелем `E = F + k`. Зеркало slice 8: `mL + (−mR) = −(mR − mL) ≤ 0`,
мост поверх positive-normal subtraction-ядра (slice 3c3) на переставленной
паре `(right, left)` с sign-flipped order-swapped negative контейнерами
(down = neg(ceil), up = neg(floor)).

## 1. Что уже есть (измерено, не предполагается)

- Slice 8: same-binade left-negative mixed addition nonpositive (мост +
  subtraction-ядро на прямой паре, negative контейнеры).
- Slice 33: same-binade reversed addition positive (мост + ядро на прямой
  паре, positive контейнеры).
- Slice 7: same-binade left-negative mixed addition positive (мост + ядро на
  переставленной паре) — идиома swapped-pair вызова ядра.
- Ревизия остатка C4: same-binade reversed addition — positive закрыт slice
  33; slice 34 закрывает nonpositive.

**Не доказано**: negative differences позитивов, cross-binade neg/neg,
automatic policy F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignAdditionReversedNonpositive.lean`
(структура slice 8: `mixedAddReversedNonposDownBits/UpBits` через sign-flipped
`subtractionUpBits/subtractionDownBits` на переставленной паре, финал
`neg_le_neg` + `constructor <;> linarith`):

```text
theorem binary64_mixed_sign_addition_reversed_nonpositive_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, E = F + k,
    left.sign = false, right.sign = true,
    exponents = E, left.mantissa ≤ right.mantissa,
    2^52 ≤ (mR − mL)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left + decodeSigned right ≤ decodeSigned negDown
```

Ядро вызывается на переставленной паре `(rightPos, leftPos)` (как в slice 7 —
там нужна разность `mR − mL`; в slice 8 пара прямая, т.к. разность `mL − mR`).
Финал — `neg_le_neg` + `linarith`, как в slice 8.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4610 jobs).

### Python

- `BINARY64_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM =
  'kernel.binary64_mixed_sign_addition_reversed_nonpositive.v1'`.
- Spec: 24 checked facts (зеркало slice 8: `left_sign_positive` /
  `right_sign_negative`, `sum_nonpositive_holds` = `mL ≤ mR ∧ sum ≤ 0`,
  `mantissa_difference = mR − mL`, shift-guard `> 2044`, relation
  `E = F + k`, negative контейнеры с ceil/floor-перестановкой).
- Checker: positive шейп left, negative шейп right/down/up; mapping на
  signed/negative декоды; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (решение slices 29–33 в силе; побайтовое
  равенство телу slice 33 проверено программно).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 141 (вставлена после
  same-binade `addition_reversed_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 135 → 136.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignAdditionReversedNonpositive` (same-binade группа).
- manifest (134 proof files, 141 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_addition_reversed_nonpositive_core.py`
(20 тестов): сгенерирован из теста slice 8 скриптом; CASES зеркальные
(mL ≤ mR: `(2,1,1,0,2^51)` даёт сумму `−2^-1022`, F=1, scaled=0 — точная).
Замены: positive-тест зеркальный (`mL > mR`), equal-mantissas (симметричен),
подмены `Fraction(1, 2)` genuine; добавлен
`test_positive_container_sign_is_rejected` (точная down/up-мантисса 0 —
изолирован знак). По ходу: ловушка дефолта `sign=True` в мутациях учтена
заранее (урок slice 33): `right_bits` без явного знака — валидный бит.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: negative
  differences позитивов, cross-binade neg/neg, automatic policy F, связь с
  реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–33, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Same-binade mixed-sign addition тем самым закрыт полностью (4/4: slice 7, 8,
33, 34). Кандидаты: negative differences позитивов (same-binade) или
cross-binade neg/neg — на решение владельца. Level 3/4 не объявляется без
отдельного решения владельца.

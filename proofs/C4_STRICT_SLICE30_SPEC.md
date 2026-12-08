# C4-strict slice 30 — same-binade reversed mixed multiplication negative (spec)

Дата: 2026-12-08.
Baseline: `fbbf3d1` (C4-strict slice 29 зелёный на 3 ОС с первой попытки).
Тридцатый slice строгого пути C4: outward для точного отрицательного
произведения в одном бинаде обратной ориентации — левый positive
(`sign = false`), правый negative (`sign = true`), общий экспонент `E` —
с проверенным выходным бинадом F и shift-свидетелем `F + 1075 = 2E + k`.
Зеркало slice 29: `mL * (−mR) = −(mL*mR) < 0`, мост поверх того же
positive-normal multiplication-ядра (slice 3c3) с теми же sign-flipped
order-swapped контейнерами.

## 1. Что уже есть (измерено, не предполагается)

- Slice 29: same-binade left-negative mixed multiplication (k-relation,
  `mixedMulDown/UpBits`, `product_negative_holds`).
- Ревизия остатка C4: same-binade mixed mul/div обеих ориентаций —
  открыто; slice 29 закрыл первую из четырёх.

**Не доказано**: same-binade mixed division (обе ориентации),
same-binade reversed addition, negative differences позитивов,
cross-binade neg/neg, automatic policy F, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignMultiplicationReversedNegative.lean`
(структура slice 29 с переставленными леммами; новые имена дефов
`mixedMulRevDown/UpBits` + decode-леммы — во избежание коллизий со
slice 29):

```text
theorem binary64_mixed_sign_multiplication_reversed_negative_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, F + 1075 = 2E + k,
    left.sign = false, right.sign = true,
    exponents = E, 2^52 ≤ P/2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left * decodeSigned right ≤ decodeSigned negDown
```

Финал — `mL * −mR = −(mL*mR)` (`ring`) + `neg_le_neg`.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM =
  'kernel.binary64_mixed_sign_multiplication_reversed_negative.v1'`.
- Spec: 24 checked facts (зеркало slice 29: `left_sign_positive` /
  `right_sign_negative`, `product_negative_holds`).
- Facts/checker: positive шейп left, negative шейпы right/containers;
  scaled от magnitude-произведения; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (решение slice 29 в силе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 137.
- `proofs/toolchain.json`: +1 allowed claim, 131 → 132.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignMultiplicationReversedNegative`.
- manifest (130 proof files, 137 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_multiplication_reversed_negative_core.py`
(21 тест): сгенерирован из теста slice 29 скриптом с зеркальными
знаками; CASES те же (k-relation от знаков не зависит); container-sign
тест с точной мантиссой down=4. 21/21 с первого запуска.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: same-binade
  mixed div (обе ориентации), same-binade reversed addition, negative
  differences позитивов, cross-binade neg/neg, automatic policy F,
  связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–29, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Same-binade mixed mul обеих ориентаций завершён (slices 29–30).
Кандидаты: same-binade mixed division (обе ориентации), same-binade
reversed addition. Level 3/4 не объявляется без отдельного решения
владельца.

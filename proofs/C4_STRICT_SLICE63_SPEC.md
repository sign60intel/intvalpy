# C4-strict slice 63 — mixed-sign zero sum (G7b) (spec)

Дата: 2026-12-10.
Baseline: `17c0a03` (slice 62 / G7a, CI 3/3).
Восьмой slice G-кластера и закрытие C4-остатка по
`proofs/C4_COVERAGE_MAP.md`: mixed zero-sums — ячейка **G7b**.

## 1. Что уже есть (измерено, не предполагается)

- Slice 6: same-binade negative-normal zero difference, канонический
  positive zero-контейнер `(0, 0)` на zero/subnormal grid.
- Slice 62 (G7a): same-binade positive-normal zero difference.
- Slices 7/8/33/34: same-binade mixed-sign addition (positive /
  nonpositive результаты); точный ноль отвергается `scaled_nonneg`.
- Slices 19/27/26/28 и 41–44: cross/auto mixed-sign addition; точный ноль
  с `E1 = E2` и равными мантиссами отвергается checked-диапазоном.

**Не доказано**: nonzero-суммы в этой конфигурации (они домен
сл. 7/8/33/34), same-sign addition, signed-zero семантика, cross-binade,
связь с реальным `double`.

## 2. Проектное решение для G7b (зафиксировано здесь)

Карта оставляла форму сертификата открытой. Выбрана **orientation-free
same-binade форма**:

- один exponent `E`;
- `left_bits` и `right_bits` — любые знаки, но ровно один negative
  (`left.sign ≠ right.sign`);
- равные мантиссы, `1 ≤ E ≤ 2044`, мантиссы `< 2^52`;
- выход — канонический positive zero-контейнер `(0, 0)`,
  `down_bits = up_bits`, `kind = 'zero'`.

Так как сложение коммутативно и результат — точный ноль, одной claim
достаточно для обеих ориентаций (LnegRpos и LposRneg); отдельные
orientation-specific claims не нужны. Это отличие от сл. 7/8/33/34, где
ориентации различались знаком результата.

Cross/auto mixed-add формы exact-zero подслучай по-прежнему отвергают
через `scaled_nonneg` — это их собственные checked-диапазоны, и они не
являются claims этого slice. Точный ноль сертифицируется этой
zero-sum формой (аналогично тому, как сл. 6/62 — единственная форма для
точного нуля в difference-семействе).

## 3. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignZeroSum.lean`, теорема
`binary64_mixed_sign_zero_sum_outward`:

```text
theorem binary64_mixed_sign_zero_sum_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044,
    left.exponent = right.exponent = E,
    left.mantissa < 2^52, right.mantissa < 2^52,
    left.mantissa = right.mantissa,
    left.sign ≠ right.sign
────────────────────────────────────────────────────────────
decodeSubnormal zeroBits ≤ decodeSigned left + decodeSigned right
  ∧ decodeSigned left + decodeSigned right ≤ decodeSubnormal zeroBits
```

Доказательство: case split по `left.sign`; из `left.sign ≠ right.sign`
выводится знак правого; `decodeSigned` negative-операнда равен
`−decodePositiveNormal`, positive — `decodePositiveNormal`; при равных
экспоненте и мантиссе величины совпадают, значит `(−mL) + mL = 0` (и
обратный порядок); `decodeSubnormal zeroBits = 0`. Без
`sorry`/`admit`/`axiom`/`unsafe`; локальный `lake build` — exit 0
(4613 jobs).

### Python

- `BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM =
  'kernel.binary64_mixed_sign_zero_sum.v1'`.
- Spec: 20 checked facts (зеркало сл. 6 с `mixed_sign_holds` вместо
  двух sign-фактов; `difference_*` → `sum_*`).
- Facts: новые `left_bits`/`right_bits` парсятся mixed-shape хелпером
  `_binary64_mixed_bits_shape` (sign Bool + exponent + mantissa);
  контейнеры — positive zero-shape; остальное — как в сл. 6.
- Non-claims: **39 токенов**. База — набор сл. 6 (38); удалены
  difference-specific `binary64_positive_result_difference` /
  `binary64_negative_result_difference`; добавлены
  `binary64_positive_result_sum`, `binary64_negative_result_sum` и
  `binary64_zero_difference` (zero-difference этим slice не покрыт;
  zero-sum-токена в репозитории нет, снимать нечего).
- Conclusion: `exact_zero_sum_enclosed_by_binary64_zero_container`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 170.
- `proofs/toolchain.json`: +1 allowed claim, 164 → 165.
- `proofs/lakefile.toml`: root `kernel.Binary64MixedSignZeroSum`
  (после сл. 62).
- manifest (163 proof files, 170 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_zero_sum_core.py` (20 тестов):
обе ориентации на всех CASES, mixed-shape парсинг, отказ при
одинаковых знаках, неравных мантиссах, nonzero sum, nonzero endpoint,
неверных bits/kinds/exponents, wire hardening, envelope, hash,
документационный контракт и CI matrix. 20/20 с первого прогона.

## 4. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: nonzero-суммы
  в этой конфигурации (домен 7/8/33/34), same-sign addition, signed-zero
  семантика, cross/auto exact-zero подслучаи (их формы отвергают ноль),
  связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 токенов, состав зафиксирован §3).
- НЕ трогает slices 1–62, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение; ноль — только
  положительный, `−0` вне модели.

## 5. Дальнейший шаг

C4-остаток по карте закрыт (G1–G7b). GATE-3 strict остаётся `BLOCKER`
из-за automatic policy выбора F, связи с реальным `double` (C5 `OPEN`)
и strict Level 3/4 closure. Level 3/4 не объявляется без отдельного
решения владельца.

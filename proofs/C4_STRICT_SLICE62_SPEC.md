# C4-strict slice 62 — positive-normal zero difference (G7a) (spec)

Дата: 2026-12-10.
Baseline: `588511b` (slice 61, CI 3/3 — без отклонений).
Седьмой slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
same pos-pos zero-difference — ячейка **G7a**, зеркало сл. 6.

## 1. Что уже есть (измерено, не предполагается)

- Slice 6: zero-difference boundary для двух negative normal binary64-паттернов
  в одном бинаде с равными мантиссами; канонический positive zero-контейнер
  `(0, 0)` на zero/subnormal grid.
- Slices 1–5: same-binade negative normal arithmetic core.

**Не доказано**: nonzero-разность в этой конфигурации, mixed-sign, signed-zero
семантика, cross-binade, связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64PositiveNormalZeroDifference.lean`,
теорема `binary64_positive_normal_zero_difference_outward` — зеркало сл. 6
для positive operands:

```text
theorem binary64_positive_normal_zero_difference_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, left.sign = false, right.sign = false,
    left.exponent = right.exponent = E,
    left.mantissa < 2^52, right.mantissa < 2^52,
    left.mantissa = right.mantissa
────────────────────────────────────────────────────────────
decodeSubnormal zeroBits ≤ decodeSigned left − decodeSigned right
  ∧ decodeSigned left − decodeSigned right ≤ decodeSubnormal zeroBits
```

где `zeroBits = { sign := false, exponent := 0, mantissa := 0 }`.
Доказательство: `decodeSigned` обоих операндов равен `decodePositiveNormal`;
при равных экспоненте и мантиссе величины совпадают, значит
`mL − mL = 0`; `decodeSubnormal zeroBits = 0`. Без
`sorry`/`admit`/`axiom`/`unsafe`; локальный `lake build` — exit 0
(4611 jobs).

### Python

- `BINARY64_POSITIVE_NORMAL_ZERO_DIFFERENCE_CLAIM =
  'kernel.binary64_positive_normal_zero_difference.v1'`.
- Spec: 21 checked facts (зеркало сл. 6, `left_sign_negative` /
  `right_sign_negative` → `left_sign_positive` / `right_sign_positive`);
  `left_signed` / `right_signed` положительные.
- Non-claims: тот же набор 38 токенов, что у сл. 6 (включая
  `binary64_positive_result_difference`, `binary64_negative_result_difference`,
  `signed_zero_semantics`; `binary64_zero_difference` остаётся покрытым).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 169.
- `proofs/toolchain.json`: +1 allowed claim, 163 → 164.
- `proofs/lakefile.toml`: root
  `kernel.Binary64PositiveNormalZeroDifference` (после сл.-6).
- manifest (162 proof files, 169 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_positive_normal_zero_difference_core.py`
(20 тестов): сгенерирован из теста сл. 6 скриптом (negative → positive):
positive-операнды, `left_signed`/`right_signed` положительные, отказ при
неравных мантиссах, nonzero difference, nonzero endpoint, неверных
bits/kinds/exponents, wire hardening, envelope, hash, документационный
контракт и CI matrix. 20/20 с первого прогона после одной правки
invalid-input мутации (`sign=True` вместо `sign=False`).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: nonzero-разность
  в других конфигурациях, mixed-sign, signed-zero семантика, cross-binade,
  связь с реальным `double` (C5 `OPEN`), G7b.
- НЕ снимает non-claims (38 токенов).
- НЕ трогает slices 1–61, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Остаток по карте: **G7b** (mixed zero-sums — нужна проектная точка: форма
сертификата не выбрана, возможно осознанное исключение) — по решению
владельца. Level 3/4 не объявляется без отдельного решения владельца.

# C4-strict slice 48 — automatic-binade reversed mixed-sign multiplication, negative result (spec)

Дата: 2026-12-09.
Baseline: `11f7ddf` (slice 47, CI 3/3 — без отклонений).
Восьмой slice семейства mixed-sign auto-binade, второй для умножения:
reversed-ориентация (left positive, right negative),
`mL · (−mR) = −(mL · mR) < 0` — результат всегда отрицательный,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 23 без `output_exponent`-witness'а (схема derived-F
сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 23: cross-binade reversed mixed-sign multiplication negative,
  witnessed F (22 checked facts, те же CASES) — шаблон Python/теста.
- Slice 47: non-reversed auto mixed-sign mul (negative) — тот же
  derived-F приём.
- Slices 41–46: auto-add 4/4 + auto-sub 2/2.
- Slice 13: cross-binade multiplication — Lean-ядро.

**Не доказано**: auto mixed-sign div (2 ориентации), auto neg/neg,
automatic *policy* выбора F сверх checked range, связь с реальным
`double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignMultiplicationReversedNegative.lean`
(формулировка и скрипт — зеркало сл. 23, теорема
`binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_outward`;
финал — переиспользование сл.-13 ядра + `neg_le_neg` через
sign-flipped контейнеры):

```text
theorem binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL · mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL·mR) ≤ mL · (−mR) ≤ −floorPos(F, mL·mR)   (negative контейнеры)
```

Нулевого случая нет в принципе: `mL · mR > 0` всегда.
Честная оговорка (как в сл. 41–47): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 23; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_multiplication_reversed_negative.v1'`.
- Spec: 23 checked facts (22 сл.-23 + `output_exponent_consistent`);
  F выводится из `down_bits[0]`; `product_*` факты, `magnitude_product`,
  `down_signed`/`up_signed` сохранены.
- Checker: positive шейп left, negative right/down/up; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 155 (после
  `cross_binade_mixed_sign_multiplication_reversed_negative`).
- `proofs/toolchain.json`: +1 allowed claim, 149 → 150.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignMultiplicationReversedNegative`.
- manifest (148 proof files, 155 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_core.py`
(20 тестов): сгенерирован из теста сл. 23 скриптом; CASES те же 4;
`test_positive_container_sign_is_rejected` сохранён (ловушка — бинад 17);
добавлен `test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  mixed-sign div (2 ориентации), auto neg/neg, automatic policy F,
  связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–47, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 23: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign auto-mul закрыт полностью 2/2 (47 negative + 48 reversed).
Кандидаты: auto mixed-sign div (зеркала сл. 22/24) или auto neg/neg —
на решение владельца. Level 3/4 не объявляется без отдельного решения
владельца.

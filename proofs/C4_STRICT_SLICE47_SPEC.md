# C4-strict slice 47 — automatic-binade mixed-sign multiplication, negative result (spec)

Дата: 2026-12-09.
Baseline: `5b4207f` (slice 46, CI 3/3 — без отклонений).
Седьмой slice семейства mixed-sign auto-binade, первый для умножения:
non-reversed ориентация (left negative, right positive),
`(−mL) · mR = −(mL · mR) < 0` — результат всегда отрицательный,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 21 без `output_exponent`-witness'а (схема derived-F
сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 21: cross-binade mixed-sign multiplication negative, witnessed F
  (22 checked facts, те же CASES) — шаблон Python/теста.
- Slices 41–46: mixed-sign auto-add закрыт 4/4, auto-sub закрыт 2/2 —
  та же идиома derived-F.
- Slice 13: cross-binade multiplication — Lean-ядро.

**Не доказано**: reversed auto-вариант mul (зеркало сл. 23), auto
mixed-sign div (2 ориентации), auto neg/neg, automatic *policy* выбора F
сверх checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignMultiplicationNegative.lean`
(формулировка и скрипт — зеркало сл. 21, теорема
`binary64_automatic_binade_mixed_sign_multiplication_negative_outward`;
финал — переиспользование сл.-13 ядра + `neg_le_neg` через
sign-flipped контейнеры):

```text
theorem binary64_automatic_binade_mixed_sign_multiplication_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = false,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL · mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL·mR) ≤ (−mL) · mR ≤ −floorPos(F, mL·mR)   (negative контейнеры)
```

Нулевого случая нет в принципе: `mL · mR > 0` всегда (произведение
положительных магнитуд), знак результата безусловный.
Честная оговорка (как в сл. 41–46): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 21; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_multiplication_negative.v1'`.
- Spec: 23 checked facts (22 сл.-21 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (negative-контейнер); `product_*`
  факты, `magnitude_product`, `down_signed`/`up_signed` сохранены;
  ceil/floor-наоборот (down=ceil, up=floor).
- Checker: negative шейпы left/down/up, positive right; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 154 (после
  `cross_binade_mixed_sign_multiplication_negative`).
- `proofs/toolchain.json`: +1 allowed claim, 148 → 149.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignMultiplicationNegative`.
- manifest (147 proof files, 154 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_multiplication_negative_core.py`
(20 тестов): сгенерирован из теста сл. 21 скриптом; CASES те же 4;
`test_positive_container_sign_is_rejected` сохранён (ловушка — бинад 17,
как в шаблоне); добавлен `test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  auto mixed-sign mul, auto mixed-sign div (2 ориентации), auto neg/neg,
  automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–46, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 21: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice-48: тот же auto mixed-sign mul, reversed negative
результат (зеркало сл. 23). Level 3/4 не объявляется без отдельного
решения владельца.

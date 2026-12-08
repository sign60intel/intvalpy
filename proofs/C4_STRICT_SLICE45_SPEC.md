# C4-strict slice 45 — automatic-binade mixed-sign subtraction, negative result (spec)

Дата: 2026-12-09.
Baseline: `688e2dd` (slice 44, CI 3/3 — без отклонений).
Пятый slice семейства mixed-sign auto-binade, первый для вычитания:
non-reversed ориентация (left negative, right positive),
`(−mL) − mR = −(mL + mR) < 0` — результат всегда отрицательный,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 20 без `output_exponent`-witness'а (схема derived-F
сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 20: cross-binade mixed-sign subtraction negative, witnessed F
  (22 checked facts, те же CASES) — шаблон Python/теста. В шаблоне-20
  есть copy-paste баг docstring'а чекера («(positive result)» вместо
  «(negative result)»); в сл. 45 docstring исправлен — зафиксировано
  здесь и в генераторе.
- Slices 41–44: mixed-sign auto-add закрыт 4/4 (non-reversed +
  reversed × positive/nonpositive) — идиома derived-F.
- Slice 10: cross-binade addition — Lean-ядро (на sign-stripped паре).

**Не доказано**: reversed auto-вариант sub (зеркало сл. 25, positive),
auto mixed-sign mul/div, auto neg/neg, automatic *policy* выбора F
сверх checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignSubtractionNegative.lean`
(формулировка и скрипт — зеркало сл. 20, теорема
`binary64_automatic_binade_mixed_sign_subtraction_negative_outward`;
финал — переиспользование сл.-10 ядра + `neg_le_neg` через
sign-flipped контейнеры):

```text
theorem binary64_automatic_binade_mixed_sign_subtraction_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = false,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL + mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL+mR) ≤ (−mL) − mR ≤ −floorPos(F, mL+mR)   (negative контейнеры)
```

Нулевого случая нет в принципе: `mL + mR > 0` всегда (сумма магнитуд),
знак результата безусловный — в отличие от add-семейства, где знак
зависит от соотношения магнитуд.
Честная оговорка (как в сл. 41–44): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 20; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_subtraction_negative.v1'`.
- Spec: 23 checked facts (22 сл.-20 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (negative-контейнер); `difference_*`
  факты, `magnitude_sum`, `down_signed`/`up_signed` сохранены;
  ceil/floor-наоборот (down=ceil, up=floor).
- Checker: negative шейпы left/down/up, positive right; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 152 (после
  `cross_binade_mixed_sign_subtraction_negative`).
- `proofs/toolchain.json`: +1 allowed claim, 146 → 147.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignSubtractionNegative`.
- manifest (145 proof files, 152 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_subtraction_negative_core.py`
(20 тестов): сгенерирован из теста сл. 20 скриптом; CASES те же 4;
`test_positive_container_sign_is_rejected` сохранён; добавлен
`test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  auto mixed-sign sub (positive), auto mixed-sign mul/div, auto neg/neg,
  automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–44, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 20: witnessed-вариант остаётся отдельным
  клеймом и тестом (его docstring-баг НЕ правится — вне scope'а slice).

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice-46: тот же auto mixed-sign sub, reversed positive
результат (зеркало сл. 25). Level 3/4 не объявляется без отдельного
решения владельца.

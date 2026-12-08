# C4-strict slice 43 — automatic-binade reversed mixed-sign addition, positive result (spec)

Дата: 2026-12-09.
Baseline: `d7192e1` (slice 42 + CI-deviation note 2/3, macOS infra).
Третий slice семейства mixed-sign auto-binade: reversed-ориентация
(left positive, right negative), `mL > mR` — сумма положительна,
контейнеры positive floor/ceil. Зеркало сл. 26 без
`output_exponent`-witness'а (схема derived-F сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 26: cross-binade reversed mixed-sign addition positive,
  witnessed F (22 checked facts, те же CASES) — шаблон Python/теста.
- Slices 41/42: non-reversed mixed-sign auto-бинад (positive +
  nonpositive) — идиома derived-F.
- Slice 12: cross-binade subtraction positive — Lean-ядро (на паре
  `(left, right)` напрямую, без перестановки).

**Не доказано**: reversed nonpositive auto-вариант (зеркало сл. 28),
auto mixed-sign sub/mul/div, auto neg/neg, automatic *policy* выбора F
сверх checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignAdditionReversedPositive.lean`
(формулировка и скрипт — зеркало сл. 26, теорема
`binary64_automatic_binade_mixed_sign_addition_reversed_positive_outward`;
финал — переиспользование сл.-12 ядра + `linarith`):

```text
theorem binary64_automatic_binade_mixed_sign_addition_reversed_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL − mR) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ mL + (−mR) ≤ upPos   (positive контейнеры, без sign flip)
```

Честная оговорка (как в сл. 41/42): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 26; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_addition_reversed_positive.v1'`.
- Spec: 23 checked facts (22 сл.-26 + `output_exponent_consistent`);
  F выводится из `down_bits[0]`; `sum_positive_holds`,
  `left_sign_positive`/`right_sign_negative` сохранены.
- Checker: positive шейпы left/down/up, negative right; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 150 (после
  `cross_binade_mixed_sign_addition_reversed_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 144 → 145.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignAdditionReversedPositive`.
- manifest (143 proof files, 150 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_addition_reversed_positive_core.py`
(21 тест): сгенерирован из теста сл. 26 скриптом; CASES те же 4;
`test_nonpositive_sum_is_rejected` (negative + zero через правый операнд)
и `test_negative_container_sign_is_rejected` сохранены; добавлен
`test_output_exponent_must_be_consistent`.
21/21 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  nonpositive auto-add, auto mixed-sign sub/mul/div, auto neg/neg,
  automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–42, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 26: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice-44: тот же reversed auto-add, nonpositive результат
(зеркало сл. 28). Level 3/4 не объявляется без отдельного решения
владельца.

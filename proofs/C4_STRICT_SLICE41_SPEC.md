# C4-strict slice 41 — automatic-binade mixed-sign addition, positive result (spec)

Дата: 2026-12-08.
Baseline: `2e6460c` (slice 40 + CI-closure 3/3; deviation поглощена).
Первый slice нового семейства: automatic binade selection для
cross-binade mixed-sign входов. Поточечный mixed-sign на уровне
witnessed-F закрыт полностью (add 4/4 — сл. 19, 26, 27, 28; sub 2/2 —
сл. 20, 25; mul 2/2 — сл. 21, 23; div 2/2 — сл. 22, 24; same-binade —
сл. 7, 8, 29–35), а auto-бинад (сл. 15–18) покрывает только
positive-операнды. Slice-41 переносит схему «derived-F» сл. 15 на
mixed-sign сложение: left negative, right positive, положительный
результат (зеркало сл. 19 без `output_exponent`-witness'а).

## 1. Что уже есть (измерено, не предполагается)

- Slice 19: cross-binade mixed-sign addition positive (21... 22 checked
  facts, witnessed F, те же CASES) — шаблон Python/теста.
- Slice 15: automatic binade selection (derived F из `down_bits[0]` +
  `output_exponent_consistent`) — идиома derived-F.
- Slice 12: cross-binade subtraction positive — Lean-ядро (через сл. 19).

**Не доказано**: nonpositive-вариант auto mixed-sign add, reversed
ориентация, auto mixed-sign sub/mul/div, auto neg/neg, automatic
*policy* выбора F сверх checked range, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignAddition.lean`
(формулировка и скрипт — зеркало сл. 19, переименованная теорема
`binary64_automatic_binade_mixed_sign_addition_outward`; финал —
переиспользование сл.-12 ядра + `linarith`):

```text
theorem binary64_automatic_binade_mixed_sign_addition_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = false,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mR − mL) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ (−mL) + mR ≤ upPos   (positive контейнеры, без sign flip)
```

Честная оговорка: на уровне Lean `F` остаётся параметром с теми же
гипотезами, что в сл. 19 (как и пара сл. 10/15: там сл. 15 — дословно
`exact binary64_positive_normal_outward_rounding`). Различие
witnessed/derived живёт в Python-чеекере, а не в формулировке.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_addition.v1'`.
- Spec: 23 checked facts (22 сл.-19 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (как в сл. 15); `output_exponent`
  witness-входа НЕТ; `sum_positive_holds` сохранён.
- Checker: negative шейп левого, positive остальных; mapping на
  signed/magnitude декоды; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 148 (после
  `cross_binade_mixed_sign_addition_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 142 → 143.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignAddition` (в auto-группе,
  после `AutomaticBinadeSelectionDivision`).
- manifest (141 proof file, 148 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_addition_core.py`
(20 тестов): сгенерирован из теста сл. 19 скриптом; CASES те же 4
(сумма положительна — scaled не зависит от способа получения F).
Замены: убран `output_exponent` из payload; `test_invalid_output_exponent`
мутирует бинад контейнеров; добавлен
`test_output_exponent_must_be_consistent` (расхождение `up_bits`
по экспоненте; идиома сл.-15 теста, адаптированная под dict-wire).
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  nonpositive-вариант и reversed-ориентация auto mixed-sign add,
  auto mixed-sign sub/mul/div, auto neg/neg, automatic policy F
  (выбор F сверх checked range), связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–40, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 19: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice-42: тот же auto mixed-sign add, nonpositive результат
(зеркало сл. 27). Level 3/4 не объявляется без отдельного решения
владельца.

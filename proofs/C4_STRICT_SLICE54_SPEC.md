# C4-strict slice 54 — automatic-binade neg/neg multiplication (spec)

Дата: 2026-12-09.
Baseline: `429ddd2` (slice 53, CI 3/3 — без отклонений).
Четвёртый slice семейства auto neg/neg: оба операнда negative,
`(−mL) · (−mR) = mL · mR > 0` — результат всегда положительный,
контейнеры positive floor/ceil. Зеркало сл. 39 без
`output_exponent`-witness'а (схема derived-F сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 39: cross-binade neg/neg multiplication, witnessed F
  (21 checked fact, те же CASES) — шаблон Python/теста.
- Slices 51–53: auto neg/neg add + sub (negative + positive-difference).
- Slice 13: cross-binade multiplication — Lean-ядро (через accepted
  positive-normal rounding core + `neg_mul_neg`, как в сл. 39).

**Не доказано**: auto neg/neg div (зеркало сл. 40), automatic *policy*
выбора F сверх checked range, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeNegativeNormalMultiplication.lean`
(формулировка и скрипт — зеркало сл. 39, теорема
`binary64_automatic_binade_negative_normal_multiplication_outward`;
финал — `rw [hleft, hright, neg_mul_neg]` + `exact henc`):

```text
theorem binary64_automatic_binade_negative_normal_multiplication_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL · mR) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ (−mL) · (−mR) ≤ upPos   (positive контейнеры, без sign flip)
```

Честная оговорка (как в сл. 51–53): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 39; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM =
  'kernel.binary64_automatic_binade_negative_normal_multiplication.v1'`.
- Spec: 22 checked facts (21 сл.-39 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (positive-контейнер); `product_*`
  факты, `left/right_signed` (neg), `down/up_decoded` (pos) сохранены.
- Checker: negative шейпы операндов, positive контейнеров;
  trusted-base, экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 161 (после
  `cross_binade_negative_normal_multiplication`).
- `proofs/toolchain.json`: +1 allowed claim, 155 → 156.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeNegativeNormalMultiplication`.
- manifest (154 proof files, 161 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_negative_normal_multiplication_core.py`
(20 тестов): сгенерирован из теста сл. 39 скриптом; `components()` с
F-loop (witnessed-F 978 воспроизводится — проверяется фактом
`output_exponent` в `test_facts_recompute`); CASES — 4-ки;
`test_negative_container_sign_is_rejected` сохранён (ловушка — знак
контейнера); добавлен `test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  neg/neg div, automatic policy F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–53, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 39: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice-55: auto neg/neg div (зеркало сл. 40) — закроет auto
neg/neg полностью 5/5 (51 + 52 + 53 + 54 + 55). Level 3/4 не
объявляется без отдельного решения владельца.

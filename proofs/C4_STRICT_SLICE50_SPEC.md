# C4-strict slice 50 — automatic-binade reversed mixed-sign division, negative result (spec)

Дата: 2026-12-09.
Baseline: `555051a` (slice 49, CI 3/3 — без отклонений).
Десятый slice семейства mixed-sign auto-binade, второй для деления:
reversed-ориентация (left positive, right negative),
`mL / (−mR) = −(mL / mR) < 0` — результат всегда отрицательный,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 24 без `output_exponent`-witness'а (схема derived-F
сл. 41). Правый операнд — positive normal decode, следовательно
ненулевой; деление на ноль — вне scope (non-claim).

## 1. Что уже есть (измерено, не предполагается)

- Slice 24: cross-binade reversed mixed-sign division negative,
  witnessed F (22 checked facts, те же CASES) — шаблон Python/теста.
  В тесте-шаблоне зафиксированы no-op ловушки: базовый частный случай
  даёт `-1/2`, поэтому подстановки используют `-1/3`; бинады
  контейнеров — 1022 (частное ~0.5–1).
- Slice 49: non-reversed auto mixed-sign div (negative) — тот же
  derived-F приём.
- Slices 41–48: auto-add 4/4 + auto-sub 2/2 + auto-mul 2/2.
- Slice 14: cross-binade division — Lean-ядро.

**Не доказано**: auto neg/neg, automatic *policy* выбора F сверх
checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignDivisionReversedNegative.lean`
(формулировка и скрипт — зеркало сл. 24, теорема
`binary64_automatic_binade_mixed_sign_division_reversed_negative_outward`;
финал — переиспользование сл.-14 ядра + `neg_le_neg` через
sign-flipped контейнеры):

```text
theorem binary64_automatic_binade_mixed_sign_division_reversed_negative_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL / mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL/mR) ≤ mL / (−mR) ≤ −floorPos(F, mL/mR)   (negative контейнеры)
```

Нулевого случая нет: `mL / mR > 0` всегда (делитель ненулевой).
Честная оговорка (как в сл. 41–49): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 24; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_division_reversed_negative.v1'`.
- Spec: 23 checked facts (22 сл.-24 + `output_exponent_consistent`);
  F выводится из `down_bits[0]`; `quotient_*` факты,
  `magnitude_quotient`, `down_signed`/`up_signed` сохранены.
- Checker: positive шейп left, negative right/down/up; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 157 (после
  `cross_binade_mixed_sign_division_reversed_negative`).
- `proofs/toolchain.json`: +1 allowed claim, 151 → 152.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignDivisionReversedNegative`.
- manifest (150 proof files, 157 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_division_reversed_negative_core.py`
(20 тестов): сгенерирован из теста сл. 24 скриптом; CASES те же 4;
no-op ловушки (`-1/3`, бинады 1022) и `test_positive_container_sign_is_rejected`
сохранены; добавлен `test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  neg/neg, automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–49, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение, деление на ноль.
- НЕ меняет семантику сл. 24: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign auto-div закрыт полностью 2/2 (49 negative + 50 reversed).
Всё семейство mixed-sign auto-binade закрыто 10/10 (41–50). Кандидаты:
auto neg/neg или ревизия остатка GATE-3 — на решение владельца.
Level 3/4 не объявляется без отдельного решения владельца.

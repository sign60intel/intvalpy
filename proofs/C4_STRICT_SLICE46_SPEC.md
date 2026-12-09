# C4-strict slice 46 — automatic-binade reversed mixed-sign subtraction, positive result (spec)

Дата: 2026-12-09.
Baseline: `203afe1` (slice 45, CI 3/3 — без отклонений).
Шестой slice семейства mixed-sign auto-binade, второй для вычитания:
reversed-ориентация (left positive, right negative),
`mL − (−mR) = mL + mR > 0` — результат всегда положительный,
контейнеры positive floor/ceil. Зеркало сл. 25 без
`output_exponent`-witness'а (схема derived-F сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 25: cross-binade reversed mixed-sign subtraction positive,
  witnessed F (22 checked facts, те же CASES) — шаблон Python/теста.
- Slice 45: non-reversed auto mixed-sign sub (negative) — тот же
  derived-F приём на sign-flipped контейнерах.
- Slices 41–44: mixed-sign auto-add закрыт 4/4.
- Slice 10: cross-binade addition — Lean-ядро (на sign-stripped паре).

**Не доказано**: auto mixed-sign mul/div, auto neg/neg, automatic
*policy* выбора F сверх checked range, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignSubtractionReversedPositive.lean`
(формулировка и скрипт — зеркало сл. 25, теорема
`binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_outward`;
финал — переиспользование сл.-10 ядра + `sub_neg_eq`/`linarith`):

```text
theorem binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL + mR) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ mL − (−mR) ≤ upPos   (positive контейнеры, без sign flip)
```

Нулевого случая нет в принципе: `mL + mR > 0` всегда.
Честная оговорка (как в сл. 41–45): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 25; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_subtraction_reversed_positive.v1'`.
- Spec: 23 checked facts (22 сл.-25 + `output_exponent_consistent`);
  F выводится из `down_bits[0]`; `difference_*` факты,
  `left_sign_positive`/`right_sign_negative` сохранены.
- Checker: positive шейпы left/down/up, negative right; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 153 (после
  `cross_binade_mixed_sign_subtraction_reversed_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 147 → 148.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignSubtractionReversedPositive`.
- manifest (146 proof files, 153 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_core.py`
(20 тестов): сгенерирован из теста сл. 25 скриптом; CASES те же 4;
`test_negative_container_sign_is_rejected` сохранён; добавлен
`test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  mixed-sign mul/div, auto neg/neg, automatic policy F, связь с реальным
  `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–45, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 25: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign auto-sub закрыт полностью 2/2 (45 negative + 46 positive).
Кандидаты: auto mixed-sign mul (зеркала сл. 21/23) или auto neg/neg —
на решение владельца. Level 3/4 не объявляется без отдельного решения
владельца.

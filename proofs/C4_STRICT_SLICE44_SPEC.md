# C4-strict slice 44 — automatic-binade reversed mixed-sign addition, nonpositive result (spec)

Дата: 2026-12-09.
Baseline: `c6301ad` (slice 43, CI 3/3 — без отклонений).
Четвёртый slice семейства mixed-sign auto-binade: reversed-ориентация
(left positive, right negative), `mR ≥ mL` — сумма неположительна,
контейнеры sign-flipped order-swapped (down = negated ceil, up = negated
floor). Зеркало сл. 28 без `output_exponent`-witness'а (схема derived-F
сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 28: cross-binade reversed mixed-sign addition nonpositive,
  witnessed F (22 checked facts, те же CASES) — шаблон Python/теста.
- Slices 41/42: non-reversed mixed-sign auto-бинад (positive +
  nonpositive); slice 43: reversed positive.
- Slice 12: cross-binade subtraction positive — Lean-ядро (на паре
  `(right, left)`, с перестановкой операндов).

**Не доказано**: auto mixed-sign sub/mul/div, auto neg/neg, automatic
*policy* выбора F сверх checked range, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive.lean`
(формулировка и скрипт — зеркало сл. 28, теорема
`binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_outward`;
финал — переиспользование сл.-12 ядра на `(right, left)`
+ `neg_le_neg` через sign-flipped контейнеры):

```text
theorem binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = false, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mR − mL) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mR−mL) ≤ mL + (−mR) ≤ −floorPos(F, mR−mL)   (negative контейнеры)
```

Нулевой случай (`mL = mR`) исключён scaled-диапазоном
(`scaledMantissa F 0 = −2^52 < 0`) — домен сл. 6, как и в сл. 28.
Честная оговорка (как в сл. 41–43): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 28; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive.v1'`.
- Spec: 23 checked facts (22 сл.-28 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (negative-контейнер); `sum_nonpositive_holds`,
  `magnitude_difference` (mR − mL), `down_signed`/`up_signed` сохранены;
  ceil/floor-наоборот (down=ceil, up=floor).
- Checker: positive шейп left, negative right/down/up; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 151 (после
  `cross_binade_mixed_sign_addition_reversed_nonpositive`).
- `proofs/toolchain.json`: +1 allowed claim, 145 → 146.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive`.
- manifest (144 proof files, 151 теорема) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_core.py`
(21 тест): сгенерирован из теста сл. 28 скриптом; CASES те же 4;
`test_zero_sum_is_rejected` сохранён без witness-ключа (F выводится из
контейнеров); `test_positive_container_sign_is_rejected` сохранён;
добавлен `test_output_exponent_must_be_consistent`.
21/21 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  mixed-sign sub/mul/div, auto neg/neg, automatic policy F, связь с
  реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–43, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 28: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Mixed-sign auto-add закрыт полностью 4/4 (41 positive + 42 nonpositive +
43 reversed-positive + 44 reversed-nonpositive). Кандидаты: auto
mixed-sign sub (зеркала сл. 20/25) или auto neg/neg — на решение
владельца. Level 3/4 не объявляется без отдельного решения владельца.

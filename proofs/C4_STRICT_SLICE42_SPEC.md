# C4-strict slice 42 — automatic-binade mixed-sign addition, nonpositive result (spec)

Дата: 2026-12-08.
Baseline: `5186d86` (slice 41 + CI-deviation note 2/3, macOS infra).
Второй slice семейства mixed-sign auto-binade: тот же left-neg/right-pos
вход, но `mL ≥ mR` — сумма неположительна, контейнеры sign-flipped
order-swapped (down = negated ceil, up = negated floor). Зеркало сл. 27
без `output_exponent`-witness'а (схема derived-F сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 27: cross-binade mixed-sign addition nonpositive, witnessed F
  (22 checked facts, те же CASES) — шаблон Python/теста.
- Slice 41: первый mixed-sign auto-бинад (positive) — идиома derived-F
  (`F = down_bits[0]` + `output_exponent_consistent`).
- Slice 12: cross-binade subtraction positive — Lean-ядро.

**Не доказано**: reversed-ориентации auto mixed-sign add, auto
mixed-sign sub/mul/div, auto neg/neg, automatic *policy* выбора F сверх
checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeMixedSignAdditionNonpositive.lean`
(формулировка и скрипт — зеркало сл. 27, теорема
`binary64_automatic_binade_mixed_sign_addition_nonpositive_outward`;
финал — переиспользование сл.-12 ядра на паре `(left, right)`
+ `neg_le_neg` через sign-flipped контейнеры):

```text
theorem binary64_automatic_binade_mixed_sign_addition_nonpositive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = false,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL − mR) ≤ 2^52 − 1
────────────────────────────────────────────
−ceilPos(F, mL−mR) ≤ (−mL) + mR ≤ −floorPos(F, mL−mR)   (negative контейнеры)
```

Нулевой случай (`mL = mR`) исключён scaled-диапазоном
(`scaledMantissa F 0 = −2^52 < 0`) — домен сл. 6, как и в сл. 27.
Честная оговорка (как в сл. 41): на уровне Lean `F` — параметр с теми
же гипотезами, что в сл. 27; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM =
  'kernel.binary64_automatic_binade_mixed_sign_addition_nonpositive.v1'`.
- Spec: 23 checked facts (22 сл.-27 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (negative shape — тот же tuple-индекс);
  `sum_nonpositive_holds`, `magnitude_difference`, `down_signed`/
  `up_signed` сохранены; ceil/floor-наоборот (down=ceil, up=floor).
- Checker: negative шейпы left/down/up, positive right; trusted-base,
  экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 149 (после
  `cross_binade_mixed_sign_addition_nonpositive`).
- `proofs/toolchain.json`: +1 allowed claim, 143 → 144.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeMixedSignAdditionNonpositive`.
- manifest (142 proof files, 149 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_mixed_sign_addition_nonpositive_core.py`
(21 тест): сгенерирован из теста сл. 27 скриптом; CASES те же 4
(включая одинаковые мантиссы при разных бинадах); `test_zero_sum_is_rejected`
сохранён без witness-ключа (F выводится из контейнеров);
`test_positive_container_sign_is_rejected` сохранён (ловушка знака
контейнеров изолирована); добавлен
`test_output_exponent_must_be_consistent`.
21/21 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  auto mixed-sign add, auto mixed-sign sub/mul/div, auto neg/neg,
  automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–41, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 27: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Non-reversed mixed-sign auto-add закрыт полностью (41 positive + 42
nonpositive). Кандидаты: reversed-ориентации или auto mixed-sign sub —
на решение владельца. Level 3/4 не объявляется без отдельного решения
владельца.

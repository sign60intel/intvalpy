# C4-strict slice 33 — same-binade reversed addition positive (spec)

Дата: 2026-12-08.
Baseline: `078c7d1` (C4-strict slice 32 зелёный на 3 ОС с первой попытки).
Тридцать третий slice строгого пути C4: outward для точной положительной
суммы в одном бинаде обратной ориентации — левый positive
(`sign = false`), правый negative (`sign = true`), общий экспонент `E`,
`right.mantissa < left.mantissa` — с проверенным выходным бинадом F и
shift-свидетелем `E = F + k`. Зеркало slice 7: `mL + (−mR) = mL − mR > 0`,
мост поверх positive-normal subtraction-ядра (slice 3c3) на прямой паре
`(left, right)` с positive floor/ceil контейнерами без sign flip.

## 1. Что уже есть (измерено, не предполагается)

- Slice 7: same-binade left-negative mixed addition positive (мост +
  subtraction-ядро на переставленной паре, positive контейнеры).
- Slice 26: cross-binade reversed addition positive (мост + slice-12).
- Ревизия остатка C4: same-binade reversed addition — открыто обеими
  результатами; slice 33 закрывает positive.

**Не доказано**: same-binade reversed addition nonpositive (mR ≥ mL),
negative differences позитивов, cross-binade neg/neg, automatic policy F,
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64MixedSignAdditionReversedPositive.lean`
(структура slice 7: let-бридж, `of_sign_false`-контейнеры через `dsimp`,
`rw [...]` + `constructor <;> linarith`):

```text
theorem binary64_mixed_sign_addition_reversed_positive_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, E = F + k,
    left.sign = false, right.sign = true,
    exponents = E, right.mantissa < left.mantissa,
    2^52 ≤ (mL − mR)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned posDown ≤ decodeSigned left + decodeSigned right ≤ decodeSigned posUp
```

Ядро вызывается на прямой паре `(leftPos, rightPos)` (в slice 7 —
переставленная, т.к. там нужна разность `mR − mL`). Финал — `linarith`
(`mL + −mR` против `mL − mR`), как в slice 7.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM =
  'kernel.binary64_mixed_sign_addition_reversed_positive.v1'`.
- Spec: 24 checked facts (зеркало slice 7: `left_sign_positive` /
  `right_sign_negative`, `sum_positive_holds` = `mR < mL ∧ 0 < sum`,
  `mantissa_difference = mL − mR`, shift-guard `> 2044`, relation
  `E = F + k`, positive контейнеры).
- Checker: positive шейп left/down/up, negative шейп right; mapping на
  signed/positive декоды; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (решение slices 29–32 в силе; токен
  `mixed_sign_binary64_addition` = general mixed addition, как в
  slices 19/26–28).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 140 (вставлена после
  same-binade `mixed_sign_addition_nonpositive`).
- `proofs/toolchain.json`: +1 allowed claim, 134 → 135.
- `proofs/lakefile.toml`: root
  `kernel.Binary64MixedSignAdditionReversedPositive` (same-binade группа).
- manifest (133 proof files, 140 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_mixed_sign_addition_reversed_positive_core.py`
(20 тестов): сгенерирован из теста slice 7 скриптом; CASES зеркальные
(mL > mR: `(2,1,1,2^51,0)` даёт сумму `2^-1022`, F=1, scaled=0 — точная).
Замены: nonpositive-тест зеркальный (`mR ≥ mL`), equal-mantissas,
подмены `Fraction(1, 2)` genuine; добавлен
`test_negative_container_sign_is_rejected` (точная down-мантисса 0 —
изолирован знак). По ходу: мутация `right_bits` без явного знака —
дефолт `sign=True`, т.е. валидный бит (поймано 1 падением);
исправлено на `sign=False`. 20/20 после фикса.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: reversed
  addition nonpositive, negative differences позитивов, cross-binade
  neg/neg, automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–32, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидат slice 34: same-binade reversed addition nonpositive (зеркало
slice 8). Level 3/4 не объявляется без отдельного решения владельца.

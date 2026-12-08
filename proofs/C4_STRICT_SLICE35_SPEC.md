# C4-strict slice 35 — same-binade positive subtraction, negative result (spec)

Дата: 2026-12-08.
Baseline: `3013452` (C4-strict slice 34 зелёный на 3 ОС с первой попытки).
Тридцать пятый slice строгого пути C4: outward для точной неположительной
разности двух positive normals в одном бинаде — оба `sign = false`, общий
экспонент `E`, `left.mantissa ≤ right.mantissa` — с проверенным выходным
бинадом F и shift-свидетелем `E = F + k`. Формула:
`mL − mR = −(mR − mL) ≤ 0`; мост поверх positive-normal subtraction-ядра
(slice 3c3) на переставленной паре `(right, left)` с sign-flipped
order-swapped negative контейнерами (down = neg(ceil), up = neg(floor)).

## 1. Что уже есть (измерено, не предполагается)

- Slice 3c3: positive-normal subtraction core (`mR ≤ mL`, positive
  контейнеры) — ядро, на которое опирается мост.
- Slices 2/2b: negative-normal subtraction minus/plus (оба negative;
  24 факта со знаками, negation symmetry) — шаблон Python/теста.
- Slices 7/8/33/34: mixed-sign мосты через то же ядро (swapped pair,
  sign flip) — отработанная идиома, все сборки с первой попытки.
- Ревизия остатка C4: same-binade negative differences позитивов —
  открыто; slice 35 закрывает.

**Не доказано**: cross-binade neg/neg, automatic policy F, связь с реальным
`double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64PositiveNormalSubtractionNegative.lean`
(структура slice 8/34: `posSubNegDownBits/UpBits` через sign-flipped
`subtractionUpBits/subtractionDownBits` на переставленной паре, финал
`neg_le_neg` + `constructor <;> linarith`):

```text
theorem binary64_positive_normal_subtraction_negative_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, E = F + k,
    left.sign = false, right.sign = false,
    exponents = E, left.mantissa ≤ right.mantissa,
    2^52 ≤ (mR − mL)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned negUp ≤ decodeSigned left − decodeSigned right ≤ decodeSigned negDown
```

Ядро вызывается на переставленной паре `(rightPos, leftPos)` (как в slice
7/34). Цель — разность декодов `−`, не сумма. Финал — `neg_le_neg` +
`linarith`, как в slice 8/34. Без `sorry`/`admit`/`axiom`/`unsafe`; сборка
с первой попытки (4610 jobs).

### Python

- `BINARY64_POSITIVE_NORMAL_SUBTRACTION_NEGATIVE_CLAIM =
  'kernel.binary64_positive_normal_subtraction_negative.v1'`.
- Spec: 24 checked facts (словарь negative-normal subtraction slice 2:
  `difference_matches_recomputed`, `difference_nonpositive_holds`,
  `down_le_difference`, `difference_le_up`, `outward_subtraction_holds`;
  знаки `left_sign_positive` / `right_sign_positive`; negative контейнеры
  с ceil/floor-перестановкой; shift-guard `> 2044`; relation `E = F + k`).
- Checker: positive шейпы left/right, negative шейпы down/up; mapping на
  signed/magnitude декоды с негацией; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (прецедент subtraction-slice'ов 25/26 в
  силе; побайтовое равенство телу slice 33 проверено программно).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 142 (вставлена в
  same-binade subtraction-окрестность, после `negative_normal_subtraction_positive`).
- `proofs/toolchain.json`: +1 allowed claim, 136 → 137.
- `proofs/lakefile.toml`: root
  `kernel.Binary64PositiveNormalSubtractionNegative` (группа positive-normal
  core'ов, рядом с `Binary64PositiveNormalSubtraction`).
- manifest (135 proof files, 142 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_positive_normal_subtraction_negative_core.py`
(21 тест): сгенерирован из теста slice 2 скриптом; CASES зеркальные
(mL ≤ mR: `(2,1,1,0,2^51)` даёт разность `−2^-1022`, F=1, scaled=0 —
точная). `bits()` переключён на дефолт `sign=False` с явными `sign=True`
для negative контейнеров. Замены: positive-тест, swapped payloads,
genuine `Fraction(1, 2)`; добавлены `test_equal_mantissas_out_of_range_are_rejected`
(ноль — slice 6) и `test_positive_container_sign_is_rejected` (точная
down/up-мантисса 0 — изолирован знак). По ходу: в новом container-тесте
мутация `sign=True` оказалась валидным битом при новом дефолте (поймано 1
падением); исправлено на дефолтный `sign=False`. 21/21 после фикса.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: cross-binade
  neg/neg, automatic policy F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–34, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Same-binade вычитание позитивов тем самым закрыто полностью (nonnegative —
ядро 3c3, negative — slice 35). Кандидат slice 36: cross-binade neg/neg
(открывает новое подсемейство, минимум 2 slice'а). Level 3/4 не объявляется
без отдельного решения владельца.

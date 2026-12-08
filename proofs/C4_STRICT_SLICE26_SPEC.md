# C4-strict slice 26 — reversed mixed-sign addition positive (spec)

Дата: 2026-12-08.
Baseline: `c69a302` (C4-strict slice 25 зелёный на 3 ОС с первой попытки).
Двадцать шестой slice строгого пути C4: outward для точной положительной
суммы обратной ориентации — левый positive (`sign = false`, бинад
`E1`), правый negative (`sign = true`, бинад `E2`, возможно `E2 ≠ E1`),
магнитуда левого больше — с проверенным выходным бинадом F. Зеркало
slice 19: тот же мост поверх того же cross-binade subtraction-ядра
(slice 12): `mL + (−mR) = mL − mR > 0`, контейнеры — positive
floor/ceil без sign flip. Этим завершается mixed-sign add/sub-покрытие
обеих ориентаций (slices 19/20/25/26) и весь 8-кейсовый cross-binade
mixed-sign набор (slices 19–26).

## 1. Что уже есть (измерено, не предполагается)

- Slice 19: mixed-sign addition positive левой ориентации
  ((-mL) + mR, ядро — slice-12 subtraction на паре (right, left)).
- Slice 12: cross-binade subtraction positive (E1/E2/F).
- Slices 20–25: остальные mixed-sign ориентации/операции.

**Не доказано**: nonpositive случаи обеих ориентаций сложения
(где `|mL| ≤ |mR|`), automatic policy F, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignAdditionReversedPositive.lean`
(мост slice 19 с переставленными леммами, ядро — slice 12 на
НЕпереставленной паре `(leftPos, rightPos)`):

```text
theorem binary64_cross_binade_mixed_sign_addition_reversed_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = false, right.sign = true,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (mL − mR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned posDown ≤ decodeSigned left + decodeSigned right ≤ decodeSigned posUp
```

Доказательство: stripped-копии, `hleft` через `of_sign_false`,
`hright` через `of_sign_true`, вызов
`binary64_cross_binade_subtraction_positive_outward E1 E2 F`,
контейнеры — positive (`of_sign_false` + `rfl`), финал —
`rw [hleft, hright, hdown_eq, hup_eq]` + `linarith [hlo/hhi]`
(`mL + −mR` против `mL − mR` закрывает `linarith` без ручного
`sub_neg_eq_add`).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_addition_reversed_positive.v1'`.
- Spec: 22 checked facts (зеркало slice 19: те же `sum_*`-имена,
  `left_sign_positive` / `right_sign_negative`,
  `sum_positive_holds` — строгим рациональным `0 <`,
  `outward_addition_holds`).
- Facts: левый — positive shape, правый — negative shape; контейнеры —
  positive shape (без flip); `sum = left_signed + right_signed`;
  scaled от суммы; `down = floor`, `up = ceil`; положительность зависит
  от порядка (`mL > mR`) — как в slice 19.
- Checker: positive шейпы для left/down/up, negative для right;
  trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 133
  (`excluded_claims` = 39, канонический набор; в `formal_statement`
  явно исключены nonpositive-кейс и left-negative ориентация).
- `proofs/toolchain.json`: +1 allowed claim, 127 → 128.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignAdditionReversedPositive`.
- manifest (126 proof files, 133 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_addition_reversed_positive_core.py`
(20 тестов): сгенерирован из теста slice 19 скриптом с assert'ами
уникальности; CASES зеркальные `(521,520)/(601,600)/(1000,999)/(520,520)`
(левая магнитуда больше); nonpositive-тест зеркальный (negative:
right E=522 превышает left; zero: равные магнитуды) — сохранён, т.к.
положительность зависит от порядка; добавлен
`test_negative_container_sign_is_rejected` (как в slice 25);
базовый кейс `(521,520,0,0)` даёт F=520, сумму `2^-503` (не круглая —
no-op ловушек нет). 20/20 с первого запуска.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: nonpositive
  cross-binade mixed-sign суммы, automatic policy F, связь с реальным
  `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–25, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Весь 8-кейсовый cross-binade mixed-sign набор завершён (slices 19–26:
add/sub × positive/negative × left-neg/right-neg).
Кандидаты: nonpositive cross-binade mixed-sign суммы, automatic
policy F, либо фиксация остатка C4 strict. Level 3/4 не объявляется без
отдельного решения владельца.

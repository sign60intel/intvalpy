# C4-strict slice 60 — witnessed cross-binade neg-neg subtraction, positive difference (spec)

Дата: 2026-12-09.
Baseline: `bae6660` (slice 59 + CI-deviation 2/3, macOS infra-cancelled).
Пятый slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
witnessed cross-binade neg-neg sub pos-результат — ячейка **G5**, зеркало
свежего сл. 53. Закрывает witnessed cross-binade neg/neg семейство
полностью 5/5 (36 add + 37 sub-neg + 38 sub-neg + 39 mul + 40 div + 60
sub-pos).

## 1. Что уже есть (измерено, не предполагается)

- Slice 53: auto neg-neg sub pos-результат (derived-F; Lean — fresh
  композиция ядра сл. 12 через sign-stripped копии).
- Slice 12: `binary64_cross_binade_subtraction_positive_outward` —
  accepted cross-binade positive core (Lean-only, БЕЗ sign-гипотез).
- Slice 40: witnessed cross-binade neg-neg div (форма сертификата
  с F-witness — образец checker-формы для G5).
- Slices 36–40: witnessed cross-binade neg/neg 4/4 (без pos-разности).

**Не доказано**: G6 (auto pos-pos sub neg), G7a/G7b (zero-семейство),
automatic policy F, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeNegativeNormalSubtractionPositive.lean`,
теорема `binary64_cross_binade_negative_normal_subtraction_positive_outward` —
fresh-композиция ядра сл. 12, ПРОЩЕ сл. 53: ядро не требует
sign-гипотез, поэтому sign-stripped копии (`leftPos`/`rightPos`) и мосты
`hscaled_*`/`hdown_eq`/`hup_eq` не нужны — пара `(right, left)` подаётся
напрямую:

```text
theorem binary64_cross_binade_negative_normal_subtraction_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mR − mL) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ (−mL) − (−mR) ≤ upPos
  (positive контейнеры; финал rw + linarith по henc, без rw over containers)
```

Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM =
  'kernel.binary64_cross_binade_negative_normal_subtraction_positive.v1'`.
- Spec: 22 checked facts (23 сл.-53 минус `output_exponent_consistent`);
  F — checked witness (обратный transform сл. 41: derived-F → witness).
- Facts: та же signed-арифметика, что в сл. 53
  (`difference = left_signed − right_signed`, `difference_positive_holds`);
  контейнеры positive.
- Checker: `output_exponent` в integer-проверках; сообщения в форме
  сл. 40 (`cross-binade negative normal subtraction ...`, артикль `a`).
- Non-claims: **канон-39**, побайтовое равенство телу сл. 55 (тело сл. 53
  тоже канон — проверено в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 167 (после
  `automatic_binade_negative_subtraction_positive` — зеркальная смежность).
- `proofs/toolchain.json`: +1 allowed claim, 161 → 162.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeNegativeNormalSubtractionPositive`
  (после сл.-38 — witnessed neg/neg кластер).
- manifest (160 proof files, 167 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_negative_normal_subtraction_positive_core.py`
(20 тестов): сгенерирован из теста сл. 53 скриптом с обратным
transform'ом (witnessed-F): `components()` с `output_exponent`-параметром
(без F-loop); CASES — 5-ки с F, вычисленным тем же loop'ом
(520/599/999/470 — совпало с ручным расчётом); `witness_payload` с
F-witness + assert F; spec-тест len 22; invalid-output-exponent —
witness-форма (как сл. 40); consistency-тест УДАЛЁН (нет derived-F);
мёртвый первый `test_nonpositive_difference_is_rejected` УДАЛЁН
(никогда не исполнялся — перекрыт одноимённым вторым; жив mirror-swap
вариант сохранён); добавлен `output_exponent`-float-mutation (как сл. 40).
20/20 с первого прогона (генератор падал 4 раза на якорях до записи
файла — файл правился только скриптом, ручных правок нет).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: G6, G7a/G7b,
  automatic policy выбора F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–59, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 53, сл. 12, сл. 36–40.

## 4. Дальнейший шаг (после зелёного CI)

Остаток по карте: **G6** (auto pos-pos sub neg, зеркало 37) и
**G7a/G7b** (нужны решения по zero-семейству) — по решению владельца.
Level 3/4 не объявляется без отдельного решения владельца.

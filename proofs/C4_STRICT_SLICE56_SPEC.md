# C4-strict slice 56 — same-binade positive addition (spec)

Дата: 2026-12-09.
Baseline: `9c09ca2` (slice 55, CI 3/3 — без отклонений).
Первый slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
same-binade positive add — ячейка **G1**, зеркало сл. 1.

## 1. Что уже есть (измерено, не предполагается)

- Slice 1: same-binade neg-neg addition (single-`exponent` форма,
  average-based scaled, sign-flipped контейнеры).
- WP-3 slice 3c1: `binary64_positive_normal_addition_outward` —
  accepted same-binade positive core (Lean-only, без Python-сертификата).
- Slice 10: cross-binade positive add (другая форма сертификата —
  E1/E2/F-witness; SAME-ячейку не закрывает).
- Coverage-карта остатка: `proofs/C4_COVERAGE_MAP.md` (G1–G7).

**Не доказано**: G2–G7 (same pos-pos sub-pos/mul/div, cross neg-neg sub
pos, auto pos-pos sub neg, zero-семейство), automatic policy F, связь с
реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64PositiveSameBinadeAddition.lean`,
теорема `binary64_positive_same_binade_addition_outward` — рестейтмент
принятого ядра 3c1 через тождественный знаковый мост:

```text
theorem binary64_positive_same_binade_addition_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, left.sign = false, right.sign = false,
    exponents = E, mantissas < 2^52
────────────────────────────────────────────
downPos ≤ decodeSigned left + decodeSigned right ≤ upPos
  (positive контейнеры в E+1, down = floor, up = ceil, без swap)
```

Финал — `rw [decodeSigned_of_sign_false × 2]` + `exact 3c1` (параллель
мостам сл. 36–40/51–55, где мост — `neg_*` лемма).
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM =
  'kernel.binary64_positive_same_binade_addition.v1'`.
- Spec: 19 checked facts (зеркало 19 фактов сл. 1;
  `left/right_sign_positive` вместо negative); single-`exponent` форма,
  average-based scaled, контейнеры в E+1 positive без swap.
- Checker: positive шейпы всех четырёх контейнеров (`_binary64_bits_shape`);
  общий хэлпер `_binary64_negative_bits_shape` НЕ дублируется (остаётся
  в блоке сл. 1); trusted-base, экспорт.
- Non-claims: **канон-39** (стандарт слайсов 15+) — осознанно отличается
  от старого списка сл. 1 (там 20 suffix-токенов, нет negative_difference/
  zero_difference и др.). Отклонение зафиксировано здесь, а не умолчано.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 163 (после
  `negative_normal_addition`).
- `proofs/toolchain.json`: +1 allowed claim, 157 → 158.
- `proofs/lakefile.toml`: root
  `kernel.Binary64PositiveSameBinadeAddition` (после сл.-1).
- manifest (156 proof files, 163 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_positive_same_binade_addition_core.py` (19 тестов):
сгенерирован из теста сл. 1 скриптом; `bits()` дефолт `sign=False`;
`decode`/`components` без отрицания (down = floor, up = ceil в E+1);
CASES те же; знаковая ловушка инвертирована (`sign=True` отвергается);
симметрия-тест заменён на floor/ceil-версию; spec-тест проверяет
канон-список + 2 assertNotIn (automatic/cross).
19/19 с первого прогона (генератор падал 4 раза на якорях до записи
файла — файл правился только скриптом, ручных правок нет).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: G2–G7,
  automatic policy выбора F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–55, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 1 и ядра 3c1: оба остаются отдельными
  клеймами.

## 4. Дальнейший шаг (после зелёного CI)

Следующий кандидат G-кластера — G2 (same pos-pos sub pos-результат,
зеркало сл. 3) — по решению владельца. Level 3/4 не объявляется без
отдельного решения владельца.

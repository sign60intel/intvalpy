# C4-strict slice 58 — same-binade positive multiplication (spec)

Дата: 2026-12-09.
Baseline: `9a8beab` (slice 57, CI 3/3 — без отклонений).
Третий slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
same-binade pos-pos mul — ячейка **G3**, зеркало сл. 4.

## 1. Что уже есть (измерено, не предполагается)

- Slice 4: same-binade neg-neg mul (single-`exponent` + witness
  F + 1075 = 2·E + k, positive контейнеры — произведение всегда > 0).
- WP-3 slice 3c3: `binary64_positive_normal_multiplication_outward` —
  accepted same-binade positive core (Lean-only).
- Slices 56/57: same pos add / pos-pos sub pos (первые G-кластера,
  канон-39 подтверждён).

**Не доказано**: G4 (same pos div), G5 (cross neg-neg sub pos), G6
(auto pos-pos sub neg), G7a/G7b (zero-семейство), automatic policy F,
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64PositiveSameBinadeMultiplication.lean`,
теорема `binary64_positive_same_binade_multiplication_outward` —
рестейтмент принятого ядра 3c3 через тождественный знаковый мост:

```text
theorem binary64_positive_same_binade_multiplication_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, F + 1075 = 2·E + k,
    left.sign = false, right.sign = false,
    exponents = E, mantissas < 2^52,
    2^52 ≤ P/2^k ≤ 2^53 − 1
────────────────────────────────────────────
downPos ≤ decodeSigned left * decodeSigned right ≤ upPos
```

Финал — `rw [decodeSigned_of_sign_false × 2]` + `exact 3c3` (параллель
сл. 56/57; сл. 4 дополнительно определял wrapper-def'ы и `hprod`-мост
для `(-mL)·(−mR)` — здесь не нужны: произведение уже `mL·mR`,
контейнеры 3c3 уже positive). Без wrapper-def'ов и rfl-лемм.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_POSITIVE_SAME_BINADE_MULTIPLICATION_CLAIM =
  'kernel.binary64_positive_same_binade_multiplication.v1'`.
- Spec: 26 checked facts (зеркало 26 фактов сл. 4;
  `left/right_sign_positive`); single-`exponent` + shift-witness форма
  F + 1075 = 2·E + k; произведение магнитуд без изменений.
- Checker: positive шейпы операндов; trusted-base, экспорт.
- Non-claims: **канон-39** (стандарт слайсов 15+ — осознанно отличается
  от старого списка сл. 4, где 21 suffix-токен включая
  `binary64_exact_product` и `mixed_sign_binary64_arithmetic`).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 165 (после
  `negative_normal_multiplication`).
- `proofs/toolchain.json`: +1 allowed claim, 159 → 160.
- `proofs/lakefile.toml`: root
  `kernel.Binary64PositiveSameBinadeMultiplication` (после сл.-4).
- manifest (158 proof files, 165 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_positive_same_binade_multiplication_core.py`
(20 тестов): сгенерирован из теста сл. 4 скриптом; CASES те же
(произведение магнитуд не зависит от знаков); `bits()` дефолт
`sign=False`; знаковая ловушка input-flip инвертирована, output-flip
сохранён; inexact-probe (down 3 / up 4) и lower-bound probe — без
изменений (арифметика та же); spec-тест проверяет канон-список, len 23
и 2 assertNotIn (automatic/cross — `binary64_multiplication`-NotIn сл. 4
снят: канон его исключает, зафиксировано в AUDIT N2/N3).
20/20 с первого прогона (генератор падал 3 раза на якорях до записи
файла — файл правился только скриптом, ручных правок нет).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: G4, G5/G6,
  G7a/G7b, automatic policy выбора F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–57, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 4 и ядра 3c3.

## 4. Дальнейший шаг (после зелёного CI)

Следующий кандидат G-кластера — G4 (same pos-pos div, зеркало сл. 5) —
по решению владельца. Level 3/4 не объявляется без отдельного решения
владельца.

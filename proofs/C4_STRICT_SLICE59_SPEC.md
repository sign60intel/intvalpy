# C4-strict slice 59 — same-binade positive division (spec)

Дата: 2026-12-09.
Baseline: `e4f7c9e` (slice 58, CI 3/3 — без отклонений).
Четвёртый slice G-кластера (закрытие C4-остатка по `proofs/C4_COVERAGE_MAP.md`):
same-binade pos-pos div — ячейка **G4**, зеркало сл. 5. Закрывает
same-positive кластер полностью 4/4 (G1 add + G2 sub + G3 mul + G4 div).

## 1. Что уже есть (измерено, не предполагается)

- Slice 5: same-binade neg-neg div (single-`exponent` + witness
  F + k = 1023, positive контейнеры — частное всегда > 0).
- WP-3 slice 3c4: `binary64_positive_normal_division_outward` —
  accepted same-binade positive core (Lean-only).
- Slices 56/57/58: same pos add / sub-pos / mul (первые G-кластера,
  канон-39 подтверждён).

**Не доказано**: G5 (cross neg-neg sub pos), G6 (auto pos-pos sub neg),
G7a/G7b (zero-семейство), automatic policy F, связь с реальным `double`,
IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64PositiveSameBinadeDivision.lean`,
теорема `binary64_positive_same_binade_division_outward` — рестейтмент
принятого ядра 3c4 через тождественный знаковый мост:

```text
theorem binary64_positive_same_binade_division_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, F + k = 1023,
    left.sign = false, right.sign = false,
    exponents = E, mantissas < 2^52,
    2^52 ≤ 2^(52+k)·(mL/mR) ≤ 2^53 − 1
────────────────────────────────────────────
downPos ≤ decodeSigned left / decodeSigned right ≤ upPos
```

Финал — `rw [decodeSigned_of_sign_false × 2]` + `exact 3c4` (параллель
сл. 56/57/58; сл. 5 дополнительно определял wrapper-def'ы, decode-леммы
и `hquot`-мост через `ring` для `(-mL)/(−mR)` — здесь не нужны:
частное уже `mL/mR`, контейнеры 3c4 уже positive). Без wrapper-def'ов
и rfl-лемм.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4611 jobs).

### Python

- `BINARY64_POSITIVE_SAME_BINADE_DIVISION_CLAIM =
  'kernel.binary64_positive_same_binade_division.v1'`.
- Spec: 26 checked facts (зеркало 26 фактов сл. 5;
  `left/right_sign_positive`); single-`exponent` + witness форма
  F + k = 1023; частное магнитуд без изменений; extra guards сл. 5
  (mantissa-range, shift-range −3012..1022) сохранены как есть
  (знак-инвариантны); guard-комментарий — sign-neutral wording.
- Checker: positive шейпы операндов; trusted-base, экспорт.
- Non-claims: **канон-39** (стандарт слайсов 15+ — осознанно отличается
  от старого списка сл. 5, где 10-токенный префикс
  `verified_compiled_kernel/...` + 28 suffix-токенов включая
  `binary64_exact_quotient` и `mixed_sign_binary64_arithmetic`).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 166 (после
  `negative_normal_division`).
- `proofs/toolchain.json`: +1 allowed claim, 160 → 161.
- `proofs/lakefile.toml`: root
  `kernel.Binary64PositiveSameBinadeDivision` (после сл.-5).
- manifest (159 proof files, 166 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_positive_same_binade_division_core.py`
(20 тестов): сгенерирован из теста сл. 5 скриптом; CASES те же
(частное магнитуд знак-инвариантно); `bits()` дефолт `sign=False`;
знаковая ловушка input-flip инвертирована, output-flip и
mantissa/binade-probes сохранены; unit-quotient и shifted-probes — без
изменений (арифметика та же); spec-тест проверяет канон-список, len 23
и 2 assertNotIn (automatic/cross — `binary64_division`-NotIn сл. 5 снят:
канон его исключает, зафиксировано в AUDIT N2/N3).
20/20 с первого прогона (генератор падал 3 раза на якорях до записи
файла — файл правился только скриптом, ручных правок нет).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: G5/G6,
  G7a/G7b, automatic policy выбора F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–58, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 5 и ядра 3c4.

## 4. Дальнейший шаг (после зелёного CI)

Same-positive кластер закрыт 4/4. Следующие кандидаты — G5 (cross
neg-neg sub pos, зеркало свежего 53) и G6 (auto pos-pos sub neg,
зеркало 37) — по решению владельца. Level 3/4 не объявляется без
отдельного решения владельца.

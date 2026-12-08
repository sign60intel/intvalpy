# C4-strict slice 40 — cross-binade neg-neg division (spec)

Дата: 2026-12-08.
Baseline: `fdba229` (slice 39 + CI-deviation note; slice 39 CI: Tests +
Proof 2/3 зелёные, macOS infra-blocked).
Сороковой slice строгого пути C4 — cross-binade деление двух negative
normals: оба `sign = true`, входные экспоненты `E1`, `E2`, с проверенным
выходным бинадом F. Формула: `(−mL) / (−mR) = mL / mR > 0`; мост:
`neg_div_neg_eq` + accepted positive-normal outward-rounding ядро на
частном магнитуд, контейнеры — positive floor/ceil (без sign flip).

## 1. Что уже есть (измерено, не предполагается)

- Slice 14: cross-binade division (оба positive, 19 фактов, прямое
  применение rounding-ядра) — шаблон Python/теста.
- Slice 39: cross-binade neg/neg multiplication (тот же приём через
  `neg_mul_neg`).

**Не доказано**: cross-binade mixed-sign остатки, automatic policy F
(следующий кандидат — slice 15+ уже покрыты? нет: auto-policy F открыта),
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeNegativeNormalDivision.lean`
(структура slice 14 + знаки; финал `rw [hleft, hright, neg_div_neg_eq]` +
`exact henc`):

```text
theorem binary64_cross_binade_negative_normal_division_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (magL / magR) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodePositiveNormal downPos ≤ decodeSigned left / decodeSigned right ≤ decodePositiveNormal upPos
```

Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM =
  'kernel.binary64_cross_binade_negative_normal_division.v1'`.
- Spec: 21 checked fact (словарь slice 14 + `left_sign_negative` /
  `right_sign_negative`; scaled на частном магнитуд; positive
  floor/ceil контейнеры; сохранён mantissa range-guard slice 14).
- Checker: negative шейпы операндов, positive шейпы контейнеров; mapping
  на signed/magnitude декоды; trusted-base, экспорт.
- Non-claims: канон-39 побайтово (побайтовое равенство телу slice 33
  проверено программно).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 147 (после
  `cross_binade_division`).
- `proofs/toolchain.json`: +1 allowed claim, 141 → 142.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeNegativeNormalDivision` (рядом с
  `Binary64CrossBinadeDivision`).
- manifest (140 proof files, 147 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_negative_normal_division_core.py`
(19 тестов): сгенерирован из теста slice 14 скриптом; CASES те же 2
(частное положительно — scaled не зависит от знаков). Замены: знаки/шейпы
операндов, signed частное; genuine `Fraction(1, 2)`; добавлен
`test_negative_container_sign_is_rejected` (изолирован знак через
dict-flip). Знаки операндов — дефолтный `sign=True` (negative), без
ловушек: мутации невалидны по паттерну, а не по знаку (проверено).
19/19 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  cross-binade mixed-sign остатки, automatic policy F, связь с реальным
  `double` (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–39, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: cross-binade mixed-sign остатки или automatic policy F —
на решение владельца. Level 3/4 не объявляется без отдельного решения
владельца.

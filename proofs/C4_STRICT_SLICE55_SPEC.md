# C4-strict slice 55 — automatic-binade neg/neg division (spec)

Дата: 2026-12-09.
Baseline: `c66437e` (slice 54, CI 3/3 — без отклонений).
Пятый и последний slice семейства auto neg/neg: оба операнда negative,
`(−mL) / (−mR) = mL / mR > 0` — результат всегда положительный,
контейнеры positive floor/ceil. Зеркало сл. 40 без
`output_exponent`-witness'а (схема derived-F сл. 41).

## 1. Что уже есть (измерено, не предполагается)

- Slice 40: cross-binade neg-neg division, witnessed F
  (21 checked fact, те же CASES) — шаблон Python/теста.
- Slices 51–54: auto neg/neg add + sub (negative + positive-difference)
  + mul — семейство derived-F.
- Slice 14: cross-binade division — Lean-ядро (через accepted
  positive-normal outward rounding core + `neg_div_neg_eq`, как в сл. 40).

**Не доказано**: automatic *policy* выбора F сверх checked range,
связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeNegativeNormalDivision.lean`
(формулировка и скрипт — зеркало сл. 40, теорема
`binary64_automatic_binade_negative_normal_division_outward`;
финал — `rw [hleft, hright, neg_div_neg_eq]` + `exact henc`):

```text
theorem binary64_automatic_binade_negative_normal_division_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mL / mR) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ (−mL) / (−mR) ≤ upPos   (positive контейнеры, без sign flip)
```

Честная оговорка (как в сл. 51–54): на уровне Lean `F` — параметр с
теми же гипотезами, что в сл. 40; derived-F живёт в чекере.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки (4609 jobs).

### Python

- `BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM =
  'kernel.binary64_automatic_binade_negative_normal_division.v1'`.
- Spec: 22 checked facts (21 сл.-40 + `output_exponent_consistent`);
  F выводится из `down_bits[0]` (positive-контейнер); `quotient_*`
  факты, `left/right_signed` (neg), `down/up_decoded` (pos) сохранены.
- Checker: negative шейпы операндов, positive контейнеров;
  trusted-base, экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 54 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 162 (после
  `cross_binade_negative_normal_division`).
- `proofs/toolchain.json`: +1 allowed claim, 156 → 157.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeNegativeNormalDivision`.
- manifest (155 proof files, 162 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_negative_normal_division_core.py`
(20 тестов): сгенерирован из теста сл. 40 скриптом; `components()` с
F-loop (witnessed-F 1023/1024 воспроизводятся — проверяется фактом
`output_exponent` в `test_facts_recompute`); CASES — 4-ки;
`test_negative_container_sign_is_rejected` сохранён (ловушка — знак
контейнера); добавлен `test_output_exponent_must_be_consistent`.
20/20 с первого прогона.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: automatic
  policy выбора F, связь с реальным `double` (C5 `OPEN`).
- НЕ снимает non-claims (39, канонический набор).
- НЕ трогает slices 1–54, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- НЕ меняет семантику сл. 40: witnessed-вариант остаётся отдельным
  клеймом и тестом.

## 4. Дальнейший шаг (после зелёного CI)

Семейство auto neg/neg закрыто полностью 5/5
(51 add + 52/53 sub + 54 mul + 55 div). Следующий кандидат — по решению
владельца. Level 3/4 не объявляется без отдельного решения владельца.

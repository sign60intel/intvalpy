# C3-strict slice 5 — tight monotone ring (spec)

Дата: 2026-12-06.
Baseline: `4a9d439` (slice 4 зелёный на 3 ОС; `LEAN_VERDICT_GREEN`).
Пятый proof slice строгого пути C3: замена грубой рамки `±1` на кольце
`1 < |s| ≤ π/2` на tight-монотонные рациональные границы.

## 1. Что уже есть (измерено, не предполагается)

- Slices 1–4: period stripping, symmetry reduction, primary enclosure
  (in-ball series + coarse outer `±1`), full outward composition.
- Mathlib: `sin_le_sin_of_le_of_le_pi_div_two`,
  `cos_le_cos_of_nonneg_of_le_pi`, `cos_nonneg_of_mem_Icc`,
  `sin_le_one`, `neg_one_le_sin`, `sin_neg`, `cos_neg`.
- `twoPiLo_le_two_pi` (slice 1): `(twoPiLo : ℝ) ≤ 2π`.
- `sin_rational_witness_enclosure` / `cos_rational_witness_enclosure`
  дают точные brackets для `sin 1` / `cos 1` (аргумент `1` в unit ball).

**Не доказано**: tight enclosure на кольце `1 < |s| ≤ π/2` без грубого
`±1` и без обращения к трансцендентным константам вне рациональных
свидетелей.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosMonotoneRing.lean`:

```text
def piHalfLo : ℚ := twoPiLo / 4
theorem piHalfLo_le_pi_div_two : (piHalfLo : ℝ) ≤ Real.pi / 2
```

```text
theorem sin_cos_monotone_ring_enclosure
    (s : ℚ) (order : ℕ) (0 < order)
    (sin1_lo sin1_hi cos1_lo cos1_hi : ℚ)
    (sin1_lower : sin1_lo ≤ S(1) − R(1))
    (sin1_upper : S(1) + R(1) ≤ sin1_hi)
    (cos1_lower : cos1_lo ≤ C(1) − Rc(1))
    (cos1_upper : C(1) + Rc(1) ≤ cos1_hi)
    (s_ring : 1 ≤ |s|)
    (s_hi : |s| ≤ piHalfLo)
────────────────────────────────────────────────────────────
(if 0 ≤ s then sin1_lo else −1) ≤ sin s
  ∧ sin s ≤ (if 0 ≤ s then 1 else −sin1_lo)
  ∧ 0 ≤ cos s
  ∧ cos s ≤ cos1_hi
```

где `S(1)`, `R(1)`, `C(1)`, `Rc(1)` — дословно alternating-tail суммы
свидетелей при аргументе `1`. Доказательство: `piHalfLo ≤ π/2` из
`twoPiLo ≤ 2π`; `s_ring`/`s_hi` дают `1 ≤ |s| ≤ π/2`; в ветви `s ≥ 0`
`sin 1 ≤ sin s` (монотонность на `[1, π/2]`), `sin s ≤ 1`,
`0 ≤ cos s` (`cos_nonneg_of_mem_Icc`), `cos s ≤ cos 1` (антитонность
на `[0, π]`); в ветви `s < 0` — через `−s` с `Real.sin_neg`/`Real.cos_neg`.
Границы `sin 1`/`cos 1` берутся из уже принятых witness-теорем при
`argument = 1`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `SIN_COS_MONOTONE_RING_CLAIM = 'kernel.sin_cos_monotone_ring.v1'`.
- `_RING_SPEC` (`external_hypotheses = ()`, 10 checked facts).
- `sin_cos_monotone_ring_facts`: точный `Fraction`-пересчёт ring range
  `1 ≤ |s| ≤ piHalfLo`, серий `S(1)/R(1)/C(1)/Rc(1)` и четырёх tight
  witness-границ.
- `check_sin_cos_monotone_ring_proof` + запись в `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 99.
- `proofs/toolchain.json`: +1 allowed claim, 93 → 94.
- `proofs/lakefile.toml`: root `kernel.SinCosMonotoneRing`.
- manifest (92 proof file, 99 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sin_cos_monotone_ring_core.py` (16 тестов): экспорт, spec,
trusted-base, 4 ветви (positive/negative/boundary/upper), отрицательные
(ring range, endpoint-1 witnesses, order, wire hardening, envelope,
hash), документационный контракт и CI matrix.

## 3. Что slice НЕ делает

- НЕ снимает non-claims (все 7 сохранены; `global_argument_reduction`
  остаётся excluded).
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status manifest,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ композирует ring в full outward enclosure (это следующий slice);
  сам по себе slice даёт только ring-lemma.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

Slice 6 (кандидат): композиция ring-lemma в full outward enclosure
(outer-ветвь `1 < |s| ≤ piHalfLo` вместо `±1`, с `q ≤ twoPiLo` и
`sin1_lo`/`cos1_hi` в сертификате). Level 3/4 не объявляется без
отдельного решения владельца.

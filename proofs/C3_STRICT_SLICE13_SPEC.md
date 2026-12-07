# C3-strict slice 13 — q-independent tight full enclosure (spec)

Дата: 2026-12-08.
Baseline: `b115925` (C3-strict slice 12 зелёный на 3 ОС).
Тринадцатый proof slice строгого пути C3: q-независимая версия
tight-full композиции slice 6 (второй задокументированный кандидат
наряду со slice 12).

## 1. Что уже есть (измерено, не предполагается)

- `sin_cos_tight_full_outward_enclosure` (slice 6) — tight-full
  композиция с захардкоженным `q = twoPiLo`
  (`period_lo : twoPiLo ≤ q`, `period_hi : q ≤ twoPiLo`).
- Slices 1–2 принимают широкий диапазон
  `twoPiLo ≤ q ≤ twoPiHi` (проверено по их сигнатурам).
- `sin_cos_monotone_ring_q_enclosure` (slice 12) — кольцо с явным `p`.
- `piHalfLo = twoPiLo / 4`, `piHalfLo ≤ π/2` (slice 5).

**Не доказано**: версия tight-full без равенства `q = twoPiLo`;
всё остальное — переиспользование slices 1, 2, 4 и 12.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/SinCosTightFullOutwardEnclosureQ.lean`
(механическая трансформация slice 6, 329 строк):

```text
theorem sin_cos_tight_full_outward_enclosure_q
    (x q r s : ℚ) ...,
    twoPiLo ≤ q ≤ twoPiHi,          -- вместо q = twoPiLo
    (p : ℚ) (p ≤ piHalfLo) (q / 4 ≤ p),
    ... те же endpoint-гипотезы, что slice 6 ...
────────────────────────────────────────────────────────────
roundDown sin_lo ≤ sin x ≤ roundUp sin_hi ∧ ... (cos)
```

Изменения против slice 6 (всего 6 мест):
1. `period_hi : q ≤ twoPiHi` вместо `q ≤ twoPiLo`;
2. новые `p`, `p_le`, `qp_le`;
3. удалён вывод `period_hi'`; slices 1–2 вызываются напрямую
   с `period_lo period_hi`;
4. `hHI : twoPiLo ≤ twoPiHi` — из литералов (`unfold` + `norm_num`);
5. `hs_p : |s| ≤ p` вместо `hs_hi : |s| ≤ piHalfLo`;
6. кольцо — slice-12 `sin_cos_monotone_ring_q_enclosure`.
Без `sorry`/`admit`/`axiom`/`unsafe`; сборка с первой попытки.

### Python

- `SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM =
  'kernel.sin_cos_tight_full_outward_enclosure_q.v1'`.
- `_TIGHT_FULL_Q_SPEC` (`external_hypotheses = ()`, 26 checked facts:
  зеркало slice 6 с `period_lower/upper_recomputed`
  (`twoPiLo ≤ q`, `q ≤ twoPiHi`) вместо равенства, плюс
  `ring_bound_within_ring` (`p ≤ twoPiLo/4`) и
  `symmetry_range_within_bound` (`q/4 ≤ p`); новый вход `bound`).
- Facts/checker сгенерированы трансформацией из slice 6
  (проверено: endpoint-пересчёты идентичны); trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 122
  (`excluded_claims` = 7, те же что slice 6).
- `proofs/toolchain.json`: +1 allowed claim, 116 → 117.
- `proofs/lakefile.toml`: root
  `kernel.SinCosTightFullOutwardEnclosureQ`.
- manifest (115 proof files, 122 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_sin_cos_tight_full_outward_enclosure_q_core.py`
(20 тестов): трансформация теста slice 6 + новые отрицательные:
период ниже `twoPiLo` / выше `twoPiHi`, bound выше `twoPiLo/4`,
`q/4` выше bound; ветки case0/1/2, envelope, hash,
документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C3 strict)

- НЕ расширяет эффективное покрытие: связка `twoPiLo ≤ q`,
  `q/4 ≤ p ≤ twoPiLo/4` форсирует `q = twoPiLo`, `p = piHalfLo`
  (арифметика, проверено вручную). Ценность — структурная:
  контракт выражает три односторонние границы вместо равенства
  литералу; Lean показывает, что slices 1–2 используют только
  широкий диапазон, а `q ≤ twoPiLo` служит только кольцу (через `p`).
- НЕ трогает slice 6 (остаётся как есть).
- НЕ заявляет автоматический выбор `p`/`q`, compiled/IEEE-754/libm/fenv.
- НЕ трогает `_TRUSTED_BASE_BOUNDARY`, stage/status, freeze-tag,
  `verified`-ID, Level 3/4 closure-документы.

## 4. Дальнейший шаг (после зелёного CI)

C3 strict: остатки — exp/log tight (семантика неясна, нужен spike),
governance по `machine_checked_series_remainders`, либо фиксация
elementary completeness. Level 3/4 не объявляется без отдельного
решения владельца.

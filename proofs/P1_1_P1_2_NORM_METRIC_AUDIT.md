# P1.1–P1.2 — нормы и метрика: AUDIT

Дата: 2026-12-11.
Предмет: `kernel.interval_norm_monotone.v1`, `kernel.interval_metric_axioms.v1`.

## 1. Изменённые артефакты

- `proofs/kernel/IntervalNormCore.lean` — `mag`, `normInf`, `mag_monotone`,
  `normInf_monotone`.
- `proofs/kernel/IntervalMetricCore.lean` — `dist`, `dist_nonneg`,
  `dist_eq_zero_iff`, `dist_symm`, `dist_triangle`.
- `proofs/lakefile.toml` — два новых root-модуля.
- `proofs/theorem_registry.json` — 2 записи (175 теорем).
- `proofs/toolchain.json` — 2 allowed claims (170).
- `intvalpy/kernel/proof_carrying.py` — константы, specs, facts, checkers,
  регистрация, `book_reference`.
- `intvalpy/kernel/__init__.py` — экспорт.
- `test/test_interval_norm_metric_core.py` — 11 тестов.
- `test/test_theorem_manifest.py`, `test/test_trusted_base.py` — реестр
  ожидаемых claim'ов.
- `BOOK_THEOREM_INDEX.md` — 62 позиции (+`2.3`, +`1.9.3`), BCI 0.213.
- `BOOK_COVERAGE_MAP.md` — сгенерированная секция.
- `doc/src/proof_specs.rst` — регенерирован.

## 2. Проверки

```text
lake build IntvalpyKernel            : success (4938 jobs)
manage_theorem_manifest.py --check   : current
generate_proof_specs.py --check      : current
book_coverage.py --check             : consistent (62, BCI 0.213)
test_interval_norm_metric_core       : 11 OK
test_theorem_manifest                : 24 OK
test_trusted_base                    : 15 OK
test_generated_proof_specs           : 160 OK
test_claim_metadata                  : 11 OK
test_book_coverage                   : 10 OK
test_stage5_regression_oracle        : 25 OK
test_end_to_end_proof_pipeline       : 35 OK
```

## 3. Границы

- Доказательство — над `ℚ`, не над `double`/binary64.
- `normInf` — только непустое конечное семейство (`Fin (n+1)`).
- `dist` — endpoint-расстояние; KR-формула книги §1.9.2 не формализована.
- Матричная субмультипликативность (2.4.3–2.4.4) — не в этом slice.
- Никаких изменений stage/status, non-claims, гейтов и Level 3/4 нет.

## 4. Вердикт

`SCOPED_PASS`: обе теоремы machine-checked, checkers живы, manifest/docs
синхронны, индекс и карта обновлены, регрессий в проверенных модулях нет.

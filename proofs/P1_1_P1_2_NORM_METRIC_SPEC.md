# P1.1–P1.2 — нормы и метрика: SPEC

Дата: 2026-12-11.
Статус: scoped slice. Не меняет stage/status, freeze-tag, non-claims,
гейты и Level 3/4.

## 1. Книга

- §2.3 «Нормы интервальных векторов и матриц»: магнитуда `|a| = max(|a|,|ā|)`,
  sup-норма непустого конечного семейства, монотонность по включению.
- §1.9.1–1.9.3 (и §2.4): endpoint-расстояние
  `dist(a,b) = max(|a.lower−b.lower|, |a.upper−b.upper|)` и его свойства.

## 2. Claims

| Claim | Lean | Статус |
|---|---|---|
| `kernel.interval_norm_monotone.v1` | `kernel/IntervalNormCore.lean`, `normInf_monotone` | M (partial) |
| `kernel.interval_metric_axioms.v1` | `kernel/IntervalMetricCore.lean` | M (partial) |

`scope=partial`: доказана монотонность sup-нормы (не субмультипликативность
и не согласованность норм) и аксиомы метрики на рациональных парах (не
KR-формула §1.9.2 и не топологическая полнота).

## 3. Checker

- `interval_norm_monotone_facts`: пересчитывает магнитуды, sup-норму,
  покомпонентное включение и `norm_monotone`.
- `interval_metric_axioms_facts`: пересчитывает четыре расстояния,
  неотрицательность, `dist = 0 ⇔ equal`, симметрию и неравенство
  треугольника.
- оба checker'а сверяют объявленные `checked_facts` и `inputs_hash`;
- регистрация — `_TRUSTED_BASE_CHECKERS`, единственная точка приёма.

## 4. Исключения

`verified_compiled_kernel`, `IEEE_754_rounding`, `Cython_extension_conformance`,
`compiled_binary64_conformance`, `compiled_fenv_conformance`,
`verified_libm_conformance` + локальные: `matrix_norm_submultiplicativity`,
`kr_metric_formula`, `topological_completeness`,
`solution_set_enclosure`, `optimal_or_sharp_enclosure`.

## 5. Приёмка

- Lake build `IntvalpyKernel` — success;
- manifest `--check` — current;
- `book_coverage.py --check` — зелёный (BCI 0.213, 62 позиции);
- тесты: `test_interval_norm_metric_core.py` — 11/11;
- `test_theorem_manifest`, `test_trusted_base`, `test_generated_proof_specs`
  — зелёные.

# BOOK_COVERAGE_MAP — покрытие монографии С.П. Шарого

Дата: 2026-12-10.
База: `f8806ca` (manifest `stage6` / `scoped_only`, 173 теоремы,
166 proof files, 191 live claim/checker, 168 Lean-backed claims).
Редакция книги: 2026, 677 стр.; SHA-256 ниже фиксирует файлы, а не издание.
SHA-256 md: `05ea64c8fdbfa4477053b2ecaf81e7aa72bb8cc79a4787fa25c0878e77586a89`.
SHA-256 pdf: `48a4b363dd17778f0df4cec1cb001f0abd380b72ebf2b66ce5aa4d2f5d5adabe`.
Статус: **измерительный документ**. Не доказательство, не governance-переход.
Не меняет manifest, claims, non-claims, stage/status, freeze-tag, CI и гейты.
Level 3 strict / Level 4 не объявляются.

Источник книги (в репозитории):
`book/shary_finite_dimensional_interval_analysis.md`
(С.П. Шарый, «Конечномерный интервальный анализ», ред. 2026; PDF рядом).

Связанные документы: `SUITE_RESPONSIBILITY_MAP.md` (кто за что отвечает),
`SUITE_PATHS.md` (что делать дальше), `SUITE_THESAURUS.md` (термины),
`PACKAGE_ANALYSIS.md` (API-покрытие книги).

## 1. Зачем этот документ

`PACKAGE_ANALYSIS.md` отвечает на вопрос «какие разделы книги **реализованы**».
Этот документ отвечает на другой вопрос: «какие разделы книги **доказаны**, и
на каком уровне». Это разные вещи, и смешение даёт ложный вывод «книга
покрыта», когда покрыт только API.

Документ фиксирует для каждой главы/узлового раздела один из четырёх статусов
и указывает конкретные claim ID, чтобы статус можно было перепроверить, а не
принимать на веру.

## 2. Статусы

| Статус | Значение | Критерий приёмки |
|---|---|---|
| **M** `machine_checked` | утверждение доказано Lean-теоремой | claim есть в `proofs/theorem_manifest.json`; теорема без `sorry`/`admit`/`axiom`; theorem_id связан с живым checker'ом |
| **C** `contract` | proof-carrying контракт: checker пересчитывает `checked_facts`, аналитика вынесена в `external_hypotheses` | claim есть в `proof_carrying` registry, но **нет** Lean-теоремы; hypotheses перечислены явно |
| **W** `witness_only` | реализация + тесты + локальный `is_certified`/grid/sample witness | нет trusted-base claim; доверие к коду модуля, а не к proof object |
| **A** `absent` | в пакете нет реализации или она чисто описательная | нет модуля или только данные/классификация |

Важно: **M** — это machine-checked в рациональной/целочисленной модели.
Он не означает соответствия скомпилированному коду; это отдельная ось C5
(см. `SUITE_RESPONSIBILITY_MAP.md` §4).

## 3. Снимок распределения claims

| Группа | Всего claim | Из них Lean (M) |
|---|---|---|
| binary64-модель (`kernel.binary64_*`) | 73 | 73 |
| Арифметика, решётка, Kaucher — Lean-ядро (`kernel.*`, кроме ниже) | 40 | 40 |
| Elementary/transcendental (`sqrt/sin/cos/exp/log`) | 27 | 27 |
| `solver.core.*` (леммы solver-ядра) | 15 | 15 |
| `expression.*` | 9 | 5 |
| `kernel.stage5_*` | 6 | 6 |
| `kernel.decorated_*` | 2 | 2 |
| `solver.theorem.*` (контракты) | 8 | 0 |
| Прочие контракты (`oettli.*`, `formal_ae.*`, `preconditioning.*`, `enumeration.*`, `existence.*`, `subdivision.*`, `pipeline.*`, `oracle.*`, `kernel.cython_conformance_bridge`) | 11 | 0 |
| **Итого** | **191** | **168** |

Вывод: **весь Lean-объём — это ядро** (гл. 1 + elementary + binary64 +
expression-полиномы + 15 solver-лемм). Solver-теория книги на Lean-уровне
представлена 15 леммами, а не теоремами глав 5–12.

## 4. Сводная карта по главам

| Глава | Тема | Доказательный статус | Что доминирует |
|---|---|---|---|
| 1 | Интервальные арифметики | **M** (ядро) + **W** острова | Lean: арифметика, решётка, Kaucher, binary64-модель, stage5 |
| 2 | Векторы и матрицы | **W** + M-фрагмент | локальные сертификаты норм/регулярности/M-H-матриц |
| 3 | Интервальное оценивание | **M/C** формы, **W** оптимизация | Lean: полиномиальный DAG; C: centered/bicentric; W: globopt |
| 4 | Постановки задач | **W** | семантика solution sets как данные + тесты |
| 5 | Множества решений | **W** + 1 **C** | Oettli membership — контракт; остальное witness |
| 6 | Допусковые множества | **W** | ни одного trusted-base claim |
| 7 | Внешнее оценивание | **M/C** для 7.4–7.6, **W** остальное | 15 core-лемм + 8 контрактов на всю solver-теорию |
| 8 | Нелинейные системы | **C** для Кравчика, **W** остальное | uniqueness-контракт; Lean-ядро — линейный Кравчик §7.6 |
| 9 | Оптимальное внешнее | **M/C** для 9.1/9.4–9.8, **W** 9.3/9.9 | Oettli/FM/orthant/subdivision core + контракты |
| 10 | AE-решения | **C** + M-фрагмент | formal AE контракты, 1 Lean-лемма о residual |
| 11 | Внутренние оценки | **C** для 11.2–11.4, **W** 11.5–11.7 | inner estimate/maximality контракты |
| 12 | Формальные решения | **W** | ни одного trusted-base claim |

**Ни одна глава не покрыта полностью machine-checked теоремами.** Наиболее
плотно покрыта гл. 1; в ней же 1.8–1.12 (комплексные, твины, другие
арифметики, неопределённости) — witness-only.

## 5. Детализация по главам

### Глава 1 — Интервальные арифметики

| Раздел | Статус | Claim ID / модуль | Что осталось |
|---|---|---|---|
| 1.2 Классическая арифметика | M | `kernel.outward_rounding_arithmetic.v1`, `kernel.operation_endpoint.v1` | рациональные концы, не `double` |
| 1.3 Независимые/связанные величины | M (частично) | `expression.polynomial_dag_*` (5) | только полиномы; произвольный `__call__` — non-claim |
| 1.4 Основная теорема | M (частично) | `kernel.inclusion_isotone.v1` | изотонность умножения на proper-интервалах, не общая теорема для всех функций |
| 1.5 Характеристики | M (частично) | `kernel.interval_width_additivity.v1`, `kernel.interval_width_mono.v1`, `kernel.interval_width_negation_subtraction.v1`, `kernel.rational_midpoint_bisection_identity.v1` | `mid`/`wid` покрыты (значит, и `rad = wid/2`); `mig/mag/dev/sgn/χ` — только тесты |
| 1.6 Алгебраические свойства | M | `kernel.interval_subdistributivity_proper/right`, `kernel.interval_lattice_associativity/distributivity/duality`, `kernel.interval_inclusion_order_laws`, `kernel.included_transitive`, `kernel.box_lattice_laws` | дистрибутивность только как сублистрибутивность |
| 1.7 Полная арифметика (Kaucher) | M | `kernel.kaucher_lattice_law.v1`, `kernel.kaucher_identity_law.v1`, `kernel.kaucher_zero_divisor.v1`, `kernel.kaucher_zero_divisor_iff.v1`, `kernel.proper_zero_divisor_boundary.v1`, `kernel.proper_zero_inverse_boundary.v1`, `kernel.improper_crossing_zero_divisor.v1`, `kernel.improper_crossing_touching_zero_divisor.v1`, `kernel.improper_touching_zero_zero_divisor.v1`, `kernel.zero_free_improper_division.v1`, `kernel.true_zero_interval_division.v1`, `kernel.add_proper.v1`, 4 power-claims | полная алгебра/решётка `KR` не доказана; `NaI ≠ ∅` |
| 1.8 Комплексные арифметики | W | `complex_interval_arithmetic.py` | нет claim; rectangular/circular — локальные сертификаты |
| 1.9 Метрика и топология | W | `interval_metric_topology.py`, `interval_multimetric.py`, `interval_norms.py` | нет claim |
| 1.10 Твины | W | `twin_arithmetic.py` | нет claim |
| 1.11 Другие арифметики | W | `extended_interval_arithmetics.py`, `real_intervals.py` | нет claim |
| 1.12 Другие описания неопределённости | A/W | `models/WILS.py`, `models/ISPAE.py` | вне proof-границы |
| 1.13 Компьютерные реализации | M + C + non-claim | 73 `kernel.binary64_*`, `kernel.rounding_context_restoration.v1`, 6 `kernel.stage5_*`; `kernel.cython_conformance_bridge.v1` (C) | broad compiled conformance — non-claim (C5 strict `OPEN`) |

### Глава 2 — Интервальные векторы и матрицы

| Раздел | Статус | Модуль | Что осталось |
|---|---|---|---|
| 2.1 Определения | W | `new_objects.py`, `abstract.py` | типы, не теоремы |
| 2.2 Алгебраические/порядковые свойства | M (фрагмент) | `kernel.box_lattice_laws.v1` | только box meet/join |
| 2.3 Нормы | W | `kernel/interval_norms.py` | нет claim |
| 2.4 Метрика/топология | W | `interval_metric_topology.py`, `interval_multimetric.py` | нет claim |
| 2.5 Неособенные матрицы | W | `linear/regularity.py` | нет claim |
| 2.6 Сильно неособенные | W | `linear/regularity.py` | нет claim |
| 2.7 Обратные интервальные матрицы | W | `linear/inverse_interval_matrices.py` | Schultz enclosure — witness |
| 2.8 M-матрицы | W | `linear/matrix_type_certificates.py` | нет claim |
| 2.9 H-матрицы | W | `linear/matrix_type_certificates.py` | нет claim |

Глава 2 — **крупнейший «серый» блок**: вся матричная теория книги реализована
как проверяемые условия в коде, но ни одно утверждение не поднято до
trusted-base claim. Это кандидат на отдельную сюиту, а не на «ещё один slice».

### Глава 3 — Интервальное оценивание

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 3.1 Естественное расширение | M | `kernel.outward_rounding_elementary.v1`, `expression.rational_polynomial_dag_inclusion.v1` |
| 3.2 Точность естественного расширения | M (частично) | `kernel.interval_width_mono.v1`, `expression.polynomial_dag_width_monotonicity.v1` |
| 3.3 Центрированные формы | C | `expression.centered_form_evaluation.v1`, `expression.widened_centered_form.v1` |
| 3.4 AD и наклоны | C/W | `expression.dag_inclusion_pair.v1`; AD в `interval_expressions.py` без claim |
| 3.5 Бицентрированные формы | C | `expression.bicentric_form_evaluation.v1` |
| 3.6 Глобальная оптимизация | W | `nonlinear/globopt.py` — градиентные тесты и pruning, без теоремы о глобальном оптимуме |
| 3.7 Дробление графика | W | `nonlinear/graph_subdivision.py` |
| 3.8 Рандомизированные алгоритмы | W | `nonlinear/stochastic_interval_methods.py` |

### Глава 4 — Постановки интервальных задач

| Раздел | Статус | Модуль | Что осталось |
|---|---|---|---|
| 4.1 Анализ интервальных систем | W | `linear/ae_system_utils.py` | нет claim |
| 4.2 Множества решений уравнений | W | `linear/ae_uncertainty.py` | семантика как данные, проверяется тестами |
| 4.3 Детализация постановки | W | `linear/interval_estimation.py` | три парадигмы и NP-классы — данные |
| 4.4 Трудоёмкость | A | `interval_estimation.py` | классификация NP-трудности, не теорема |

### Глава 5 — Множества решений

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 5.1 Характеризации AE-множеств | C (частично) | `oettli.membership.v1` + `ae_characterization_certificates.py` (W) |
| 5.2 AE-решения линейных уравнений | C | `oettli.membership.v1`, `solver.theorem.oettli_membership.v1` |
| 5.3 Дальнейшие свойства | W | `solution_set_property_certificates.py` |
| 5.4 Управляемое множество | W | `controlled_set_certificates.py` |
| 5.5 Распознавание | W | `recognition_functionals.py` |
| 5.6 Связанные параметры | W | `parameter_link_certificates.py` |
| 5.7 Осевые сечения | W | `axial_section_certificates.py` |
| 5.8 Предварительное оценивание | W | `preliminary_estimate_certificates.py` |

### Глава 6 — Допусковые множества

Все разделы 6.1–6.9 — **W**: `tolerance_set_certificates.py`,
`tolerance_solver_certificates.py`, `tolerance_box_certificates.py`,
`table6_7_certificates.py`. Ни одного trusted-base claim, включая таблицу 6.7.
Это второй крупный «серый» блок после главы 2.

### Глава 7 — Внешнее оценивание решений линейных систем

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 7.1 Подготовительные факты | M (фрагмент) | `solver.core.*` (preconditioning/Oettli) |
| 7.2 Интервальный Гаусс | W | `linear/Gauss.py` |
| 7.3 Гаусс–Зейдель | W | `linear/Gauss_Seidel.py` |
| 7.4 Формально-алгебраический подход | M + C | `kernel.kaucher_*` (M), `formal_ae.inner_estimate.v1` (C) |
| 7.5 Предобуславливание | M + C | `solver.core.preconditioning_weighted.v1`, `solver.core.preconditioning_weighted_iterate.v1`, `preconditioning.section_7_5_applicability.v1`, `solver.theorem.preconditioning_section_7_5.v1` |
| 7.6 Стационарные итерации | M + W | `solver.core.krawczyk_iteration.v1`, `solver.core.krawczyk_iteration_nsteps.v1`, `solver.core.affine_iteration_nsteps.v1`; `krawczyk_linear_certificates.py` — quality bound (W) |
| 7.7 Хансен–Блик–Рон | W | `linear/HBR.py`, `hbr_certificates.py` |
| 7.8 Локальные оценки | W | `local_estimation.py`, `multimethod.py` |

### Глава 8 — Нелинейные системы

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 8.1 Интервальный Ньютон | W | `nonlinear_operator_certificates.py` |
| 8.2 Многомерный Ньютон | W | то же |
| 8.3 Кравчик | C | `solver.theorem.krawczyk_uniqueness.v1`, `existence.krawczyk_uniqueness.v1` — контракт; Lean-ядро `solver.core.krawczyk_*` относится к линейному Кравчику §7.6 |
| 8.4 Модификации Ньютона | W | `nonlinear_operator_certificates.py` |
| 8.5 Внешнее оценивание уравнений | W | `external_evaluation.py` |
| 8.6 Глобальное решение | W | `solution_existence.py` |
| 8.7 Распространение ограничений | W | `nonlinear_operator_certificates.py` |

Ключевое ограничение: `Krawczyk` uniqueness — **контракт**, где
`krawczyk_fixed_point_theorem` и `jacobian_box_encloses_true` остаются
`external_hypotheses`. Hansen–Sengupta явно `witness_only`
(`test_hansen_sengupta_is_witness_only_not_proof_carrying`).

Erratum (P0.6): в первой редакции карты `solver.core.krawczyk_iteration*`
были отнесены к §8.3. Это **линейный** Кравчик (7.45), то есть §7.6;
нелинейный §8.3 — только `C`. Исправлено.

### Глава 9 — Оптимальное внешнее оценивание

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 9.1 Пассивный перебор | M + C | `solver.core.fourier_motzkin_step_sound.v1`, `solver.core.orthant_elimination_contradiction.v1`, `solver.core.elimination_trace_contradiction.v1`; `oettli.section_9_1_orthant_cell_feasibility.v1`, `solver.theorem.oettli_section_9_1_cell_feasibility.v1` |
| 9.3 Метод Рона | W | `linear/Rohn.py` |
| 9.4–9.5 Дробление решений | M + C | `solver.core.split_hull_equality.v1`, `solver.core.split_tree_hull_equality.v1`, `solver.core.split_width_additivity.v1`, `solver.core.subdivision_hull_inclusion.v1`; `enumeration.checked_cell_prefix.v1`, `solver.theorem.checked_cell_prefix.v1` |
| 9.6–9.7 Дробление параметров | C | `subdivision.pss_pps_bounds_guarantee.v1`, `solver.theorem.pss_pps_bounds_guarantee.v1` |
| 9.8 Последовательно гарантирующие | C + W | `subdivision_certificates.py`; legacy PSS/PPS — witness-only |
| 9.9 Связанные параметры | W | `parameter_link_certificates.py` |

### Глава 10 — Внешнее оценивание AE-решений

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 10.1 Формальный подход | C + M-фрагмент | `formal_ae.inner_estimate.v1`; `solver.core.formal_ae_residual_columns.v1` (Lean) |
| 10.2 Оптимальность | C | `solver.theorem.formal_ae_maximality.v1` (с внешней посылкой о maximality) |
| 10.3–10.4 Обобщённый Гаусс–Зейдель | W | `formal_ae_certificates.py` |
| 10.5 Предобуславливание | C | общий `preconditioning.*` claim |
| 10.6 Нелинейные системы | W | `formal_ae_certificates.py` |
| 10.7 Оптимальное оценивание | C (частично) | LP/FE-solver correctness — non-claim |

### Глава 11 — Внутреннее оценивание

| Раздел | Статус | Claim ID / модуль |
|---|---|---|
| 11.1 Пример | W | — |
| 11.2 Формальный подход (линейные) | C | `formal_ae.inner_estimate.v1` |
| 11.3 Общий случай | C | `formal_ae.inner_estimate.v1` |
| 11.4 Максимальность | C | `formal_ae.inner_maximality.v1`, `solver.theorem.formal_ae_maximality.v1`; теорема 11.4.2 — `external_hypothesis` |
| 11.5 Коррекция | W | `inner_parameter_correction.py` |
| 11.6 Неотрицательные матрицы | W | `nonnegative_systems.py` |
| 11.7 Центровой подход | W | `centered_inner.py` |

### Глава 12 — Численное нахождение формальных решений

Все разделы 12.1–12.7 — **W**: `formal_kaucher.py`,
`formal_solver_certificates.py`, `subdiff_certificates.py`,
`subdiff1_certificates.py`, `stationary_splittings.py`, `Subdiff.py`.
Ни одного trusted-base claim. Глава опирается на доказанную Kaucher-арифметику
(гл. 1), но её собственные теоремы не формализованы.

## 6. Сквозные незакрытые части

### 6.1 Модельная неполнота (solver theory)

8 контрактов `solver.theorem.*` держатся на аналитических гипотезах:
preconditioning 7.38, Krawczyk fixed point, Oettli characterization,
Oettli §9.1 ↔ orthant, Fourier–Motzkin soundness, PSS/PPS sequential
guarantee, AE ↔ solution set, теорема 11.4.2. Все они — `external_hypotheses`,
не Lean. Это главный фронт Level 4.

### 6.2 Conformance-неполнота (C5 strict)

Все **M**-статусы относятся к рациональной/целочисленной модели. Связь с
реальным кодом есть только в pinned integer scope (`kernel.stage5_*`),
и только для Linux x86_64. Non-claims: `verified_compiled_kernel`,
`real_double_link`, `compiled_fenv_conformance`, `IEEE_754_rounding`,
`verified_libm_conformance`, `Cython_extension_conformance`.

### 6.3 Семантическая неполнота

- `NaI ≠ ∅` — сохранено осознанно (IEEE-семантика).
- Kaucher/improper: доказаны законы и zero-divisors, но не полная
  алгебраическая/решёточная эквивалентность книге.
- IEEE 1788 decorations: только 2 boundary-claim, не полная семантика.
- Произвольный `__call__`: автоматического DAG-reuse нет, dependency
  problem остаётся.

### 6.4 Покрытие книги в целом

Книга — 12 глав, сотни теорем. Пакет формализует **ядро** и **тонкий срез
solver-ядра**. Утверждение «книга покрыта» неверно на proof-уровне; верно
только «API покрыт, граница объявлена».

### 6.5 Глобальный non-claim `book_theorems_are_not_machine_checked`

В `_TRUSTED_BASE_BOUNDARY['excluded_claims']` добавлен токен
`book_theorems_are_not_machine_checked` с точной семантикой:

> корпус теорем монографии не формализован; machine-checked являются только
> позиции, отмеченные `M` в `BOOK_THEOREM_INDEX.md`; остальное — контракт
> (`C`), witness-only (`W`) или отсутствует (`A`).

Это **не** утверждение «в книге нет верных теорем» и не отмена уже
доказанных `M`-позиций. Это запрет читать «173 теоремы + `stage6`» как
«книга покрыта». Токен не проверяется checker'ом; его присутствие и
согласованность с индексом проверяются тестами
(`test_claim_metadata.py`).

## 7. Что нужно для повышения статуса

| Переход | Что требуется | Оценка |
|---|---|---|
| W → C | ввести claim, старая проверка → `checked_facts`, аналитика → `external_hypotheses`, добавить checker | дешево, 1 slice на раздел |
| C → M | формализовать аналитическую посылку в Lean (или заменить её доказанной леммой) | дорого; требует Mathlib-анализа |
| M → M (book-complete) | новые теоремы для непокрытых разделов | по одному slice на теорему |
| любой → compiled | refinement/C-verifier + trust boundary | отдельный проект (C5 strict) |

Приоритет по цене/эффекту (согласован с `SUITE_PATHS.md`):

1. **Гл. 6 (tolerance)** — 9 разделов без единого claim. W → C даёт
   максимальный прирост «покрытия» при минимальной цене.
2. **Гл. 2 (матрицы)** — W → C для regularity/M/H/inverse.
3. **Гл. 12** — W → C для formal solutions и stationary splittings.
4. **Гл. 8** — снять witness-only у Hansen–Sengupta или подтвердить навсегда.
5. **Гл. 5/9** — W → C для Rohn/Jansson/controlled/axial.

## 8. Ответ на вопрос «достаточна ли сюита для книги»

| Цель | Ответ |
|---|---|
| API-покрытие всех 12 глав | **да** (`PACKAGE_ANALYSIS.md`) |
| Machine-checked ядро арифметики | **да**, для рациональной/целочисленной модели |
| Machine-checked solver-теория книги | **нет**: 15 core-лемм + 8 контрактов |
| Machine-checked формализация всей книги | **нет** и не близко |
| Соответствие реальному compiled-коду | **нет** (C5 strict `OPEN`) |

Формулировка, которую можно защищать: **«доказано ядро и solver-core леммы;
solver-теория книги зафиксирована контрактами с явными гипотезами; остальное —
witness-only; граница объявлена»**.

## 9. Приложение A — 23 claim без Lean-теоремы

```
enumeration.checked_cell_prefix.v1
existence.krawczyk_uniqueness.v1
expression.bicentric_form_evaluation.v1
expression.centered_form_evaluation.v1
expression.dag_inclusion_pair.v1
expression.widened_centered_form.v1
formal_ae.inner_estimate.v1
formal_ae.inner_maximality.v1
kernel.cython_conformance_bridge.v1
oettli.membership.v1
oettli.section_9_1_orthant_cell_feasibility.v1
oracle.regression_baseline_audit.v1
pipeline.expression_solver_contract.v1
preconditioning.section_7_5_applicability.v1
solver.theorem.checked_cell_prefix.v1
solver.theorem.formal_ae_inner.v1
solver.theorem.formal_ae_maximality.v1
solver.theorem.krawczyk_uniqueness.v1
solver.theorem.oettli_membership.v1
solver.theorem.oettli_section_9_1_cell_feasibility.v1
solver.theorem.preconditioning_section_7_5.v1
solver.theorem.pss_pps_bounds_guarantee.v1
subdivision.pss_pps_bounds_guarantee.v1
```

Все 23 — статус **C**: checker пересчитывает факты, аналитика — в
`external_hypotheses`.

## 10. Приложение B — как перепроверить

```bash
# 1. Manifest: 173 теоремы / 168 уникальных claim
python - <<'PY'
import json
m = json.load(open('proofs/theorem_manifest.json'))
print(len(m['theorems']), len({t['bound_claim'] for t in m['theorems']}))
PY

# 2. Registry: 191 claim (все с checker'ами)
python - <<'PY'
import re
src = open('intvalpy/kernel/proof_carrying.py', encoding='utf-8').read()
ids = set(re.findall(r"'([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+\.v\d+)'", src))
print(len(ids))
PY

# 3. Разница registry − manifest = 23 контракта без Lean
python - <<'PY'
import re, json
src = open('intvalpy/kernel/proof_carrying.py', encoding='utf-8').read()
ids = set(re.findall(r"'([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)+\.v\d+)'", src))
man = {t['bound_claim'] for t in json.load(open('proofs/theorem_manifest.json'))['theorems']}
print('\n'.join(sorted(ids - man)))
PY

# 4. Целостность manifest
python proofs/manage_theorem_manifest.py --check
```

## 11. Правило изменения

- Документ обновляется тем же коммитом, что и любой новый claim/снятие
  non-claim/новый trust layer.
- Статус **M** ставится только при наличии claim в manifest; **C** — только
  при наличии checker'а и явных `external_hypotheses`; **W** — по умолчанию.
- Этот документ сам по себе не меняет статусы, не снимает non-claims и не
  объявляет Level 3/4.

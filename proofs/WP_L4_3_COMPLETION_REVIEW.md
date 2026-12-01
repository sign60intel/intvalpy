# WP-L4-3 — completion review (expressions and forms)

Дата: 2026-12-01.
Тип: сводный технический review WP-L4-3 (slices 25–28).
Это НЕ Level 4 completion audit и НЕ независимый review. Каждый slice имеет
собственный narrow audit с verdict `AUDIT_CLEAN` (P0/P1/P2 отсутствуют).

## 1. Pinned snapshot

```text
baseline WP-L4-3  : 5f2bdee (WP-L4-2 completion review + gap-fillers)
HEAD              : настоящий коммит (настоящий обзор + DoD-отметка)
manifest stage    : stage6 / scoped_only (без изменений за WP-L4-3)
theorems          : 89 (без изменений: новых Lean-теорем нет)
proof files       : 81 (без изменений)
allowed claims    : 84 (без изменений)
fingerprint       : без изменений
live checkers     : 107 (без изменений: новых checker'ов нет)
proof modules     : 54 → 57 (whitelist + inclusion bridge + form instantiation)
full suite        : Ran 3398 tests — OK (skipped=4; было 3371 на WP-L4-2)
Windows           : DEFERRED UNTIL LEVEL 4 FINALIZATION (без изменений)
```

## 2. Состав WP-L4-3 (что сделано)

| Slice | Содержание | Коммит |
|---|---|---|
| 25 | Fail-closed builder-side DAG evaluation: whitelist binary/unary операций (дефект доказан измерением: `sin` считался как степень, `exp` — как отрицание) | 16253e4 |
| 26 | Isotonicity-мост: inclusion → polynomial-core bridge (per-instance witness промотируется к Lean-ядру там, где фрагмент покрыт) | efe8e0f |
| 27 | Привязка форм: живое доказательство всех 4 конфигураций (centered/slope/bicentric/bicentric-slopes) через единый мост + честная граница bicentric/power | 507b807 |
| 28 | Негативные gap-fillers: second_center/use_slopes tamper, bridge-follow пины (мост — не детектор подмен) | e05491e |

Плюс граничный коммит `007c8e0` (DoD-галочка WP-L4-2 после его completion
review) — относится к WP-L4-2, перечислен здесь только для непрерывности
цепочки.

## 3. Verdict по exit-критериям WP-L4-3

Из `LEVEL4_PLAN.md §5 WP-L4-3`:

1. **"Расширить rational DAG inclusion до machine-checkable inclusion isotony"** —
   ДА в scoped смысле. Полной Lean-формализации isotony для division/power
   нет (и не заявлено); сделано честное расслоение: полиномиальный фрагмент
   связан с machine-checked ядром `rational_polynomial_dag_inclusion_core`
   двусторонне (из inclusion — slice 26, из форм — предсуществующий мост +
   живое доказательство slice 27); division/power из ядра явно отвергаются
   (`outside the proper rational polynomial fragment`), per-instance
   inclusion при этом продолжает работать и честно маркирован как
   без Lean-подложки. Builder-путь приведён к fail-closed паритету с
   checker-путём (slice 25).
2. **"Связать centered/slope/bicentric формы с theorem ID"** — ДА.
   Все 4 конфигурации мостятся к registry ID
   `expression.rational_polynomial_dag_inclusion.v1` через единую точку
   `check_expression_polynomial_core_from_form` (живое доказательство slice 27,
   5 тестов). Отдельных wrapper'ов не вводилось (API-решение WP-L4-2
   соблюдено: единая точка уже существует).
3. **"Доказать или явно вынести external hypotheses mean-value и Baumann"** —
   ВЫНЕСЕНЫ ЯВНО (доказательств нет и не заявлено). Каждая form spec
   декларирует `mean_value_identity` / `baumann_centers` как external;
   сертификат несёт их в `external_hypotheses`, checker сверяет с spec
   побайтово (tamper-тесты); `machine_checked_mean_value_theorem` и
   `machine_checked_baumann_theorem` — в `excluded_claims`. Пины:
   `test_fixed_specifications_separate_hypotheses_from_facts`,
   `test_slope_evidence_does_not_claim_the_book_slope_form`.
4. **"Явно отвергать transcendental и variable exponents"** — ДА.
   Сериализатор отвергает (`exact rational DAG`, pre-existing);
   builder-side evaluator теперь тоже fail-closed whitelist (slice 25,
   11 тестов); мост отвергает не-полиномиальные узлы вместо аппроксимации.
5. **"Negative tests на подмену DAG, центра и box-ов"** — ДА.
   Предсуществующая матрица (DAG/бокс/центр/exact/jacobian/observed/spec-поля/
   хэш/версия для centered + inclusion) дополнена: bicentric `second_center`
   tamper, валидация типа `use_slopes`, bridge-follow пины обеих мостов
   (slice 28, +4 теста). Флип `use_slopes` разобран и признан observational
   equivalence, а не hole (mode-sensitive пересчёт + 15-комбинационный поиск
   расхождений пуст; зафиксировано в аудите slice 28).

## 4. Что WP-L4-3 НЕ делает (границы)

- НЕ даёт Lean-покрытия division/power isotony (per-instance остаётся
  per-instance; мост отвергает).
- НЕ доказывает mean-value/Baumann (external, задекларированы).
- НЕ мостит point-inclusion второго bicentric-центра отдельно (задекларировано
  в docstring моста; intersection остаётся per-instance фактом).
- НЕ связывает формы с solver-контрактами end-to-end (это вход WP-L4-4).
- НЕ меняет Lean/registry/toolchain/manifest/status/stage; НЕ закрывает
  strict-гейты, НЕ возвращает Windows, НЕ объявляет Level 4.
- Slope/power библиотечная граница (`slope_form` даёт `[nan, nan]` на `x**2`,
  builder fail-closed) — ограничение библиотеки, зафиксировано, не правилось.

## 5. Verdict

```text
WP_L4_3_SCOPED_DONE
AUDIT_CLEAN (P0/P1/P2 отсутствуют во всех slice-аудитах 25–28)
```

Следующий рубеж — WP-L4-4 (end-to-end pipeline) либо финализация Level 4
по решению владельца. Level 4 не объявляется.

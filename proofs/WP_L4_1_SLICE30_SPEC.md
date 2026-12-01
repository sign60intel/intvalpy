# WP-L4-1 slice 30 — pipeline excluded-marking for legacy solver families (spec)

Дата: 2026-12-01.
Baseline: `94a7d52` (slice 29). Windows закрыт до финализации Level 4.
Настоящий slice — пункт плана WP-L4-4 «явно разметить LP/FE hull,
floating-point LP, legacy PSS/PPS и heuristic enumeration как excluded».

## 1. Установленная терминология (не предположения)

- `RohnCellCertificate.enclosure`: «produced by the floating-point LP routine
  ... not part of the machine-checked proof» — это и есть floating-point LP
  из пункта плана.
- Контракты solver'ов уже исключают устоявшимися токенами (дословно):
  `lp_solver_verification`, `correctness_of_lp_fe_solver`,
  `correctness_of_the_legacy_pss_pps_implementation` (плюс реестр, те же строки).
- Pipeline spec исключает только 4 токена (mean-value, krawczyk-theorem,
  compiled kernel, global uniqueness) — legacy-семейств там нет, хотя
  RohnCellCertificate — P1-класс с checker-backed `is_certified`, чьё поле
  `.enclosure` легко принять за доказанное (конфузия реальна, не мнимая).
- Отдельного устоявшегося токена «heuristic enumeration» в кодовой базе нет;
  выдумывать новый токен — churn ради churn. Heuristic enumeration
  (globopt plain structs, `vertex_solutions` ndarray) не имеет claim-поверхности
  вообще (инвентарь WP-L4-2 §5 N) — пинится поведенческим тестом, не токеном.

## 2. Что меняется

`intvalpy/kernel/proof_carrying.py` (только declarative scope спеки):

- `_END_TO_END_PIPELINE_SPEC['excluded_claims']` += три устоявшихся токена
  дословно: `lp_solver_verification`, `correctness_of_lp_fe_solver`,
  `correctness_of_the_legacy_pss_pps_implementation`.
- Плюс регенерация `doc/src/proof_specs.rst` штатным генератором (план
  WP-L4-4: docs из живых спек + --check; смена спеки обязана отразиться).

Логика checker'а не меняется (точное равенство кортежа уже enforced).

## 3. Тесты (новый модуль `test_pipeline_excluded_families.py`, 59-й в матрице)

- spec содержит 3 токена; разделение hypotheses/facts/exclusions сохранено;
- Hansen-Sengupta witness (тот же expression/box, что solver-стадия) как
  stage 2 с пересчитанными метаданными → pipeline отвергает
  (пустой claim ≠ stage claim; локальный checker тоже invalid);
- настоящий RohnCellCertificate как stage 2 → pipeline отвергает
  (claim mismatch; enclosure-поле LP — не proof);
- выход PSS (plain interval vector): нет `claim`/`proof` → не входит в
  trusted-base dispatch (`claim has no trusted-base checker`).

## 4. Что slice НЕ делает

- НЕ меняет Lean, registry (89), toolchain (84), manifest, status/stage,
  freeze-tag, fingerprint, логику checker'а/builder'а, поведение стадий.
- НЕ выдумывает новых excluded-токенов; НЕ трогает Level 3 closure-документы.
  НЕ открывает Windows. НЕ объявляет Level 4.

## 5. Ожидаемо

- Полный сьют зелёный (состав 89/107 не меняется).
- `git diff --stat`: 1 prod-файл (3 токена) + 1 тест + doc-регенерация +
  контракт-инфра.

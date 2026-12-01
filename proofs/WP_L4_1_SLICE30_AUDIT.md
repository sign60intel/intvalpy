# WP-L4-1 slice 30 — narrow audit (pipeline excluded-marking for legacy families)

Дата: 2026-12-01.
Тип: технический replay + найденная и закрытая fail-closed дыра.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6). Второй шаг WP-L4-4.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py : pipeline excluded_claims +3 токена +
                                     fail-closed доступ к полям стадий в линковке
test/test_pipeline_excluded_families.py : new, 4 теста (59-й модуль suite)
doc/src/proof_specs.rst                  : +4/−1 строки (регенерация из живых спек)
.github/workflows/proof.yml             : +1 модуль (было 58, стало 59)
test/test_proof_ci_workflow_contract.py  : PROOF_MODULES +1
proofs/WP_L4_1_SLICE30_SPEC.md           : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, новых claim ID, `verified`, Windows, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (probe-скрипты в
  `/tmp/opencode-clean/`, удалены перед коммитом).
- Dev-venv переустановлен из исходника (`--no-deps`) после всех prod-правок;
  пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current без перегенерации (состав 89/107 не менялся).
- Docs `--check` current после штатной регенерации (+4/−1: три токена в
  pipeline excluded-блоке). Ручных правок в rst нет.
- Контракт CI — точное равенство (59 модулей, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current после регенерации (exit 0)
test_pipeline_excluded_families : Ran 4 tests — OK
test_end_to_end_proof_pipeline  : Ran 35 tests — OK (регрессии нет)
test_proof_ci_workflow_contract : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3407 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Главная находка slice — НЕ маркировка, а краш: подмена стадии
  чужеродным сертификатом (Rohn cell без 'dag', Hansen witness без 'box')
  роняла pipeline checker с `KeyError` вместо отказа. Нарушение fail-closed
  принципа (slice 25), поймано собственными новыми тестами до коммита.
  Исправлено helper'ом `_stage_field` (возвращает None вместо raise) во всех
  четырёх линковочных блоках (DAG/box/center/Jacobian); все четыре уже были
  None-tolerant по построению (`_normalized_interval_pairs`,
  `_rational_bounds`, `_fraction_interval_matrix`, `_rational_vector`
  возвращают None на чужих входах — проверено чтением кода). Поведение на
  штатных стадиях не изменилось (полный сьют + 35 pipeline-тестов зелёные).
- Токены — дословно устоявшаяся терминология контрактов
  (`lp_solver_verification`, `correctness_of_lp_fe_solver`,
  `correctness_of_the_legacy_pss_pps_implementation`), новых не выдумано.
  Отдельного токена «heuristic enumeration» в базе нет — и не введён:
  heuristic-перебор (globopt structs, `vertex_solutions`) не имеет
  claim-поверхности (инвентарь WP-L4-2 §5 N), маркировать нечего.
- PSS/PPS честно НЕ запускались (в репо нет ни одного исполняющего вызова;
  входные конвенции legacy-нумерики — вне scope): граница запинена на уровне
  типа (plain interval vector без claim/proof → dispatch отвергает) со ссылкой
  на документированный return type. Rohn/Hansen пины — на живых объектах.
- НЕ заявлены: запуск/верификация legacy-кода, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 30 принят. Пункт плана «excluded-маркировка LP/FE hull и legacy»
закрыт; вместе со slice 29 это покрывает «согласованность звеньев» и
«запрет устаревшего/foreign звена». Остаток WP-L4-4 по плану: соединение
цепочки в единое целое уже существует (builder+checker); следующий шаг —
completion review WP-L4-4 либо точечные доборы по решению владельца.
Level 4 не объявляется.

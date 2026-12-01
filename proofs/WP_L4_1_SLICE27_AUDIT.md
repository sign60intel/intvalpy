# WP-L4-1 slice 27 — narrow audit (live form binding proof)

Дата: 2026-12-01.
Тип: технический replay + измеренные границы. Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Третий шаг WP-L4-3: привязка форм (живое доказательство для всех семейств).

## 1. Diff под аудитом

```text
intvalpy/kernel/solver_core_bridge.py : +2 строки docstring (bicentric: мостится
                                          point-inclusion первого центра)
intvalpy/kernel/__init__.py            : без изменений
test/test_form_polynomial_core_instantiation.py : new, 5 тестов (57-й модуль suite)
.github/workflows/proof.yml           : +1 модуль (было 56, стало 57)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/WP_L4_1_SLICE27_SPEC.md         : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых/изменённых claim ID, `verified`,
Windows, Level 3/4, поведения моста.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (probe-скрипты лежат в
  `/tmp/opencode-clean/`, не в репо).
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Контракт CI — точное равенство (57 модулей, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_form_polynomial_core_instantiation : Ran 5 tests — OK
test_proof_ci_workflow_contract         : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3394 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- По ходу найдены и зафиксированы (не заметены) две измеренные границы:
  1. `slope_form` библиотеки на `x**2` возвращает `[nan, nan]` → builder
     fail-closed отвергает (`observed form value has the wrong shape`); это
     ограничение библиотеки, не proof-слоя; в тесте зафиксовано как
     `assertRaises` на построении источника, а не как bridge-rejection.
  2. `bicentric_form` на `x**2` не строится (`require overlapping centered
     enclosures` / non-finite) → аналогично зафиксировано.
  Мост проверяется там, где источник существует (centered power → reject;
  все 4 конфигурации на полиноме → accept). Ничего не притворяется
  покрытым: вне полиномиального фрагмента формы остаются per-instance.
- Bicentric: задекларировано, что мостится point-inclusion первого центра;
  intersection двух оценок остаётся per-instance фактом form checker'а.
- Средний центр в тестах — явный `[0.5, 0.5]` (детерминировано, не дефолт).
- НЕ заявлены: покрытие division/power Lean-ядром, machine-checked
  mean-value/Baumann (external, задекларированы в spec), новые wrapper'ы
  (не нужны — `check_..._from_form` уже едина), Windows, Level 4.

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

Slice 27 принят. WP-L4-3 остаётся открытым: дальше — end-to-end pipeline
связка (WP-L4-4 вход: WP-L4-3 form ID зафиксированы настоящим slice +
slice 25/26) либо точечные негативные тесты на подмену DAG/центра/боксов,
если владелец захочет их отдельным slice. Level 4 не объявляется.

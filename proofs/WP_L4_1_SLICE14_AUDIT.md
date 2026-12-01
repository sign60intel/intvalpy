# WP-L4-1 slice 14 — narrow audit (subdivision refinement monotonicity)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 1/4/6/9 для subdivision.

## 1. Diff под аудитом

```text
proofs/kernel/FamilyHullMonotonicity.lean   : family_hull_refinement_monotonicity
                                              (induction-free; le_min'/max'_le +
                                              transitivity; по пути две итерации
                                              подбора лемм: add_le_add — n/a,
                                              le_max' — явные аргументы)
intvalpy/kernel/proof_carrying.py           : subdivision_refinement_hull_bound
                                              (pure helper)
intvalpy/kernel/__init__.py                 : 1 экспорт
test/test_solver_subdivision_refinement_core.py : new, 15 тестов
.github/workflows/proof.yml                 : +1 модуль (стал 51)
test/test_proof_ci_workflow_contract.py      : PROOF_MODULES +1
proofs/theorem_manifest.json                : только дайджест FamilyHullMonotonicity.lean
doc/src/proof_specs.rst                     : перегенерация (состав тот же, 88/81)
proofs/WP_L4_1_SLICE14_SPEC.md              : spec (new)
```

НЕТ: новых theorem/claim ID, registry (88), toolchain, status/stage,
freeze-tag, fingerprint, spec/checker/контрактов, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current после перегенерации (только sha
  FamilyHullMonotonicity.lean; statement hashes, состав 88/81 без изменений).
- Docs `--check` current. Контракт-тест — точное равенство (51 модуль,
  один unittest-вызов, матрица 2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_subdivision_refinement_core             : Ran 15 tests — OK
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3306 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность

Лемма и helper доказывают/проверяют только монотонность hull при измельчении
(разные семейства, assignment map) — genuinely новый результат поверх
существующей memberwise `family_hull_monotonicity`, а не её переформулировка.
НЕ заявлены: soundness ячеек, оптимальность PSS/PPS, скорость сходимости,
preservation, conformance. Регистрация леммы — slice 15, перепривязка
subdivision-контрактов — slice 16. По пути зафиксированы две неунификации
тактик (`le_max'` требует явные set+elem) — рабочий процесс, не findings.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 88 / proof files 81
statement_sha256      : без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 106 / 106 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 14 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Следующие шаги — slice 15 (регистрация
refinement-ядра) и slice 16 (перепривязка subdivision-контрактов).
Level 4 не объявляется.

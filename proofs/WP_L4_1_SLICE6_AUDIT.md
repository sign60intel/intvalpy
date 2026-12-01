# WP-L4-1 slice 6 — narrow audit (affine nesting lemma)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 1/4 для аффинного случая.

## 1. Diff под аудитом

```text
proofs/kernel/SolverContractCore.lean   : applyAffine + isotonicity + applyAffinePow
                                          + affine_iteration_nsteps (индукция)
intvalpy/kernel/proof_carrying.py       : affine_nstep_nesting_bound (pure helper)
intvalpy/kernel/__init__.py            : 1 экспорт
test/test_solver_affine_nstep_core.py  : new, 15 тестов
.github/workflows/proof.yml            : +1 модуль (стало 48)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/theorem_manifest.json           : только дайджест SolverContractCore.lean
doc/src/proof_specs.rst                : перегенерация (состав тот же, 85/81)
proofs/WP_L4_1_SLICE6_SPEC.md          : spec (new)
```

НЕТ: новых theorem/claim ID, registry (85), toolchain, status/stage,
freeze-tag, fingerprint, spec/checker/контрактов, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current после перегенерации (только sha файла + 4
  proof_sha256 теорем из него; statement hashes, состав 85/81 без изменений).
- Docs `--check` current. Контракт-тест — точное равенство (48 модулей,
  один unittest-вызов, матрица 2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs)
  (по пути: add_le_add_left → add_le_add_right, иначе не унифицируется
   t i + Σ… ≤ t i + Σ…; поведение не менялось, только правильная лемма)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_affine_nstep_core                       : Ran 15 tests — OK
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3225 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность

Главный результат slice — отрицательный (и это зафиксировано в спеке §0):
прямая перепривязка Krawczyk-контракта к линейному n-step ядру slice 4–5
была бы нечестной (аффинный оператор ≠ линейный; из `K(X) ⊆ X` не следует
`C·D ⊆ D` для magnitude-матрицы; ширины интервального произведения
нелинейны). Slice 6 строит недостающий честный кусок: аффинную лемму
вложенности + helper + тесты, без новых утверждений о неподвижной точке,
скорости, enclosure, preservation, conformance.

НЕ заявлены: fixed-point, скорость, enclosure якобиана, preservation,
compiled conformance, Windows, Level 4. Регистрация леммы — slice 7,
перепривязка Krawczyk-контракта — slice 8.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 85 / proof files 81
statement_sha256      : без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 103 / 103 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 6 принят в узком смысле. Следующие шаги — slice 7 (регистрация
аффинного ядра) и slice 8 (перепривязка Krawczyk-контракта к нему с
каноническим instance M=0/t=m+mid(p)). Level 4 не объявляется.

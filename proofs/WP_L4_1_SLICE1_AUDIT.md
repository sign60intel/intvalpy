# WP-L4-1 slice 1 — narrow audit (preconditioning k-step contraction)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), адаптирована к Level 4 slice.

## 1. Diff под аудитом

```text
HEAD (audit)      : 4c09dbd (Level 4 inventory; slice НЕ закоммичен)
diff scope        : proofs/kernel/SolverContractCore.lean
                    intvalpy/kernel/proof_carrying.py
                    intvalpy/kernel/__init__.py
                    test/test_solver_preconditioning_iterate_core.py (new)
                    .github/workflows/proof.yml
                    test/test_proof_ci_workflow_contract.py
                    proofs/theorem_manifest.json (только дайджест изменённого файла)
                    doc/src/proof_specs.rst (перегенерация из того же manifest)
                    proofs/WP_L4_1_SLICE1_SPEC.md (new, spec, untracked→tracked)
```

Разрешённая граница narrow-слайса соблюдена: один Lean-лемма, один чистый
Python-хелпер, один тест-модуль, workflow/contract-расширение, manifest/docs
перегенерация. НЕТ: новых theorem/claim ID, `verified`, status/stage,
freeze-tag, fingerprint, non-claims, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0 (проверено до коммита).
- Build-артефакты (`build/`, `interval_arithmetics.cpp`) в diff не входят.
- Dev-окружение: scratch-venv `/tmp/opencode/intvalpy-venv` переустановлен из
  текущего исходника (`pip install --no-build-isolation --no-deps`) ТОЛЬКО для
  локального прогона новых тестов; пины репозитория, `library_sha256`, ADR и
  attested Stage 5 artifact не тронуты. Старый снимок-wheel сохранён как
  `/tmp/opencode/wheels_wp6/intvalpy-2.0.3-*.whl`.

## 3. N2/N3 — workflow и контракт

- `proof.yml`: матрица без изменений (ubuntu+macos, Windows deferred);
  ровно один `python -W ignore -m unittest`; новый модуль
  `test_solver_preconditioning_iterate_core` вставлен после
  `test_solver_core_contracts` (стало 46 модулей);
  `shell: bash`, нет `continue-on-error`/`  if:`/`pytest`; native Stage 5
  остаётся в `tests.yml`.
- `test_proof_ci_workflow_contract.py`: `PROOF_MODULES` дополнен в том же
  порядке; контракт — точное равенство списков, не включение.
- Мутации (рассуждение): удаление модуля из workflow или из `PROOF_MODULES`,
  второй unittest-вызов — валят контракт-тест по построению (точный парсинг
  `workflow_proof_modules`).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_preconditioning_iterate_core            : Ran 15 tests — OK
test_proof_ci_workflow_contract                    : Ran 16 tests — OK
test_theorem_manifest / test_generated_proof_specs : 23 / 75 — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3171 tests — OK (skipped=4)
```

Skip-ы: только Stage 5 native-attestation без `.so` (те же 4, что на Level 3).
Примечание: прогон полного сьюта выполнен из `/tmp/opencode-clean`, т.к.
`/tmp/opencode` содержит скрэтч-файл `test_zero_free_improper_division_core.py`
(байт-идентичен репозиторию, от 2026-11-28), затеняющий модуль при discovery;
смысл проверки (installed wheel + test dir) сохранён.

## 5. N5 — честность формулировок

Slice и spec НЕ заявляют: `ρ(C) ≤ r`, Collatz–Wielandt, Gelfand,
применимость предобуславливателя, сохранение solution-set, compiled
conformance, Windows, Level 4. Lean-лемма и docstring'и явно перечисляют
остающиеся external hypotheses. Формулировка Level 3 scoped не затрагивается
(её evidence pinned на `f803dca`/tag).

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only (без изменений)
theorems / proof files: 83 / 81 (без изменений; только sha файла SolverContractCore.lean)
statement_sha256      : без изменений (формулировки существующих теорем не тронуты)
fingerprint           : 04da84aa... (без изменений, toolchain не тронут)
ORACLE_NON_CLAIMS     : 5; global excluded 10; WP-6 local 9; scope tokens 2
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается настоящим slice)
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 1 принят в узком смысле: k-шаговая machine-checked лемма + точная
Python-рекомпутация + 15 тестов + CI-покрытие. Регистрация новой теоремы в
registry/manifest и сужение external hypotheses — отдельные шаги (slice 2+)
с отдельными решениями. Level 4 не объявляется.

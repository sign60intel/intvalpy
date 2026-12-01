# WP-L4-1 slice 12 — narrow audit (registration of the FM step-soundness core)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 2/5/7/10 для FM-шага.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py  : FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM,
                                      spec, spec_facts,
                                      checker check_fourier_motzkin_step_soundness_core_proof,
                                      входы в solver_core_contract_facts,
                                      _TRUSTED_BASE_CHECKERS,
                                      SOLVER_CONTRACT_CORE_CLAIMS, экспорты
intvalpy/kernel/__init__.py        : 3 экспорта
proofs/toolchain.json              : allowed_bound_claims 82 → 83
proofs/theorem_registry.json       : +1 theorem (88)
proofs/theorem_manifest.json       : перегенерация (только новая запись)
doc/src/proof_specs.rst            : перегенерация (новый раздел ядра)
test/test_theorem_manifest.py      : EXPECTED_CLAIMS +1, stage_six +1
test/test_solver_core_contracts.py : перечисления +1 claim/spec/checker
test/test_trusted_base.py          : ожидаемый набор +1
test/test_solver_fm_step_sound_core.py : new, 15 тестов (50-й модуль suite)
.github/workflows/proof.yml        : +1 модуль (стало 50)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/WP_L4_1_SLICE12_SPEC.md     : spec (new)
```

Lean-код НЕ менялся (лемма доказана ранее как supporting-лемма one-step
contradiction; аксиомы — стандартные три, проверено `lake env lean
#print axioms`). НЕТ: `verified`, status/stage, freeze-tag, fingerprint,
non-claims, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current; `bound_claim` в `allowed_bound_claims`,
  `external_hypotheses == []`, `proof_file` отслеживается, `proof_sha256`
  совпадает.
- `test_bound_claims_are_registered_in_python_trusted_base`: новый claim —
  106-й checker. Остальные наборы обновлены только перечислениями.
- Контракт CI — точное равенство (50 модулей, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs)
  (без изменений Lean в slice; сборка подтверждает snapshot)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_fm_step_sound_core                      : Ran 15 tests — OK
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3286 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность сужения

Сужено: одношаговая FM-soundness — была недокументированной supporting-леммой,
стала зарегистрированным ядром
(`solver.core.fourier_motzkin_step_sound.v1`, theorem 88) с checker'ом в
trusted base. Остаточный зазор назван явно:
`multi_step_elimination_trace_soundness` в excluded нового ядра (trace-ядро
покрывает necessity, не soundness — зафиксировано, не смешано).

НЕ сужено: Rohn-контракт `solver.theorem.oettli_section_9_1_...` — обе external
гипотезы остаются; перепривязка — slice 13.
НЕ заявлены: multi-step soundness, completeness, enumeration, LP, preservation,
conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 88 / proof files 81
statement_sha256      : существующие без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 106 / 106 (было 105)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 12 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Следующий шаг — slice 13 (перепривязка
Rohn-контракта к step-soundness ядру). Level 4 не объявляется.

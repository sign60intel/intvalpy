# WP-L4-1 slice 15 — narrow audit (registration of the refinement core)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 2/5/7/10/12; kernel-неймспейс
как у sibling `family_hull_monotonicity` (не solver core).

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py  : FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM,
                                      spec, spec_facts, checker, trusted base
                                      (НЕ solver_core_contract_facts, НЕ
                                      SOLVER_CONTRACT_CORE_CLAIMS — kernel-ядро)
intvalpy/kernel/__init__.py        : 3 экспорта
proofs/toolchain.json              : allowed_bound_claims 83 → 84
proofs/theorem_registry.json       : +1 theorem (89)
proofs/theorem_manifest.json       : перегенерация (только новая запись)
doc/src/proof_specs.rst            : новый раздел ядра (рядом с sibling)
test/test_theorem_manifest.py      : EXPECTED_CLAIMS +1; algebraic spec-match +1
                                      (registry excluded == spec excluded как
                                      множества — учтено побайтово)
test/test_trusted_base.py          : ожидаемый набор +1
test/test_family_hull_refinement_monotonicity_core.py : new, 11 тестов
                                        (зеркало sibling-файла)
test/test_generated_proof_specs.py : +1 documented-тест
.github/workflows/proof.yml        : +1 модуль (стал 52)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/WP_L4_1_SLICE15_SPEC.md     : spec (new)
```

Lean-код НЕ менялся (лемма из slice 14, аксиомы — стандартные три, проверено
`lake env lean #print axioms`). НЕТ: `verified`, status/stage, freeze-tag,
fingerprint, non-claims, Windows, Level 4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest `--check` current; `bound_claim` в `allowed_bound_claims`,
  `external_hypotheses == []`, `proof_file` отслеживается, `proof_sha256`
  совпадает.
- `test_bound_claims_are_registered_in_python_trusted_base`: новый claim —
  107-й checker. NB: sibling-тест на `SOLVER_CONTRACT_CORE_CLAIMS`
  перечисления НЕ тронут — новое ядро kernel, не solver core.
- Контракт CI — точное равенство (52 модуля, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
lake build IntvalpyKernel                          : success (18442 jobs, slice 14)
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_family_hull_refinement_monotonicity_core       : Ran 11 tests — OK
test_generated_proof_specs                         : зелёный в полном сьюте (+1 тест)
test_theorem_manifest / test_trusted_base          : зелёные в полном сьюте
test_proof_ci_workflow_contract                     : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd)      : Ran 3318 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность сужения

Сужено: монотонность hull при измельчении — была helper-only, стала
зарегистрированным ядром (`kernel.family_hull_refinement_monotonicity.v1`,
theorem 89) с checker'ом в trusted base. Остаточный зазор назван явно:
`sequential_subdivision_guarantee` в excluded нового ядра — монотонности
недостаточно для секвенциальной гарантии PSS/PPS.

НЕ сужено: контракты `checked_cell_prefix` / `pss_pps_bounds_guarantee` —
перепривязка subdivision-контрактов — slice 16.
НЕ заявлены: soundness ячеек, оптимальность, скорость, preservation,
conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
statement_sha256      : существующие без изменений
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (было 106)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 15 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Следующий шаг — slice 16 (перепривязка
subdivision-контрактов к refinement-ядру). Level 4 не объявляется.

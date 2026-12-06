# WP-6 — completion review (снятие external hypotheses, scoped)

Дата: 2026-12-06.
Тип: сводный технический review WP-6 (GS-07, C9). Это НЕ независимый review
и НЕ Level 3 declaration. Slice имеет собственный narrow audit
(`AUDIT68_WP6_RATIONAL_WITNESS_ROLE_REPORT.md`) с verdict `AUDIT_CLEAN`
(P0/P1/P2 = 0).

## 1. Pinned snapshot

```text
baseline WP-6 (boundary ADR) : 6eef43e (Accept WP-6 external hypotheses boundary ADR)
slice                        : d55295e (Add WP-6 rational witness role boundary slice)
HEAD                         : настоящий коммит (настоящий обзор + синхронизация плана)
manifest stage               : stage6 / scoped_only (без изменений за WP-6)
theorems                     : 94 (83 на закрытии WP-6 slice + 11 WP-4 directed-rounding)
proof files                  : 87
allowed claims               : 89
live checkers/claims         : 112 / 112
full suite                   : Ran 3517 tests — OK (skipped=4)
manifest --check             : current (exit 0)
docs --check                 : current (exit 0)
Windows                      : без изменений (WP-6 не трогает native attestation)
```

## 2. Состав WP-6 (что сделано)

Три исходные external hypotheses сняты/сужены кумулятивно:

| Hypothesis | Статус | ADR / slice |
|---|---|---|
| `cython_conformance_is_a_regression_bridge_not_a_kernel_proof` | снята, заменена runtime-checked boundary invariant | ADR `f566d25` (WP-5) |
| `proof_inputs_faithfully_serialize_the_mathematical_objects` | снята, заменена scope-token + wire checker binding | ADR `88b0f28`, slice `6bfe586` (WP-5) |
| `rational_enclosures_for_exp_log_sin_and_cos_are_sound` | снята, заменена scope-token `other_transcendental_paths_are_outside_machine_checked_kernel_scope` + finite role slice | ADR `6eef43e`, slice `d55295e` |

Живая граница (`_TRUSTED_BASE_BOUNDARY`) содержит ровно два scope-токена:

```text
legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path
other_transcendental_paths_are_outside_machine_checked_kernel_scope
```

Оба — scope declarations (что находится вне machine-checked границы), а не
доказуемые утверждения; удалить их без расширения scope невозможно. Все 94
manifest-теоремы имеют `external_hypotheses == []`; непустые списки существуют
только в намеренно non-machine-checked contract/pipeline спеках
(solver/form/pipeline/regression-baseline).

## 3. Verdict по exit-критериям WP-6

Из `GAP_LEVEL3_PLAN.md §WP-6`:

1. **"Проверить все гипотезы из `_TRUSTED_BASE_BOUNDARY` на актуальность"** —
   ДА. Осталось ровно два scope-токена; три broad-токена сняты ADR
   `f566d25`, `88b0f28`, `6eef43e`.
2. **"Для каждой: удалить, сузить или заменить proof-backed условием"** — ДА.
   Broad transcendental-токен заменён scope-токеном; снятие обосновано не
   finite Lean-теоремой (она — только классификация ролей), а живым
   trusted-base dispatch/boundary/recompute-аргументом поверх четырёх
   принятых WP-4 теорем (проверено `test_rational_witness_role`).
3. **"Negative test: kernel theorem с непустыми `external_hypotheses`
   отклоняется"** — ДА, на двух уровнях:
   - slice-level: `test_rational_witness_role.py:484`
     `test_non_empty_external_hypotheses_is_rejected`;
   - governance-level: `test_theorem_manifest.py:1121`
     `test_generator_rejects_external_hypotheses` + per-theorem
     `assertEqual(..., [])`.
4. **Exit (C9): граница описана в ADR и журнале без расширения non-claims** —
   ДА. `LEVEL3_WP6_EXTERNAL_HYPOTHESES_ADR.md`, POST
   `proofs/POST_STAGE6_RATIONAL_WITNESS_ROLE.md`, журнал `CURRENT_DESC.md`
   (untracked); non-claims не расширены.

## 4. Границы (что НЕ заявляется)

- C9 strict остаётся `OPEN`: strict GATE-3 = `BLOCKER` (C3/C4 strict открыты).
- Два scope-токена остаются в границе навсегда как объявления границы, а не
  как доказуемые гипотезы; их удаление означало бы claim за пределами
  machine-checked объёма.
- GATE-4/GATE-5 не пройдены; Level 3 не объявлен.
- Finite Lean-теорема `wp4_rational_witness_claims_are_not_unproved_transcendental_enclosures`
  — только классификация ролей, не обоснование soundness (soundness живёт в
  четырёх WP-4 теоремах и их checker'ах).

## 5. Verdict

```text
WP-6 exit: SCOPED_SATISFIED (C9 scoped, как WP-6 exit record)
strict C9: OPEN (при strict GATE-3 BLOCKER)
```

WP-6 закрыт в scoped sense. Дальше: F-04/C6 (GATE-5, WP-7), F-05 (WP-8),
C10/D6 (WP-9) по выбору владельца. Level 3 не объявляется.

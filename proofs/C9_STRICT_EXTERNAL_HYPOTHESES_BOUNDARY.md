# C9 strict external hypotheses — boundary record

Дата: 2026-12-10.
Baseline: `592594c` (C5 strict boundary record, CI 3/3).
Тип: измерительный/governance-артефакт. Не доказательство, не изменяет
manifest, claims, non-claims или статусы. GATE-3/GATE-4/GATE-5 strict
остаются непройденными; Level 3/4 не объявляются.

## 1. Цель

Зафиксировать границу external hypotheses / C9 strict: какие гипотезы сняты
или сужены, какие scope-токены остаются навсегда как объявления границы и
почему strict C9 не может быть объявлен закрытым без отдельного
owner-решения. Это аналог `C3_ELEMENTARY_COMPLETENESS.md`,
`C4_COVERAGE_MAP.md` и `C5_STRICT_COMPILED_CONFORMANCE_BOUNDARY.md`.

## 2. Текущая живая граница

`trusted_base_boundary_facts()['external_hypotheses']` содержит ровно два
scope-токена:

1. `legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path`
2. `other_transcendental_paths_are_outside_machine_checked_kernel_scope`

Они являются объявлениями границы (что находится вне machine-checked пути),
а не доказуемыми утверждениями. Их удаление означало бы claim за пределами
machine-checked объёма.

## 3. Снятые/суженные гипотезы

| Hypothesis | Статус | Основание |
|---|---|---|
| `cython_conformance_is_a_regression_bridge_not_a_kernel_proof` | снята, заменена runtime-checked boundary invariant | ADR `f566d25` (WP-5) |
| `proof_inputs_faithfully_serialize_the_mathematical_objects` | снята, заменена scope-token + wire checker binding | ADR `88b0f28`, slice `6bfe586` |
| `rational_enclosures_for_exp_log_sin_and_cos_are_sound` | снята, заменена `other_transcendental_paths_are_outside_machine_checked_kernel_scope` + finite role slice | ADR `6eef43e`, slice `d55295e` |

## 4. Теоремы и контракты

- Все 172 manifest-теоремы имеют `external_hypotheses == []`.
- Непустые `external_hypotheses` сохраняются только в намеренно
  non-machine-checked contract/pipeline спеках (solver/form/pipeline/
  regression-baseline), где они явно перечислены.
- `_TRUSTED_BASE_BOUNDARY['excluded_claims']` содержит 10 токенов,
  включая `machine_checked_transcendental_theorems`,
  `verified_compiled_kernel`, `global_argument_reduction` и др.
- `_RATIONAL_WITNESS_BOUNDARY_EXCLUSIONS` содержит 10 токенов, включая
  `machine_checked_transcendental_theorems`,
  `machine_checked_series_remainders`, `global_argument_reduction`.

## 5. Что НЕ заявляется

- Удаление или сужение двух scope-токенов границы.
- Machine-checked полнота всех transcendental-путей.
- Machine-checked compiled conformance (C5 strict).
- IEEE-754 rounding, fenv, libm, Cython, LLVM, overflow/underflow,
  NaN/Infinity, general arbitrary-precision.
- GATE-3/GATE-4/GATE-5 strict прохождение.
- Level 3/Level 4.

## 6. Статусы

```text
C9 scoped        : SCOPED_SATISFIED (WP-6 exit record)
strict C9        : OPEN
GATE-3 strict    : BLOCKER
GATE-4           : NOT PASSED
GATE-5 strict    : NOT PASSED
Level 3          : DECLARED_SCOPED (strict NOT CLAIMED)
Level 4          : NOT DECLARED
```

## 7. Что нужно для strict C9 (owner-решение)

1. Явное owner-решение о сохранении или сужении двух scope-токенов.
2. Доказательство или явная фиксация, что все transcendental-пути, кроме
   machine-checked, находятся вне границы.
3. Strict C3/C4/C5 закрытие (иначе strict GATE-3/GATE-5 остаются BLOCKER).
4. Completion audit и явное решение владельца.

Настоящий документ — измерение, не разрешение. GATE-3/GATE-4/GATE-5 strict
не пройдены; Level 3/4 не объявляются.
EOF
echo done
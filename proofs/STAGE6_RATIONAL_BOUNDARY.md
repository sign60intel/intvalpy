# Stage 6: граница рациональных core-утверждений

**Дата:** 2026-11-28  
**Источник истины:** `proofs/theorem_manifest.json`, `proofs/theorem_registry.json`,
генерируемые spec-ы в `doc/src/proof_specs.rst`.  
**Статус manifest:** `stage6`, `declared`. **Claim ID:** не добавлялись.

Этот summary фиксирует границу уже зарегистрированных machine-checkable core-утверждений.
Он не вводит новых claim, theorem name и статусов checker-ов и не расширяет non-claims.

## 1. Что именно проверяется

Manifest содержит 22 theorem-записи, покрывающие 17 уникальных `bound_claim`, и 24
hash-а proof-файлов. Утверждения являются алгебраическими/реляционными core-утверждениями
над конечными рациональными входами и явными рациональными границами; transfer-теоремы
квантифицируют по вещественным значениям (`exact : ℝ`, `Real.exp`, `Real.log`, `Real.sin`,
`Real.cos`, `Real.sqrt`), но их входные данные и границы остаются рациональными. Целые
данные Stage 5 являются частным случаем рациональных; они не моделируют binary64,
IEEE-754 или скомпилированный артефакт.

| Группа | `bound_claim` | Lean proof file |
| --- | --- | --- |
| Рациональная интервальная алгебра | `kernel.operation_endpoint.v1`, `kernel.kaucher_identity_law.v1`, `kernel.kaucher_lattice_law.v1`, `kernel.kaucher_zero_divisor.v1`, `kernel.inclusion_isotone.v1` | `kernel/ArithmeticLaws.lean`, `kernel/KRMultiplication.lean`, `kernel/DualityLaws.lean`, `kernel/IdentityLaws.lean`, `kernel/LatticeLaws.lean`, `kernel/RemainingIdentityLaws.lean`, `kernel/ZeroDivisorLaws.lean`, `kernel/InclusionMonotonicity.lean` |
| Направленное округление и передача границ | `kernel.outward_rounding_arithmetic.v1`, `kernel.outward_rounding_elementary.v1`, `kernel.rounding_context_restoration.v1` | `kernel/OutwardRounding.lean`, `kernel/OutwardArithmetic.lean`, `kernel/RoundingContext.lean`, `kernel/SqrtOutward.lean`, `kernel/ElementaryTransfer.lean` |
| Целочисленное зеркало / extraction boundary | `kernel.stage5_reference_rounding.v1` | `kernel/Stage5Reference.lean` |
| Алгебраические solver cores | `solver.core.preconditioning_weighted.v1`, `solver.core.krawczyk_iteration.v1`, `solver.core.oettli_united_residual.v1`, `solver.core.orthant_elimination_contradiction.v1`, `solver.core.elimination_trace_contradiction.v1`, `solver.core.subdivision_hull_inclusion.v1`, `solver.core.formal_ae_residual_columns.v1` | `kernel/SolverContractCore.lean`, `kernel/OettliCore.lean`, `kernel/OrthantEliminationCore.lean`, `kernel/EliminationTraceCore.lean`, `kernel/SubdivisionHullCore.lean`, `kernel/FormalAECore.lean` |
| Записанный bridge-case core | `kernel.bridge_case_rational_enclosure.v1` | `kernel/BridgeCaseCore.lean` |

Bridge-case claim включает обе теоремы: `bridge_case_rational_enclosure_core` и
`bridge_case_rational_enclosure_batch_core`. Batch-вариант проверяет конечный список
внутренне согласованных case-записей в том же рациональном контракте и не добавляет
conformance-утверждений.

В таблице перечислены proof file-ы, привязанные к theorem-записям.
`kernel/Basic.lean`, `kernel/Stage1Scope.lean` и `kernel/Stage5Mirror.lean` остаются
вспомогательными модулями без отдельного `bound_claim`.

## 2. Единая граница non-claims

Ни один из перечисленных claim-ов не утверждает:

- IEEE-754/binary64-семантику, округление скомпилированного кода, fenv, libm,
  compiler flags или extracted C;
- Cython/compiled-kernel conformance и связь между записанным наблюдением и
  реальным скомпилированным binary;
- аналитические утверждения вне конечных рациональных precondition-ов:
  Collatz–Wielandt, Krawczyk existence/uniqueness, Oettli converse, Shary §11.2.2 /
  §11.4.2, полную кванторную семантику и conformance;
- verified kernel и machine-checked статус внешних инструментов.

Эти пункты остаются внешними гипотезами или явно исключёнными утверждениями; настоящий
summary не доказывает и не опровергает их.

## 3. Как граница обеспечивается

- `proofs/theorem_manifest.json`: 22 theorem-записи, 17 уникальных `bound_claim`,
  24 hash-а proof-файлов, `status = "declared"`;
- `ip.trusted_base_checkers()`: все 17 уникальных `bound_claim` зарегистрированы;
- `test_theorem_manifest.py`: проверяет hash-и, регистрацию, отсутствие `verified`;
- `doc/generate_proof_specs.py --check` и
  `proofs/manage_theorem_manifest.py --check`: генерируемые артефакты воспроизводимы;
- `ORACLE_NON_CLAIMS` остаётся ровно из пяти элементов.

Никаких изменений toolchain pin, manifest status, claim ID, trusted base и generated
spec-ов для этого summary не требуется.

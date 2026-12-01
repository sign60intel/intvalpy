# WP-L4-2 legacy inventory — solver surface classification (2026-12-01)

Baseline: `a0d6187` (slice 19). Механический снимок всего публичного API:
242 класса, из них 20 со checker-backed `is_certified`, 15 с
предикатными `is_certified`, 79 с plain `is_certified`-флагом
(подсчёт MRO-сканом `__dict__`: property vs AnnAssign; наследование не
раздувает множества). Windows закрыт до финализации Level 4.

## 1. P1 — proof-carrying (checker-backed `is_certified`, 20 классов)

Свойство вызывает `check_certificate_by_trusted_base` (или `.check()`).
Флаг нельзя выставить без proof term: конструкторы принимают proof-объект,
а verdict вычисляется чекером при каждом чтении.

8 семейств WP-L4-1 + pipeline + theorem contracts:

`ExistenceCertificate`, `ExpressionFormCertificate`,
`ExpressionInclusionCertificate`, `JanssonGuaranteeCertificate`,
`OettliMembershipCertificate`, `PreconditioningCertificate`,
`ProofCarryingFormalAECertificate`, `ProofCarryingKaucherLatticeCertificate`,
`ProofCarryingKaucherLawCertificate`, `ProofCarryingKaucherZeroDivisorCertificate`,
`ProofCarryingKernelArithmeticCertificate`, `ProofCarryingKernelBridgeCertificate`,
`ProofCarryingOutwardArithmeticCertificate`,
`ProofCarryingOutwardFunctionCertificate`,
`ProofCarryingRoundingContextCertificate`, `ProofCarryingSubdivisionGuarantee`,
`ProofPipelineCertificate`, `RegressionBaselineCertificate`,
`RohnCellCertificate`, `SolverTheoremContractCertificate`.

## 2. P2 — predicate-only `is_certified` (15 классов)

Локальные пересчитываемые предикаты без trusted base. Честные по построению
(вычисляются, а не хранятся), но НЕ являются вердиктами proof infrastructure:

`ComparisonMatrixPropertyResult`, `HMatrixCertificateResult`,
`HausdorffEnclosureResult`, `InducedNonsingularityCertificate`,
`IntervalContinuityResult`, `IntervalMMatrixResult`,
`IntervalMetricPropertiesResult`, `KaucherAbsoluteValueResult`,
`KaucherDistributivityResult`, `MMatrixWitnessResult`, `MatrixNormAxiomResult`,
`MultimetricLipschitzResult`, `NestedIntervalResult`, `SchultzIterationResult`,
`VectorNormAxiomResult`.

## 3. W — witness-only, явно маркированные

- `HansenSenguptaCertificate`: docstring "remains a witness-only certificate
  ... carries no proof term"; тест `test_hansen_sengupta_is_witness_only_not_proof_carrying`
  (`is_certified` False, `check()` invalid).
- `RohnCellCertificate.enclosure` (LP enclosure): "carried for compatibility ...
  is not part of the machine-checked proof".
- legacy PSS/PPS (`linear/PSS.py`, `PPS.py`): возвращают только interval vector;
  docstring subdivision_certificates: "returns only an interval vector".
- `Gauss_Seidel`: возвращает plain Interval ("external estimate"), claim'ов нет.
- `vertex_solutions`: возвращает `np.ndarray`, claim'ов нет.
- `multimethod.NotWorseCertificate`: вообще нет поля `is_certified` —
  только `is_not_worse` + инварианты в `__post_init__` (схема, не proof).

## 4. H — plain `is_certified` bool-поля (pinned set, 79 классов)

Живой флаг БЕЗ checker-backed property. Правило чтения: это заявление
конструктора (результат пересчёта/эвристики), а НЕ вердикт trusted base.
Полный перечень — в tripwire-тесте (`PINNED_PLAIN_FLAG_CLASSES`);
первые строки docstring — в §3 slice-20 spec (снимок). Ни один класс из
множества НЕ имеет поля `claim` (проверено перебором) — значит, ни один
не может попасть в trusted-base dispatch, который ключуется claim-строками.

## 5. N — plain outputs (без сертификационной риторики)

`vertex_solutions` (ndarray), `Gauss_Seidel` (Interval box),
`NotWorseCertificate` (нет `is_certified`), globopt plain structs
(`WorkingBox`, `MonotonicityReduction`, `OptimizationResult` без cert-флагов),
`MonotonicityCertificate.excludes_interior_extremum` (чистый предикат).

## 6. Выводы для WP-L4-2

1. Финальный `is_certified: True` БЕЗ proof object возможен только для
   H-классов и W-классов; ни один из них не проходит через trusted base и
   (кроме `MultiMethodResult.is_certified`-стиля имён) не выдаёт себя за
   machine-checked. Имена — records/results/witnesses, не proofs.
2. Единственный живой путь "solver → theorem contract" —
   `proof_pipeline.py` → Krawczyk; остальные 7 семейств — через builders
   в тестах. Встраивание контрактов в живые API — отдельное решение
   (slice 21+).
3. Tripwire-тест `test_legacy_witness_marking.py` фиксирует множества
   P1/P2/H (§7 Audit): новый certificate-класс, смена backing'а или
   появление `claim` у H-класса валят тест и требуют явного обновления
   инвентаря.

## 7. Что НЕ covered

Поштучный data-flow аудит всех 79 H-классов (кто читает их флаги как
финальный вердикт) — за пределами одного slice; критичные пути 8 семейств
проверены (все P1). При встраивании контрактов каждый затронутый вызов
проверяется отдельно. RAG-переиндексация — пакетно при восстановлении MCP.

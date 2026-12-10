# C5 strict compiled conformance — boundary record

Дата: 2026-12-10.
Baseline: `f7a94ab` (WP-4 completion review, CI 3/3).
Тип: измерительный/governance-артефакт. Не доказательство, не изменяет
manifest, claims, non-claims или статусы. GATE-3/GATE-4/GATE-5 strict
остаются непройденными; Level 3/4 не объявляются.

## 1. Цель

Зафиксировать фактическую границу Stage 5 / C5 strict: что именно
machine-checked, что является runtime-наблюдением, что остаётся excluded
и почему strict C5 не может быть объявлен закрытым без отдельного
owner-решения. Это аналог `C3_ELEMENTARY_COMPLETENESS.md` и
`C4_COVERAGE_MAP.md` для compiled-conformance оси.

## 2. Что доказано (scoped WP-5)

### 2.1 Lean-ядро (core-only integer mirror)

- `proofs/kernel/Stage5Mirror.lean` — целочисленный mirror outward rounding,
  без Mathlib и без floating-point reassociation.
- `proofs/kernel/Stage5Reference.lean` — refinement mirror ↔ Stage 3
  `roundDown`/`roundUp`.
- `proofs/kernel/Stage5EndpointOrder.lean` — упорядоченность extracted
  endpoints.
- `proofs/kernel/Stage5ExportedOrder.lean` — упорядоченность экспортируемых
  `Int64` entry points.
- `proofs/kernel/Stage5BridgeRole.lean` — конечная role-классификация:
  bridge/reference claims не являются kernel conformance proof.
- `proofs/kernel/Stage5WireSerialization.lean` — конечный multiset lemma +
  checker binding exact wire + canonical digest.

### 2.2 Claims (5 Stage 5)

| Claim | Содержание | Статус |
|---|---|---|
| `kernel.stage5_reference_rounding.v1` | reference rounding mirror | scoped |
| `kernel.stage5_extracted_endpoint_order.v1` | extracted endpoints ordered | scoped |
| `kernel.stage5_exported_endpoint_order.v1` | exported endpoints ordered (native attestation) | scoped |
| `kernel.stage5_bridge_role.v1` | bridge/reference role classification | scoped |
| `kernel.stage5_wire_serialization.v1` | wire serialization binding | scoped |

Все имеют `external_hypotheses = ()` и только allowed axioms.

### 2.3 Native attestation (trusted harness)

- `STAGE5_NATIVE_BUILD_PIN`: compiler `clang 22.1.8`, binutils `2.38-4ubuntu2.14`,
  gcc-14 `14.3.0-12ubuntu1~22~ppa2`, флаги `-fno-fast-math -ffp-contract=off
  -fno-associative-math`, generated C SHA-256, library SHA-256.
- `stage5_native_attestation(...)` хеширует байты библиотеки до и после вызова;
  отсутствие attestation = reject.
- Native attestation подтверждена только на **Ubuntu** (`tests.yml`,
  `INTVALPY_STAGE5_NATIVE_BUILD=1`); proof job на 3 ОС проверяет только
  role/order/wire-контракты.

## 3. Что НЕ доказано и не заявляется (strict C5)

- `verified_compiled_kernel` — остаётся excluded.
- `stage5_extracted_kernel_implementation`, `extracted_c_binary_conformance` —
  остаются excluded.
- `full_binary64_conformance`, `compiled_fenv_conformance` — остаются excluded.
- Нет proof о real `double`, hardware `fenv`, libm, Cython conformance, LLVM,
  overflow/underflow, NaN/Infinity, general arbitrary-precision.
- Extracted reference — рациональный integer mirror, не compiled IEEE-754
  kernel (`proofs/kernel/Stage5Reference.lean:14-22`).
- Regression oracle — не proof conformance
  (`intvalpy/kernel/stage5_regression_oracle.py:42-48`).
- Native attestation подтверждает только pinned build и observed outputs
  extracted endpoints; она не является universal conformance proof.

## 4. Статусы

```text
C5 scoped                    : SCOPED_SATISFIED (WP-5 completion review)
strict C5 (pinned scope)     : CLOSED_BY_D10 (proofs/D10_STRICT_C5_CLOSURE_RECORD.md)
strict C5 (broad compiled)   : OPEN (non-claim)
verified_compiled_kernel     : remains excluded globally and for other theorems
GATE-3 strict    : BLOCKER
GATE-4           : NOT PASSED
GATE-5 strict    : NOT PASSED
Level 3          : DECLARED_SCOPED (strict NOT CLAIMED)
Level 4          : NOT DECLARED
```

## 5. Что было нужно для strict C5 (owner-решение; D10 закрыл pinned scope)

1. Явное решение о снятии или сужении `verified_compiled_kernel` и
   `extracted_c_binary_conformance` (WP-9 territory).
2. Machine-checked связь с real `double`/hardware `fenv`/libm/Cython/LLVM
   либо явная фиксация, что такие claims остаются вне scope.
3. Cross-platform native attestation (Windows/macOS) или явное ограничение
   attestation на Ubuntu.
4. Overflow/underflow, NaN/Infinity, general arbitrary-precision — либо proof,
   либо non-claim.
5. Completion audit и явное решение владельца.

Настоящий документ — измерение, не разрешение. D10 закрыл strict C5 только
в pinned native scope; broad compiled conformance остаётся non-claim.
GATE-3/GATE-4/GATE-5 strict не пройдены; Level 3/4 не объявляются.
# WP-5 — strict completion review (Stage 5 compiled conformance)

Дата: 2026-12-10.
Тип: governance/review-артефакт. Не доказательство, не изменяет manifest,
claims, non-claims или статусы. Не объявляет Level 3/4.

## 1. Pinned snapshot

```text
HEAD                   : 86404b5 (WP-9 strict completion audit, CI 3/3)
manifest stage/status  : stage6 / scoped_only
theorems               : 172
proof files            : 165
allowed bound claims   : 167
live checkers/claims   : 190 / 190
full suite             : Ran 5111 tests — OK (skipped=4)
freeze-tag             : stage6-scoped-only-freeze
verified IDs           : 0
Level 3                : DECLARED_SCOPED (strict NOT CLAIMED)
Level 4                : NOT DECLARED
```

## 2. Что сделано (WP-5 scoped)

Вариант C (ADR `3746759`): extracted integer mirror + Python binding,
refinement-слой, native attestation (Ubuntu), bridge role, wire
serialization, CI gating. WP-5 scoped exit: `SCOPED_SATISFIED (C5 scoped)`.

Stage 5 claims (5):
- `kernel.stage5_reference_rounding.v1`
- `kernel.stage5_extracted_endpoint_order.v1`
- `kernel.stage5_exported_endpoint_order.v1`
- `kernel.stage5_bridge_role.v1`
- `kernel.stage5_wire_serialization.v1`

## 3. Strict C5 — что остаётся OPEN

Strict C5 требует machine-checked связь между формальной спецификацией и
реально исполняемым compiled ядром. Scoped WP-5 доказывает только
integer-mirror path и attested exported endpoints; strict C5 остаётся OPEN
по дизайну, потому что вне границы остаются:

- real `double`, hardware `fenv`, libm;
- Cython/LLVM conformance;
- overflow/underflow, NaN/Infinity, general arbitrary-precision;
- `verified_compiled_kernel`, `stage5_extracted_kernel_implementation`,
  `extracted_c_binary_conformance` (остаются excluded до WP-9/owner-решения).

## 4. Границы

- Native attestation подтверждена только на Ubuntu (`tests.yml`).
- Proof job на 3 ОС проверяет только role/order/wire-контракты и пропускает
  native-attestation ветки.
- `verified_compiled_kernel` не снят.
- GATE-3 strict остаётся `BLOCKER`.
- GATE-4/GATE-5 strict не пройдены.
- Level 3/4 не объявляются.

## 5. Verdict

```text
WP-5: SCOPED_SATISFIED (C5 scoped)
strict C5 (pinned scope): OPEN (D10 withdrawn)
strict C5 (broad compiled): OPEN (non-claim)
verified_compiled_kernel: remains excluded globally
GATE-3 strict: BLOCKER
GATE-4: NOT PASSED
GATE-5 strict: NOT PASSED
Level 3: DECLARED_SCOPED (strict NOT CLAIMED)
Level 4: NOT DECLARED
```

WP-5 strict остаётся OPEN: D10 отозван. Slice `ce8cdad` остаётся
scoped-артефактом, closure не объявлен. Дальше: strict C9, GATE-5 strict
и отдельное решение владельца.
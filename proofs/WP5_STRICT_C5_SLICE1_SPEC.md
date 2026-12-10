# WP-5 strict C5 slice 1 — pinned native conformance (spec)

Дата: 2026-12-10.
Baseline: `b09d04c` (WP-5 strict C5 ADR, ACCEPTED).
Первый proof slice strict C5 по ADR `LEVEL3_WP5_STRICT_C5_ADR.md`:
pinned native conformance of the extracted integer kernel.

## 1. Что уже есть (измерено, не предполагается)

- `kernel.stage5_reference_rounding.v1` — integer mirror ↔ Stage 3
  `roundDown`/`roundUp`.
- `kernel.stage5_exported_endpoint_order.v1` — attested exported endpoints
  ordered (Ubuntu native attestation).
- `Stage5NativeAttestation` + `stage5_native_attestation(...)` — trusted
  runtime observation outside `proof.inputs`.
- `STAGE5_NATIVE_BUILD_PIN` — clang 22.1.8, binutils/gcc-14, flags,
  generated-C and library SHA-256.

**Не доказано**: real `double`, IEEE-754 rounding, hardware `fenv`, libm,
Cython, LLVM, overflow/underflow, NaN/Infinity, non-Linux native builds.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Stage5PinnedNativeConformance.lean`:

```text
theorem stage5_pinned_native_endpoints_match_mirror
    (unitDen steps num den : Int64),
    0 < unitDen.toInt, 0 < steps.toInt, 0 < den.toInt
────────────────────────────────────────────────────────────
(exportedRoundDownScaled ...).toInt = roundDownScaled ...
  ∧ (exportedRoundUpScaled ...).toInt = roundUpScaled ...
```

Композиция двух принятых exported refinement lemmas
(`exported_round_down_scaled_toInt`, `exported_round_up_scaled_toInt`).
Без `sorry`/`admit`/`axiom`/`unsafe`; локальный `lake build` — exit 0
(4607 jobs).

### Python

- `KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM =
  'kernel.stage5_pinned_native_conformance.v1'`.
- Spec: 7 checked facts — pin match, wire parse, positive parameters,
  attestation/wire equality, native endpoints = mirror,
  `outward_enclosure_holds` (endpoints enclose the exact rational value and
  the value is inside the format range), holds.
- Checker: exact-builtin envelope/wire + `Stage5NativeAttestation`;
  отсутствие attestation = reject. Trusted-base dispatch расширен на этот
  claim (keyword-only `native_attestation`).
- Non-claims (7): `IEEE_754_rounding`,
  `Cython_extension_conformance`, `transcendental_operations`,
  `full_binary64_conformance`, `compiled_fenv_conformance`,
  `out_of_range_overflow_enclosure`,
  `stage5_extracted_kernel_implementation`.
  `verified_compiled_kernel` и `extracted_c_binary_conformance` **сняты
  только для этого claim** по явному owner-решению (strict C5 ADR).

## 3. Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 173.
- `proofs/toolchain.json`: +1 allowed claim, 167 → 168.
- `proofs/lakefile.toml`: root `kernel.Stage5PinnedNativeConformance`.
- manifest (166 proof files, 173 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

## 4. Тесты

`test/test_stage5_pinned_native_conformance.py` (22 теста): pin/digest/
symbols, attestation presence, input/endpoint tamper, out-of-range,
wire hardening, Int64 range, canonical envelope, hash, trusted/direct
parity, expected-hash forwarding, boundary preserves broader non-claims.
Обновлены три Stage 5 guard-теста: новый claim добавлен в точный список,
identifier-ban `conformance` разрешён ровно для него. 22/22.

## 5. Что slice НЕ делает

- НЕ закрывает strict C5 целиком: non-Linux builds, real `double`,
  IEEE-754/fenv/libm/Cython/LLVM, overflow/NaN остаются non-claims.
- НЕ меняет глобальную границу: `_TRUSTED_BASE_BOUNDARY` по-прежнему
  содержит `verified_compiled_kernel` и `extracted_c_binary_conformance`.
- НЕ меняет stage/status, freeze-tag, `verified`-ID, Level 3/4 документы.
- GATE-3 strict остаётся `BLOCKER`; GATE-4/GATE-5 strict не пройдены.

## 6. Дальнейший шаг

Strict evidence run на pinned Linux CI job; затем отдельное owner-решение
о declared strict C5 closure. Level 3/4 не объявляются.

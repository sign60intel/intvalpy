# LEVEL 3 — scoped wording re-confirmation on the D9 boundary

Дата: 2026-12-06.
Тип: отдельное явное решение владельца после
`COMPLETION_AUDIT_DELTA_PASS` (граница D9). Настоящая запись re-подтверждает
scoped-формулировку от 2026-12-01 на новой границе и не меняет
machine-checked содержимое, manifest proof bytes, claims/non-claims,
`library_sha256`, ADR и attested artifact.
Статус: `ACCEPTED (EXPLICIT_USER_DECISION)` (2026-12-06).

## 1. Решение

```text
decision          : ACCEPTED (EXPLICIT_USER_DECISION)
wording (RU)      : «Level 3 реализован machine-checked kernel в заявленном объёме»
wording scope     : SCOPED ONLY (см. §3)
manifest          : "stage": "stage6", "status": "scoped_only" (без изменений)
Level 3 status    : DECLARED_SCOPED (re-подтверждено на границе D9)
strict Level 3    : NOT CLAIMED
```

Основание: D9 (`proofs/D9_NEW_FROZEN_BOUNDARY_RECORD.md`),
`proofs/COMPLETION_AUDIT_C1_C10_DELTA_D9.md`
(verdict `COMPLETION_AUDIT_DELTA_PASS`), D8 (F-04/C6 strict),
независимый WP-8 review (`INDEPENDENT_REVIEW_VALID`, без P0/P1),
F-05 `CLOSED_BY_D5`.

## 2. Что означает «в заявленном объёме» (граница D9)

- Machine-checked kernel: 94 теоремы / 87 proof files / 89 bound claims,
  `lake build IntvalpyKernel` exit 0 (Proof CI, 3 ОС), axioms только
  `{Classical.choice, propext, quot.sound}`, без `sorry/admit/unsafe/+native`.
- C1/C2/C7/C8 CLOSED; C3/C4/C5 SCOPED_SATISFIED; C9 CLOSED как scoped WP-6 exit
  record; C6 scoped `CLOSED_BY_D7`, strict `CLOSED_BY_D8` (3-ОС evidence);
  C10 scoped `CLOSED_BY_D9`, strict `CLOSED` delta-аудитом на границе D9;
  F-05 `CLOSED_BY_D5` + независимый scoped review.
- Evidence anchor: pushed `f7b1bcd` (Proof `47627445325` и Tests `47627445327`,
  оба success; 3-ОС матрица); fingerprint
  `8ffc50899155793d46c4374e52bb286bf518f33295a4b9e90fe2f0a817ebb60d`;
  freeze-tag `stage6-scoped-only-freeze` на `3df9087`.
- Live граница: `ORACLE_NON_CLAIMS` 5, global excluded 10, WP-6 spec-local 9
  byte-identical, scope tokens 2, `verified` ID нет.

## 3. Что формулировка НЕ означает

- Не заявляет strict IEEE-754 / host-`double` / LLVM / Cython / libm / `fenv` /
  compiler conformance (C3 strict PARTIAL, C4/C5 strict OPEN).
- Не снимает strict GATE-3 BLOCKER и strict GATE-4/GATE-5 NOT PASSED
  (GATE-5 strict требует strict C5/C9 — они OPEN по дизайну).
- Не превращает scoped C3/C4/C5/C9 в strict CLOSED.
- Не добавляет `verified`, не расширяет claims/non-claims, не меняет
  `library_sha256`.
- Не является Level 4 и не трогает manifest `stage6` как рациональную границу
  Kernel Level 3.
- 3-ОС зелёный proof job относится к C6 (инфраструктура проверки), а не к
  strict conformance исполняемого ядра.

## 4. Проверки на момент решения

```text
manage_theorem_manifest.py --check  : theorem manifest is current (exit 0)
generate_proof_specs.py --check     : generated document is current (exit 0)
test_proof_ci_workflow_contract.py  : Ran 16 tests — OK
proof-suite (65 модулей)            : Ran 1632 tests — OK (skipped=4)
полный unittest (installed wheel)   : Ran 3517 tests — OK (skipped=4)
git diff --check                    : exit 0
```

Локальные проверки — технический evidence; authenticated логи привязаны к
`f7b1bcd` (прямой предок решения), machine-checked содержимое то же
(дельта решения — только governance-документ).

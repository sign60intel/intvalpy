# LEVEL 3 — scoped wording decision (2026-12-01)

Дата: 2026-12-01.
Тип: отдельное явное решение владельца после `COMPLETION_AUDIT_SCOPED_PASS`.
Настоящая запись разрешает только scoped-формулировку ниже и не меняет
machine-checked содержимое, manifest proof bytes, claims/non-claims,
`library_sha256`, ADR и attested artifact.

## 1. Решение

```text
decision          : ACCEPTED (EXPLICIT_USER_DECISION)
wording (RU)      : «Level 3 реализован machine-checked kernel в заявленном объёме»
wording scope     : SCOPED ONLY (см. §3)
manifest          : "stage": "stage6", "status": "scoped_only" (без изменений)
Level 3 status    : DECLARED_SCOPED
strict Level 3    : NOT CLAIMED
```

Основание: `GAP_LEVEL3_PLAN.md §WP-9 п.4`, `LEVEL3_SCOPED_COMPLETION_ADR.md п.7`,
`proofs/COMPLETION_AUDIT_C1_C10_FINAL.md §10 Verdict COMPLETION_AUDIT_SCOPED_PASS`.

## 2. Что означает «в заявленном объёме»

- Machine-checked kernel: 83 теоремы / 81 proof file / 78 bound claims,
  `lake build IntvalpyKernel` 18442 jobs OK, axioms только
  `{Classical.choice, propext, quot.sound}`, без `sorry/admit/unsafe/+native`.
- C1/C2/C7/C8 CLOSED; C3/C4/C5 SCOPED_SATISFIED; C9 CLOSED как scoped WP-6 exit
  record; C6 CLOSED_BY_D7 (Ubuntu+macOS, до Level 4); C10 CLOSED_BY_D6.
- Evidence anchor: pushed `de62a13` (предки `2db62bd` с authenticated Proof
  `46552385437` и Tests `46552380834`); D6/tag/audit дельта не меняет
  Lean/toolchain/proof bytes, fingerprint
  `04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031` прежний.
- Live граница: `ORACLE_NON_CLAIMS` 5, global excluded 10, WP-6 spec-local 9
  byte-identical, scope tokens 2, `verified` ID нет.

## 3. Что формулировка НЕ означает

- Не заявляет strict IEEE-754 / host-`double` / LLVM / Cython / libm / `fenv` /
  compiler conformance (C3 strict PARTIAL, C4/C5 strict OPEN).
- Не заявляет проверенность Windows и не заявляет три ОС (Windows proof
  DEFERRED UNTIL LEVEL 4; strict C6 OPEN).
- Не снимает strict GATE-3 BLOCKER и strict GATE-4/GATE-5 NOT PASSED.
- Не превращает scoped C3/C4/C5/C9 в strict CLOSED.
- Не добавляет `verified`, не расширяет claims/non-claims, не меняет
  `library_sha256`.
- Не является Level 4 и не трогает manifest `stage6` как рациональную границу
  Kernel Level 3.

## 4. Проверки на момент решения

```text
lake build IntvalpyKernel           : Build completed successfully (18442 jobs)
manage_theorem_manifest.py --check  : theorem manifest is current (exit 0)
generate_proof_specs.py --check     : generated document is current (exit 0)
test_theorem_manifest.py            : Ran 23 tests — OK
test_generated_proof_specs.py       : Ran 75 tests — OK
test_proof_ci_workflow_contract.py  : Ran 16 tests — OK
полный unittest (installed wheel)   : Ran 3156 tests — OK (skipped=4)
git diff --check                    : exit 0
```

Локальные проверки — технический evidence; authenticated логи привязаны к
`2db62bd` (предок решения), machine-checked содержимое то же.

## 5. Дальше

- Windows возвращается в proof-матрицу на Level 4 по
  `proofs/WINDOWS_PROOF_DEFERRED.md`.
- Любое расширение scope, strict conformance или Level 4 — отдельными
  решениями и отдельными аудитами.

# D6 — SCOPED_ONLY governance transition (2026-12-01)

Дата: 2026-12-01.

## 1. Решение владельца

Пользователь явно выбрал направление `SCOPED_ONLY` и уточнил точные значения:

```text
target stage   : stage6
target status  : scoped_only
```

Это отдельное решение **D6**. Оно применяет WP-9 после того, как D7 закрыл
F-04/C6, а `proofs/GATE5_SCOPED_RECORD.md` зафиксировал scoped GATE-5.
Токен `scoped_only` — **governance-статус**, а не новое machine-checked
утверждение и не формулировка Level 3.

Запись по шаблону `proofs/D6_TARGET_STATUS_MEMO.md §7`:

```text
D6 decision
date                : 2026-12-01
decision            : ACCEPTED
target stage        : stage6
target status       : scoped_only
old fingerprint     : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
new fingerprint     : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
old freeze-tag      : stage6-rational-boundary-freeze
new freeze-tag      : stage6-scoped-only-freeze
claim scope delta   : none
ORACLE_NON_CLAIMS   : 5, unchanged
global excluded     : 10, unchanged
WP-6 local excluded : 9, byte-identical
verified IDs added  : none
GATE-5 status       : PASSED (scoped), NOT PASSED (strict)
completion audit    : PENDING
Level 3 wording     : NOT ALLOWED
```

## 2. Prerequisites (проверены)

```text
F-04 / C6       : CLOSED_BY_D7 (Ubuntu+macOS, до Level 4)
GATE-5 scoped   : PASSED (proofs/GATE5_SCOPED_RECORD.md)
WP-8 freeze     : 30bbd45 — предшествует финальному evidence commit
final SHA       : 2db62bd9f06f159739e0897cedfc0937bd5a6e09
Proof run       : 46552385437 (ubuntu + macos, success, 1271 OK skipped=4)
Tests run       : 46552380834 (3176 OK, library c4b4a2dd...)
```

Оба run привязаны к pushed SHA `2db62bd` и загружены через authenticated `gh api`.

## 3. Фактическое изменение

```text
proofs/theorem_manifest.json
  stage  : stage6                 (без изменений)
  status : declared → scoped_only

proofs/manage_theorem_manifest.py
  GOVERNANCE_STATUS = "scoped_only"
  (generator остаётся stdlib-only; детерминированный вывод)

doc/src/proof_specs.rst
  пересгенерирован из того же manifest

test/test_theorem_manifest.py
test/test_generated_proof_specs.py
  ожидаемый status обновлён с declared на scoped_only
```

Ни один Lean-файл, proof digest, toolchain-файл, registry-запись, claim,
non-claim или attested artifact не менялся.

## 4. Old / new fingerprint и freeze-tag

```text
old fingerprint : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
new fingerprint : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
                   (без изменений — toolchain/proof bytes не тронуты)

old freeze-tag  : stage6-rational-boundary-freeze
new freeze-tag  : stage6-scoped-only-freeze
                   (создаётся локально на D6-коммите; не пушится)
```

Fingerprint не изменился: D6 не трогает toolchain, Lean-файлы или proof-диджесты.
Новый тег фиксирует **governance-границу** (`declared` → `scoped_only`), а не
новый машинно-проверенный снимок. Он создаётся после коммита D6 и остаётся
локальным до явного разрешения на push тегов.

## 5. Claim scope delta

```text
claim scope delta        : none
ORACLE_NON_CLAIMS        : 5, без расширения
global excluded claims   : 10, без изменений
WP-6 spec-local excluded : 9, byte-identical
live scope tokens        : 2, без расширения
verified IDs added       : нет
theorems                 : 83
proof files              : 81
axioms                   : Classical.choice, propext, quot.sound
forbidden                : нет sorry/admit/unsafe/native
library_sha256           : c4b4a2dd... (без изменений)
```

D6 не превращает strict `PARTIAL`/`OPEN` для C3/C4/C5/C9 в `CLOSED`.

## 6. Проверки после применения

```text
lake build IntvalpyKernel           : Build completed successfully (18442 jobs)
manage_theorem_manifest.py --check : theorem manifest is current (exit 0)
generate_proof_specs.py --check     : generated document is current (exit 0)
test_theorem_manifest.py            : Ran 23 tests — OK
test_generated_proof_specs.py       : Ran 75 tests — OK
test_proof_ci_workflow_contract.py  : Ran 16 tests — OK
полный unittest (installed wheel)   : Ran 3156 tests — OK (skipped=4)
git diff --check                    : exit 0
```

Локальные проверки — технический evidence; authenticated proof-логи остаются
привязанными к `2db62bd`. D6 не меняет Lean-код и proof-диджесты, поэтому
машинно-проверенное содержимое тех же логов остаётся применимым. Если финальный
completion audit потребует строгого совпадения SHA с D6-коммитом, нужен новый
proof-run после push D6 — отдельное решение, не часть этого D6.

## 7. Состояние после D6

```text
D6                : ACCEPTED (EXPLICIT_USER_DECISION)
WP-9              : APPLIED (D6)
C10 / D6          : CLOSED_BY_D6
manifest          : "stage": "stage6", "status": "scoped_only"
GATE-5 scoped     : PASSED
GATE-5 strict     : NOT PASSED
Completion audit  : PENDING — не проведён
Level 3 wording   : NOT ALLOWED до положительного verdict
```

## 8. Что D6 НЕ делает

- не объявляет Level 3 и не даёт права на формулировку «Level 3 реализован…»;
- не заменяет completion audit по C1–C10;
- не меняет `library_sha256`, ADR или attested Stage 5 artifact;
- не расширяет claims/non-claims и не добавляет `verified`;
- не делает Windows проверенным; Windows остаётся отложенным до Level 4;
- не переводит strict GATE-3/GATE-4 и strict C3/C4/C5/C9 в пройденные.

## 9. Следующий шаг

Completion audit по C1–C10 с явным verdict по scoped/strict границам. Только
после положительного verdict и отдельного решения можно использовать формулировку
Level 3.

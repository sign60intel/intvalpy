# GATE-5 — scoped record (2026-12-01)

Дата: 2026-12-01.

## 1. Verdict

```text
GATE-5 scoped  : PASSED (PER_SCOPED_ADR + D7)
GATE-5 strict  : NOT PASSED
D7             : ACCEPTED (EXPLICIT_USER_DECISION)
F-04 / C6      : CLOSED_BY_D7 (Ubuntu+macOS, до Level 4)
D6             : ACCEPTED по отдельному решению после этого record
C10 / D6       : CLOSED_BY_D6 (scoped/governance, proofs/D6_SCOPED_ONLY_RECORD.md)
WP-9 / D6      : ПРИМЕНЁН после GATE-5
Completion audit : PENDING
Level 3        : НЕ ОБЪЯВЛЕН
```

Это **scoped** прохождение гейта по правилу `LEVEL3_SCOPED_COMPLETION_ADR.md`
п. 6: «record GATE-5 with C5 scoped-satisfied, C9 closed and C6/F-04 closed only
by the real remote logs». Оно не превращает strict `GATE-3` из `BLOCKER` в
пройденный и не открывает strict `GATE-4`.

## 2. Критерий и его выполнение

Критерий `GAP_LEVEL3_PLAN.md §4`:

```text
GATE-5 | WP-5 + WP-6 + WP-7 | C5, C9, C6, F-04 закрыты; remote логи есть
```

| Вход | Состояние | Основание |
|---|---|---|
| C5 | `SCOPED_SATISFIED` (не strict `CLOSED`) | WP-5 slice с attested native witness: `proofs/POST_STAGE6_EXPORTED_ENDPOINT_ORDER.md`, ADR `da93547` |
| C9 | `CLOSED` как scoped WP-6 exit record | `proofs/POST_STAGE6_RATIONAL_WITNESS_ROLE.md`, ADR `6eef43e`; 2 scope tokens, 10 global excluded, 9 WP-6 spec-local |
| C6 | `CLOSED_BY_D7` | `proofs/D7_TWO_PLATFORM_EVIDENCE.md`; authenticated Proof `46552385437` на `2db62bd` |
| F-04 | `CLOSED_BY_D7` | тот же evidence; Windows отложен до Level 4, двухплатформенная приёмка принята владельцем |
| Remote логи | есть, привязаны к pushed SHA | `46552385437` (Proof), `46552380834` (Tests) |

WP-8 precedent: `30bbd45 Freeze post-WP-8 scoped completion package` находится
в истории до финального SHA; финальный proof-run выполнен **после** WP-8.

## 3. Evidence anchor

```text
SHA           : 2db62bd9f06f159739e0897cedfc0937bd5a6e09
remote master : 2db62bd9f06f159739e0897cedfc0937bd5a6e09 (личный fork)
origin master : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151 (не тронут)

Proof         : https://github.com/sign60intel/intvalpy/actions/runs/46552385437
                completed / success
                ubuntu-latest : job 142318792115, success 01:19:19Z → 01:23:21Z
                macos-latest  : job 142318792414, success 01:19:20Z → 03:40:10Z
                theorem manifest is current; Ran 1271 tests — OK (skipped=4);
                Check generated proof specifications — success

Tests         : https://github.com/sign60intel/intvalpy/actions/runs/46552380834
                completed / success; Ran 3176 tests — OK; ITF1788 — OK
                library-sha256 c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0

Логи         : /tmp/opencode/proof_ubuntu_2db62bd.log
                /tmp/opencode/proof_macos_2db62bd.log
                /tmp/opencode/tests_2db62bd.log
```

Все логи загружены через authenticated `gh api` и привязаны к вышеназванному
pushed SHA; локальный replay как evidence не используется.

## 4. Состояние манифеста на гейте

```text
stage                 : stage6
status                : declared на момент GATE-5; после D6 — scoped_only
theorems              : 83
proof files           : 81
ID с verified         : нет
axioms                : Classical.choice, propext, quot.sound
forbidden             : нет sorry/admit/unsafe/native
ORACLE_NON_CLAIMS     : 5
scope tokens          : 2
global excluded       : 10
WP-6 spec-local       : 9
library_sha256        : c4b4a2dd... (без изменений)
freeze-tag / toolchain: без изменений
```

## 5. Что этот record НЕ делает

- не меняет `proofs/theorem_manifest.json`, не добавляет `verified`;
- не расширяет allowed claims или non-claims;
- не применяет `D6`: D6 принят отдельным решением после этого record;
- не меняет `library_sha256`, ADR или attested Stage 5 artifact;
- не заменяет финальный completion audit;
- не объявляет Level 3;
- не утверждает проверенность Windows или три ОС;
- не переводит strict `GATE-3`/`GATE-4`/`C5` в пройденные.

## 6. Дальнейший порядок

```text
1. WP-9 / D6 — принят отдельно: `stage6` / `scoped_only`
2. Completion audit — финальный verdict по C1–C10 (следующий шаг)
3. Только после положительного verdict — формулировка
   «Level 3 реализован machine-checked kernel в заявленном объёме»
```

Manifest на гейте был `"stage6"/"declared"`; после шага 1 он стал
`"stage6"/"scoped_only"` без изменения proof-содержимого. Windows возвращается
в proof-матрицу на Level 4 по `proofs/WINDOWS_PROOF_DEFERRED.md`.

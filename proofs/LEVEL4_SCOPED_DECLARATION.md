# Level 4 — scoped declaration (явное решение владельца)

Дата: 2026-12-02.

## 1. Решение владельца

Пользователь явно задекларировал: **Level 4 достигнут** (scoped sense).
Это отдельное решение, следующее за `WP_L4_6_COMPLETION_AUDIT.md`
(verdict `COMPLETION_AUDIT_SCOPED_PASS`). Оно закрывает последний пункт
Definition of Done LEVEL4_PLAN.md и не является побочным эффектом CI.

```text
decision            : Level 4 DECLARED (scoped sense)
date                : 2026-12-02
basis               : WP_L4_6_COMPLETION_AUDIT (A1–A7, SCOPED_PASS)
final SHA           : 2214da7 (personal master synced)
manifest stage      : stage6 (без изменений)
manifest status     : scoped_only (без изменений)
theorems            : 89 (без изменений; verified IDs: 0)
proof files         : 82 (без изменений)
toolchain claims    : 84 (без изменений)
freeze-tag          : level4-scoped-declaration (новый; manifest freeze untouched)
claim scope delta   : none
GATE-5 status       : PASSED (scoped), NOT PASSED (strict)
Windows proof       : 3-ОС GREEN run 2 (46776259919); deferral SUPERSEDED фактом
Level 3 wording     : scoped (без изменений; strict остаётся вне заявления)
```

## 2. Что заявляется

Machine-checked solver library + end-to-end pipeline в заявленном объёме:
WP-L4-1 corpus (6 ядер + перепривязка), WP-L4-2 instantiation (8 семейств),
WP-L4-3 forms (whitelist, inclusion→core мост, 4 конфигурации), WP-L4-4
pipeline (4 связки, foreign-запрет, legacy-excluded), WP-L4-5 evidence
(3-ОС GREEN run 2). Проверено: manifest/docs `--check`, 3409 тестов,
60 proof-модулей, CI на 3 ОС + Tests workflow.

## 3. Границы заявления (что НЕ заявляется)

- НЕ strict Level 4: composition pipeline — checker-enforced, не Lean-теорема;
  division/power — честно per-instance; mean-value/Baumann — external hypotheses;
  legacy witness-only — не proofs; compiled kernel — без conformance proof.
- НЕ strict Level 3: conformance остаётся вне заявления (D5/D6/D7 в силе).
- НЕ новые `verified`-статусы: манифест не тронут (stage/status/ID/claims
  тождественны); freeze-tag — только декларационный указатель.
- F-04/C6 остаются `CLOSED_BY_D7`; трёхплатформенный факт — evidence, не
  пересмотр D7.

## 4. Фактическое изменение

Только настоящее решение + указатель:

```text
proofs/LEVEL4_SCOPED_DECLARATION.md   : new (настоящий документ)
LEVEL4_PLAN.md                        : DoD закрыт, цепочка и журнал обновлены
tag level4-scoped-declaration         : на SHA 2214da7
```

Ни один Lean-файл, proof digest, manifest, registry, toolchain-файл, claim,
non-claim или attested artifact не менялся.

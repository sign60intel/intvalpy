# PACKAGE_STATUS.md — статусы уровней зрелости 0–4

Дата: 2026-12-02.
Шкала: целевая модель `PACKAGE_PLANS.md §2` (четыре уровня доказанности платформы,
а не одно бинарное состояние). Ключевое различие шкалы: тесты и флаги требуют
доверия коду, который их выставляет; proof term плюс маленький независимый
проверятель переносят доверие на минимальное доверенное ядро.

## Текущие статусы

| Уровень | Название | Что означает | Статус |
|---|---|---|---|
| 0 | Тестируемый toolkit | Есть тесты и эвристические проверки | Пройден давно |
| 1 | Rigorous-oriented toolkit | Есть контракты, witness, sequential/final флаги | Достигнут |
| 2 | Proof-carrying toolkit | Каждый сертифицированный результат несёт proof object, который проверяется независимым маленьким checker'ом; доверие — только trusted base, не solver'у | Достигнут — архитектура всех работ Level 3/4 |
| 3 | Verified kernel | Арифметика и округление машино-проверены в Lean; реализация связана со спецификацией | Объявлен в **scoped sense** (манифест `stage6` / `scoped_only`, решение D6; strict conformance — вне заявления) |
| 4 | Verified solver library + pipeline | Теоремы solver'ов машино-проверены, инстанцируются на каждый вызов, проверяются в CI; trusted base минимален | Объявлен в **scoped sense** 2026-12-02 (`proofs/LEVEL4_SCOPED_DECLARATION.md`); strict — вне заявления |

## Основания по уровням 3–4

- **Level 3**: `proofs/D6_SCOPED_ONLY_RECORD.md` (stage/status `stage6`/`scoped_only`,
  freeze-tag `stage6-scoped-only-freeze`); двухплатформенное evidence D7
  (Ubuntu+macOS); completion audit `proofs/COMPLETION_AUDIT_C1_C10_FINAL.md`
  (`SCOPED_PASS`); Windows proof был отложен до финализации Level 4.
- **Level 4**: work packages WP-L4-0…WP-L4-6 закрыты completion reviews
  (`WP_L4_1_COMPLETION_REVIEW.md`, `WP_L4_2_COMPLETION_REVIEW.md`,
  `WP_L4_3_COMPLETION_REVIEW.md`, `WP_L4_4_COMPLETION_REVIEW.md`);
  evidence runs `WP_L4_5_EVIDENCE_RUN1.md` (2 GREEN + Windows RED, cache-gap)
  и `WP_L4_5_EVIDENCE_RUN2.md` (3-ОС GREEN, run 46776259919);
  completion audit `WP_L4_6_COMPLETION_AUDIT.md` (A1–A7,
  `COMPLETION_AUDIT_SCOPED_PASS`); явное решение —
  `proofs/LEVEL4_SCOPED_DECLARATION.md`; декларационный тег
  `level4-scoped-declaration`.

## Границы заявлений (что НЕ заявляется)

- НЕ strict Level 3/Level 4: strict conformance остаётся вне заявления (D5/D6/D7).
- Pipeline-композиция — checker-enforced связка Lean-backed и checker-backed
  стадий, а не Lean-теорема (registry ID нет по дизайну).
- Division/power вне полиномиального фрагмента — честно per-instance, без
  Lean-подложки; mean-value/Baumann — external hypotheses; legacy
  witness-only — не proofs; compiled kernel — без conformance proof.
- Новых `verified`-статусов нет: теорем 89, `verified` ID — 0; manifest,
  registry, toolchain не менялись декларацией.
- F-04/C6 остаются `CLOSED_BY_D7`; трёхплатформенный факт — evidence,
  не пересмотр D7.

## Связанные документы

- План и DoD: `LEVEL4_PLAN.md` (все пункты закрыты, включая явное решение).
- Манифест/спеки/docs: `proofs/theorem_manifest.json` (current),
  `doc/src/proof_specs.rst` (регенерация из живых спек, `--check` зелёный).
- CI: Proof job (3 ОС) + Tests workflow зелёные на финальном SHA.

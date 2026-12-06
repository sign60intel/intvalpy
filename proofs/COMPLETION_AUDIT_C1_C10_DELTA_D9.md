# Completion audit — delta on the new frozen boundary (D9)

Дата: 2026-12-06.
Pinned HEAD: `3df9087` (D9 commit; freeze-tag `stage6-scoped-only-freeze`
перенесён владельцем на `3df9087`).
Тип: same-harness technical + governance audit дельты `1171aa5 → 3df9087`.
Это НЕ independent review (F-05 остаётся `CLOSED_BY_D5`) и НЕ объявление
Level 3/Level 4.

## 1. Объём дельты (проверено по registry diff, §2 D9)

Добавлено 11 теорем, удалено 0 (каждая — отдельным slice с narrow audit
`AUDIT_CLEAN` и зелёным 3-ОС CI):

```text
5 WP-4 outward-rounding : exp/log/cos/sin/sqrt (slices 35–39)
1 family-hull           : kernel.family_hull_refinement_monotonicity.v1
5 solver n-step/batch   : affine/fourier_motzkin/krawczyk/oettli/preconditioning
```

Счётчики: theorems 83 → 94; proof files 81 → 87; allowed claims 78 → 89;
live checkers/claims 101 → 112; proof modules 45 → 65.
Fingerprint: `04da84aa… → 8ffc5089…` (только `lakefile.toml` с новыми roots
и `toolchain.json` с новыми claims; `mathlib_rev`, `lean-toolchain`,
`lake-manifest.json` без изменений).
Non-claim дельта: slice 40 снял `machine_checked_series_remainders` из
`excluded_claims` 8 теорем, где есть proof; `ORACLE_NON_CLAIMS` ровно 5;
`verified`-ID: 0; `stage`/`status`: `stage6`/`scoped_only` (без изменений).

## 2. A1 — manifest/docssync

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
git diff --check                : чисто
состав                          : 94 теоремы, 87 файлов, 89 claims
ID с verified                   : нет
```

## 3. A2 — тесты и CI

```text
полный unittest (installed wheel, чистый cwd) : Ran 3517 tests — OK (skipped=4)
proof-suite (65 модулей, локальный cross-check): Ran 1632 tests — OK (skipped=4)
skip-ы : только Stage 5 native-attestation (Ubuntu-only tests.yml)
Tests CI (run 47620542022, HEAD 3df9087)      : success
Proof CI (run 47620541994, HEAD 3df9087)      : success × 3 ОС
  (lake build IntvalpyKernel exit 0 в CI; локальный lake недоступен)
```

## 4. A3 — C1–C10 дельта-таблица (scoped / strict)

| ID | Статус на новой границе | Дельта с 1171aa5 |
|---|---|---|
| C1 | CLOSED / CLOSED | — |
| C2 | CLOSED / CLOSED | +6 solver/монотонность теорем, те же аксиомы |
| C3 | SCOPED_SATISFIED / PARTIAL | +5 outward-rounding; non-claim снят в 8 теоремах (slice 40) |
| C4 | SCOPED_SATISFIED / OPEN | — |
| C5 | SCOPED_SATISFIED / OPEN | WP-5 review (governance, без кода) |
| C6 | CLOSED_BY_D7 / CLOSED_BY_D8 | D8: strict закрыт на 3-ОС evidence |
| C7 | CLOSED / CLOSED | оба `--check` зелёные |
| C8 | CLOSED / CLOSED | только allowed axioms (см. A4) |
| C9 | CLOSED (WP-6 exit) / OPEN | WP-6 review (governance, без кода) |
| C10 | CLOSED_BY_D9 / CLOSED (настоящим аудитом на новой границе) | D9 freeze + настоящий verdict |

## 5. A4 — аксиомы и запреты (11 новых теорем)

```text
grep sorry|admit|unsafe|^axiom по 9 новым proof-файлам : нет совпадений
registry trusted_axioms всех 11 новых теорем            : только
  Classical.choice, propext, quot.sound
registry external_hypotheses всех 11 новых теорем       : []
```

## 6. Verdict

```text
COMPLETION_AUDIT_DELTA_PASS (новая граница 3df9087, fingerprint 8ffc5089…)
C10 scoped : CLOSED_BY_D9
C10 strict : CLOSED (настоящим аудитом на новой границе)
```

Настоящий аудит не меняет manifest, не добавляет `verified`, не расширяет
claims/non-claims, не закрывает C5/C9 strict, F-05 (держится D5), не объявляет
Level 3/Level 4. Вопрос о re-подтверждении scoped Level 3 wording на новой
границе — отдельным решением владельца.

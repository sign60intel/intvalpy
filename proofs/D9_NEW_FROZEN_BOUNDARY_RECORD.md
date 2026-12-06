# D9 — New frozen boundary (scope delta since 1171aa5)

Дата: 2026-12-06.
Статус: `ACCEPTED (EXPLICIT_USER_DECISION)` (2026-12-06).

## 1. Предлагаемое решение владельца

Принять расширенную границу как новый frozen scope:

```text
D9                    : ACCEPTED (EXPLICIT_USER_DECISION)
freeze-tag            : stage6-scoped-only-freeze 1171aa5 → новый HEAD (коммит D9)
fingerprint (sha256)  : 04da84aa… → 8ffc50899155793d46c4374e52bb286bf518f33295a4b9e90fe2f0a817ebb60d
manifest stage/status : stage6 / scoped_only (без изменений)
mathlib_rev           : без изменений (6c9a0a07…)
ORACLE_NON_CLAIMS     : ровно 5 (без изменений)
verified IDs added    : 0
claim scope delta     : +11 theorems / +11 allowed claims (ниже), 0 removed
```

`D9` — волевое governance-решение, не review и не proof. Перенос тега пушит
владелец (`git push personal <new-sha>:refs/tags/stage6-scoped-only-freeze`
после акцепта и CI).

## 2. Scope delta 1171aa5 → HEAD (проверено по registry diff)

Добавлено 11 теорем, удалено 0. Каждая добавлена отдельным slice со своим
narrow audit (`AUDIT_CLEAN`) и зелёным 3-ОС CI:

```text
kernel.exp_outward_rounding.v1            (slice 35, f7f2d24)
kernel.log_outward_rounding.v1            (slice 36, a8a5554)
kernel.cos_outward_rounding.v1            (slice 37, dbc758f)
kernel.sin_outward_rounding.v1            (slice 38, c936b76)
kernel.sqrt_outward_rounding.v1           (slice 39, 018e14c)
kernel.family_hull_refinement_monotonicity.v1  (Level-4 track)
solver.core.affine_iteration_nsteps.v1    (Level-4 track)
solver.core.fourier_motzkin_step_sound.v1     (Level-4 track)
solver.core.krawczyk_iteration_nsteps.v1  (Level-4 track)
solver.core.oettli_united_residual_batch.v1    (Level-4 track)
solver.core.preconditioning_weighted_iterate.v1 (Level-4 track)
```

Сопутствующие изменения границы (все — явными решениями, CI зелёный):

```text
slice 40 (0ecc25e)  : 'machine_checked_series_remainders' снят из excluded_claims
                      8 теорем (exp/log/cos/sin × witness + outward), где есть proof
WP-5 review (9f9daa0): C5 scoped (strict OPEN; verified_compiled_kernel excluded)
WP-6 review (5993b46): C9 scoped (strict OPEN; 2 scope-токена постоянны)
D8 (5696add)        : F-04/C6 strict CLOSED_BY_D8 (3-ОС evidence)
WP-8 re-pin (ac8baf5): input package на 5696add (review не выполнен)
```

Что НЕ изменилось: `stage`/`status`, `mathlib_rev`, `lean-toolchain`,
`lake-manifest.json` (fingerprint-дельта — только `lakefile.toml` с новыми
roots и `toolchain.json` с новыми claims), `ORACLE_NON_CLAIMS` (ровно 5),
`verified`-ID (0), `library_sha256` вне proof-пути.

## 3. Что D9 делает и НЕ делает

Делает: фиксирует новую frozen границу (тег + fingerprint + счётчики
94 теоремы / 87 proof-файлов / 89 claims / 112 live checkers-claims /
65 proof-модулей) как базу для delta-аудита и C10.

НЕ делает:
- не меняет manifest/registry/toolchain/Lean-код (governance-коммит);
- не закрывает C10 (нужен delta-аудит после freeze);
- не закрывает C5/C9 strict, не трогает non-claims сверх slice 40;
- не объявляет Level 3/Level 4;
- не перемещает тег сам — перенос и push тега выполняет владелец после CI.

## 4. Порядок после акцепта

```text
1. Настоящий коммит (D9 record, PROPOSED → ACCEPTED) + CI.
2. Push коммита владельцем; перенос freeze-tag на новый HEAD + push тега.
3. Sync stale записей (SCOPED_COMPLETION_RECORD §§4–5: 83/81/78/04da/45→новые).
4. Delta completion audit новой границы (WP-4 slices 35–40, D8 evidence).
5. Вопрос о re-подтверждении scoped Level 3 wording на новой границе.
```

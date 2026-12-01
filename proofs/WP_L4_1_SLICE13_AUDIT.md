# WP-L4-1 slice 13 — narrow audit (Rohn contract linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 3/8/11 для Rohn-ячейки.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _first_combined_elimination_step (new);
                                              _verify_rohn_fm_step_linkage (new);
                                              hook только для ORTHANT_CELL_THEOREM_CLAIM
                                              после base-верификации, gated;
                                              spec checked_facts 3 → 4
intvalpy/kernel/solver_theorem_certificates.py : builder + extra_inputs
                                              {fm_step_linkage: True};
                                              сигнатура та же
test/test_enumeration_theorem_contracts.py    : +1 факт в существующий тест;
                                              +5 linkage-тестов
doc/src/proof_specs.rst                      : перегенерация (новый факт)
proofs/WP_L4_1_SLICE13_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (88), toolchain, manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав 88/81
  не менялся).
- Generic checker для остальных 7 контрактов не тронут (ветка только
  `ORTHANT_CELL_THEOREM_CLAIM`).
- Base checker не рефакторился (переиспользован как есть); частичный replay
  зеркалит `_replay_elimination_trace` шаг-в-шаг.

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_enumeration_theorem_contracts                  : Ran 39 tests — OK (было 34)
полный unittest (installed wheel, чистый cwd)      : Ran 3291 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность перепривязки

Привязка: первый комбинированный шаг trace из base exact данных проверяется
ЗАРЕГИСТРИРОВАННЫМ checker'ом через сконструированный in-memory сертификат
(claim/spec/хеш — как у настоящего). Проверяется тем самым согласие формул
базового replay и зарегистрированного checker'а — единый источник истины
вместо двух дубликатов. Проверяется только первый комбинированный шаг: он уже
доказывает согласие формул; остальные шаги используют ту же формулу.

Gating (двойной): base принят И witness `infeasible` И есть комбинированный
шаг. Point-witness контракты и combination-free traces пропускают linkage без
ошибок и остаются валидными (тесты зелёные). Проверен и задокументирован
штатный infeasible-путь (elimination_trace witness) — linkage реально
исполняется, а не только пропускается.

НЕ сужено: `external_hypotheses` те же 2, `excluded_claims` те же 5 —
Oettli-характеризация ортанта и soundness элиминации как целого остаются
external. Сужена только одношаговая soundness (уже slice 12).
НЕ заявлены: extremal hull Рона, глобальность, полнота перечисления, LP,
preservation, conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 88 / proof files 81
toolchain claims      : 83 (без изменений в slice 13)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 106 / 106 (без изменений в slice 13)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 13 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Цикл Rohn/orthant (12–13) завершён: 88 theorem /
106 checker, сьют 3291 OK. Остались subdivision (PSS/PPS) и formal AE.
Level 4 не объявляется.

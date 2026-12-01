# WP-L4-1 slice 17 — narrow audit (Jansson contract linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 3/8/11/13/16 для
перечисления (кросс-семейная привязка Jansson → Oettli batch core).

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _verify_jansson_batch_linkage (new);
                                              hook только для CELL_ENUMERATION_THEOREM_CLAIM
                                              после base-верификации, gated;
                                              spec checked_facts 4 → 5
intvalpy/kernel/solver_theorem_certificates.py : builder + extra_inputs
                                              {cell_points_batch_linkage: True};
                                              сигнатура та же
test/test_enumeration_theorem_contracts.py    : +1 факт в существующий тест;
                                              +5 linkage-тестов
doc/src/proof_specs.rst                      : перегенерация (новый факт)
proofs/WP_L4_1_SLICE17_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (89), toolchain, manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 4.
Rohn-контракт НЕ тронут (уже привязан в slice 13).

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав 89/81
  не менялся).
- Generic checker для остальных 7 контрактов не тронут (ветка только
  `CELL_ENUMERATION_THEOREM_CLAIM`).
- Base checker не рефакторился (переиспользован как есть).

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_enumeration_theorem_contracts                  : Ran 44 tests — OK (было 39)
полный unittest (installed wheel, чистый cwd)      : Ran 3328 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность перепривязки

Привязка: feasible witness-points всех обработанных ячеек собираются из base
exact данных (система — из первой feasible ячейки; совпадение систем base уже
проверил через system_hash) и прогоняются batch-проверкой невязки. Infeasible
ячейки (trace, без точки) в batch не входят — пропуск без ошибок.

Проверено ДО кодирования на живых сертификатах: feasible-точка тестового
перечисления удовлетворяет Oettli-неравенству; infeasible-документ точки не
несёт (KeyError в зонде — ожидаемо, учтено веткой пропуска).

Gating: linkage только при принятом base; префиксы без feasible точек
пропускают без ошибок (тест зелёный). Circularity нет: checker ничего не
предполагает о characterization, он пересчитывает саму невязку и фиксирует
результат; characterization остаётся external (зафиксировано в спеке §1b).

НЕ сужено: `external_hypotheses` те же 2, `excluded_claims` те же 6 —
soundness свидетелей и покрытие паттернов остаются external.
НЕ заявлены: полнота перечисления, Jansson stop theorem, LP, preservation,
conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений в slice 17)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений в slice 17)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 17 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Цикл enumeration/Jansson закрыт связкой с
Oettli batch-ядром. Осталось семейство formal AE. Level 4 не объявляется.

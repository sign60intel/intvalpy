# WP-L4-1 slice 16 — narrow audit (subdivision contract linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 3/8/11/13 для
subdivision-контракта.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _verify_subdivision_history_linkage (new);
                                              hook только для SUBDIVISION_BOUNDS_THEOREM_CLAIM
                                              после base-верификации, gated;
                                              spec checked_facts 5 → 6
intvalpy/kernel/solver_theorem_certificates.py : builder + extra_inputs
                                              {history_nesting_linkage: True};
                                              сигнатура та же
test/test_subdivision_theorem_contracts.py    : +1 факт в существующий тест;
                                              +5 linkage-тестов
doc/src/proof_specs.rst                      : перегенерация (новый факт)
proofs/WP_L4_1_SLICE16_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (89), toolchain, manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 4.
Jansson-контракт (`checked_cell_prefix`) НЕ тронут — отдельным слайсом.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав 89/81
  не менялся).
- Generic checker для остальных 7 контрактов не тронут (ветка только
  `SUBDIVISION_BOUNDS_THEOREM_CLAIM`).
- Base checker не рефакторился (переиспользован как есть).

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_subdivision_theorem_contracts                  : Ran 21 tests — OK (было 16)
полный unittest (installed wheel, чистый cwd)      : Ran 3323 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность перепривязки

Привязка: каждая consecutive пара base history перепроверяется
зарегистрированным helper'ом как синглтон-семейства. Измерено на живых
сертификатах ДО кодирования гейта: PSS-истории точно вложены, PPS — нет
(держат slack допуска). Поэтому linkage gated по данным, а не безусловно:
все пары точно вложены → факт верифицирован; иначе — пропуск без ошибок
(допуск управляется базовым tolerance-check). Безусловное требование ломало
бы валидные PPS-контракты — измерено, отвергнуто. Факт при пропуске записан
как "режим linkage пересчитан: неприменимо".

НЕ сужено: `external_hypotheses` те же 2, `excluded_claims` те же 5 —
секвенциальная гарантия методов и reference bounds остаются external.
НЕ заявлены: оптимальность, глобальность, корректность legacy-реализации,
preservation, conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений в slice 16)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений в slice 16)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 16 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Следующие шаги: Jansson linkage (slice 17),
formal AE (18+). Level 4 не объявляется.

# WP-L4-1 slice 11 — narrow audit (Oettli contract linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 3/8 для Oettli.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _verify_oettli_batch_linkage (new);
                                              hook только для OETTLI_THEOREM_CLAIM
                                              после base-верификации, gated;
                                              spec checked_facts 3 → 4
intvalpy/kernel/solver_theorem_certificates.py : wrapper вычисляет канонический
                                              translation (Fraction-арифметика,
                                              ValueError); сигнатура та же;
                                              extra_inputs {flag: True}
test/test_enumeration_theorem_contracts.py    : +1 факт в существующий тест;
                                              +5 linkage-тестов
doc/src/proof_specs.rst                      : перегенерация (новый факт)
proofs/WP_L4_1_SLICE11_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (87), toolchain, manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав 87/81
  не менялся).
- Generic checker для остальных 7 контрактов не тронут (ветка только
  `OETTLI_THEOREM_CLAIM`).
- Base checker не рефакторился (переиспользован как есть).

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_enumeration_theorem_contracts                  : Ran 34 tests — OK (было 29)
полный unittest (installed wheel, чистый cwd)      : Ran 3271 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность перепривязки

Привязка: контракт несёт синглтон-batch `[point]` из его же base exact данных;
checker сверяет соответствие (все входы — из base, подменить отображение
нельзя) и прогоняет `oettli_batch_residual_bound`. Канонический instance
тривиален по содержанию (одна точка), реален по механизму. Многопoint-батчи
из перечисления — будущие слайсы.

Gating (найдено по ходу, зафиксировано в спеке §1b): linkage проверяется
только при принятом base. far-box/nonmember-контракт остаётся
valid-but-inconclusive без linkage-ошибок (существующий тест + новый
gating-тест зелёные). Kind-гейта нет — доказано в спеке: при принятом base
united-неравенство следует при любом kind (`tolerance == 0` enforced base'ом);
tolerance-kind holds-кейс покрыт тестом.

НЕ сужено: `external_hypotheses` те же 2, `excluded_claims` те же 3 —
Oettli-характеризация и сериализация системы остаются external.
НЕ заявлены: достаточность, построение возмущения, полнота перечисления,
LP-верификация, допуски, preservation, conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 87 / proof files 81
toolchain claims      : 82 (без изменений в slice 11)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 105 / 105 (без изменений в slice 11)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 11 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Цикл Oettli (9–11) завершён: 87 theorem /
105 checker, сьют 3271 OK. Level 4 не объявляется.

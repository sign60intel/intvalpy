# WP-L4-1 slice 18 — narrow audit (formal AE contracts linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 3/8/11/13/16/17 сразу
для обоих AE-контрактов (общий base checker).

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _verify_formal_ae_core_linkage (new);
                                              hook для ОБОИХ AE-claim'ов после
                                              base-верификации, gated;
                                              оба spec checked_facts +1
intvalpy/kernel/solver_theorem_certificates.py : оба builders + extra_inputs
                                              {formal_ae_core_linkage: True};
                                              сигнатуры те же
test/test_formal_ae_theorem_contracts.py      : +1 факт в оба существующих
                                              теста; +6 linkage-тестов
                                              (по 3 на класс)
doc/src/proof_specs.rst                      : перегенерация (два новых факта)
proofs/WP_L4_1_SLICE18_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (89), toolchain, manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав 89/81
  не менялся).
- Generic checker для остальных 6 контрактов не тронут (ветка только двух
  AE-claim'ов).
- Base checker не рефакторился (переиспользован как есть).

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_formal_ae_theorem_contracts                   : Ran 35 tests — OK (было 29)
полный unittest (installed wheel, чистый cwd)      : Ran 3334 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.
Покрытие gating: tolerance-распределение, matrix-quantifier, proper-subset,
невалидные базы — всё в зелёном сьюте без linkage-ошибок.

## 5. N5 — честность перепривязки

Привязка: оба контракта несут in-memory сертификат ядра, собранный из base
exact фактов, и прогоняют его зарегистрированным checker'ом. Сверяются две
независимые реализации классификации столбцов: inline-логика facts-builder'а
против `_formal_ae_core_column_tag` ядра (те же `classifyColumn_*_iff`
с разных сторон). Расхождение означало бы баг — checker вправе остановить
контракт; сьют (включая tolerance/matrix/proper-subset-кейсы) подтверждает
согласие.

Проверяется только отсутствие ошибок sub-проверки, а не её `claim_holds`:
флаги maximality относятся к выводу контракта, а не к пересчёту. Gating:
base принят И tolerance == 0 (ядро — строго нулевого допуска); иначе пропуск
без ошибок. Kind-гейта нет: ядро работает с характеристическими эндпоинтами
напрямую.

НЕ сужено: `external_hypotheses` (у каждого свои 2) и `excluded_claims`:
AE-характеризация, Kaucher-арифметика, теорема 11.4.2 остаются external.
НЕ заявлены: maximality, inclusion, LP/FE-корректность, preservation,
conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений в slice 18)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений в slice 18)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 18 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Цикл formal AE закрыт связкой обоих контрактов
с ядром residual columns. WP-L4-1 по плану закрыт полностью: preconditioning
(1–3), Krawczyk (4–8), Oettli (9–11), Rohn (12–13), subdivision (14–16),
Jansson (17), formal AE (18). Level 4 не объявляется.

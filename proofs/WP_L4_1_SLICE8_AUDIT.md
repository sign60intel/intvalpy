# WP-L4-1 slice 8 — narrow audit (Krawczyk contract linkage)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), аналог slice 3 для Krawczyk.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py            : _verify_krawczyk_affine_linkage (new);
                                              hook только для EXISTENCE_THEOREM_CLAIM
                                              после base-верификации, gated;
                                              spec checked_facts 3 → 4
intvalpy/kernel/solver_theorem_certificates.py : _canonical_affine_translation (new,
                                              Fraction-арифметика, ValueError);
                                              wrapper вычисляет canonical t,
                                              сигнатура та же
test/test_solver_theorem_contracts.py         : +1 факт в существующий тест;
                                              +6 linkage-тестов
doc/src/proof_specs.rst                      : перегенерация (новый факт)
proofs/WP_L4_1_SLICE8_SPEC.md                : spec (new)
```

НЕТ: Lean, registry (86), toolchain, manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, `verified`, Windows, Level 4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефакты в diff не входят.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации manifest (состав 86/81
  не менялся).
- Generic checker для остальных 7 контрактов не тронут (ветка только
  `EXISTENCE_THEOREM_CLAIM`).
- Рефакторинга base checker'а в slice 8 нет (переиспользован как есть).

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_theorem_contracts                       : Ran 33 tests — OK (было 27)
полный unittest (installed wheel, чистый cwd)      : Ran 3241 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность перепривязки

Привязка: контракт несёт канонический instance (M=0, t=m+mid(p), X=base box,
k=1), выведенный из его же base exact данных. Checker сверяет `t` с base
точным равенством (соответствие enforced) и прогоняет nesting. Канонический
instance тривиален по содержанию, реален по механизму — задокументировано
в спеке §1.

Gating (найдено по ходу slice, зафиксировано в спеке §1b): linkage
проверяется только при принятом base (`is_valid and claim_holds`, т.е. есть
строгое самовложение — гипотеза леммы). Для valid-but-inconclusive контрактов
гипотезы нет — linkage пропускается без ошибок, контракт остаётся валидным
(`test_far_box...` + новый gating-тест зелёные). Безусловное требование
отвергнуто как ломающее valid/inconclusive.

НЕ сужено: `external_hypotheses` те же 2, `excluded_claims` те же 3 —
якобиан и fixed-point theorem остаются external. НЕ заявлены: fixed-point,
скорость, enclosure, preservation, conformance, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 86 / proof files 81
toolchain claims      : 81 (без изменений в slice 8)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 104 / 104 (без изменений в slice 8)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 8 принят. Цикл preconditioning (1–3) и Krawczyk-линейка (4–5) +
аффинная линейка (6–8) завершены: 86 theorem / 104 checker, полный сьют
3241 OK. Следующие семейства WP-L4-1 (Oettli, Rohn/orthant, subdivision,
formal AE) — отдельными слайсами. Level 4 не объявляется.

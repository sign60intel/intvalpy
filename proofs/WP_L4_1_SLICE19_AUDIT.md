# WP-L4-1 slice 19 — narrow audit (WP-L4-2 hardening, part 1)

Дата: 2026-12-01.
Тип: технический replay тем же harness (не independent/human review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), первый шаг WP-L4-2.

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py : +4 строки (r==0 gate в slice-3 linkage;
                                      docstring +1 строка)
test/test_solver_theorem_contracts.py  : +6 тестов (linkage-data tamper,
                                      zero-vector, deeper-k, builder validation,
                                      zero-radius skip)
test/test_enumeration_theorem_contracts.py : +1 тест (Rohn missing base)
test/test_formal_ae_theorem_contracts.py   : +1 тест (maximality missing base)
proofs/WP_L4_1_SLICE19_SPEC.md : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, docs, status/stage,
freeze-tag/fingerprint non-claims, CI-матрицы, новых claim ID, `verified`,
Windows, Level 3/4 wording.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. `git diff --stat`: только 3 тест-файла,
  4 строки prod-кода, 2 proof-документа. Build-артефактов нет.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current; состав 89/81 не менялся (спек не менялась).
- По ходу работы пойманы и исправлены две собственные ошибки автора:
  (а) затёртый `test_applicable_witness_yields_certified_contract`
  (восстановлен) и коллизия имён тестов (переименовано в `..._via_builder`);
  (б) неверное ожидание `'Collatz bound fails'` — helper сначала проверяет
  bound на (C,v,r) (проходит), затем образ (падает): правильное
  `'k-step contraction fails'`. Обе зафиксированы здесь, а не заметены.

## 4. N4 — replay

```text
manage_theorem_manifest.py --check                 : current (exit 0)
generate_proof_specs.py --check                    : current (exit 0)
test_solver_theorem_contracts                       : Ran 39 tests — OK
test_enumeration_theorem_contracts (Rohn часть)     : зелёный в полном сьюте
test_formal_ae_theorem_contracts                    : зелёный в полном сьюте
полный unittest (installed wheel, чистый cwd)      : Ran 3342 tests — OK (skipped=4)
```

Skip-ы: те же 4 Stage 5 native-attestation. Прогон из `/tmp/opencode-clean`.

## 5. N5 — честность

(a) Закрыты все 8 missing-base позиций: было 6/8 (Rohn, Maximality
отсутствовали) → стало 8/8. Проверено чтением всех 8 классов контрактов.

(b) Linkage-data tamper-покрытие свободных входов slice 3:
подмена bounded (builder + recomputed-hash пути — второй уже был в slice 3),
нулевой вектор, глубокий k=5, валидация builder'а. Остальные linkage'и
свободных входов не имеют (всё выводится из base) — там покрыты только
flag/absence, и этого достаточно.

(c) Найден и исправлен реальный краевой дефект: `bound == 0.0` достижим
через публичный builder (точная единичная система, identity, измерено),
а linkage его отвергал, валя весь контракт (`valid: False` до gate).
Лемма требует `0 < r`, base допускает `r ≥ 0` — gate пропускает r≤0.
После gate: `valid True, holds True, errors ()` (измерено) + регрессионный
тест. Без gate это была бы ложная инвалидация валидного base.

НЕ заявлено: ничего нового. Level 3 closure-документы НЕ тронуты.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 19 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать при восстановлении. Следующие шаги WP-L4-2: legacy
witness-only инвентаризация; встраивание контрактов в живые API — отдельное
решение. Level 4 не объявляется.

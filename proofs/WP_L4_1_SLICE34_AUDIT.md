# WP-L4-1 slice 34 — narrow audit (seed additions round 2)

Дата: 2026-12-02.
Тип: технический replay + точечный добор по полному логу CI.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).

## 1. Diff под аудитом

```text
proofs/kernel/KernelMathlib.lean : +3 seed'а (BigOperators.Field,
                                     Order.Field.Basic, Log.Deriv)
proofs/theorem_manifest.json      : регенерация (хеш KernelMathlib.lean)
doc/src/proof_specs.rst           : регенерация (тот же хеш)
proofs/WP_L4_1_SLICE34_SPEC.md    : spec (new)
```

НЕТ: доказательств, утверждений, registry-ID (89 тождественны),
toolchain/rev, stage/status, Python-логики, новых тест-модулей (59),
`verified`, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (walk-скрипт в /tmp;
  логи CI в untracked `errors/` — в коммит не входят).
- Dev-venv переустановка не требовалась (Python не тронут).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` current; stage/status/89 ID/claims
  тождественны (проверено diff'ом при slice 32; здесь только хеш).
- Docs: stale → штатная регенерация, ручных правок нет.
- Closure re-walk: 1959 модулей, неразрешимых 0, пересечение — 0.

## 4. N4 — replay

```text
closure walk (вендоренный Mathlib @6c9a0a07) : 1959 / 0 / 0
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
полный unittest (installed wheel, чистый cwd) : Ran 3409 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Флейка коллекции 179/154
наблюдена снова (та же сигнатура — сразу после regen в одной цепочке);
контрольный перезапуск — 3409 OK.

## 5. N5 — честность

- Все 3 seed'а замаплены на конкретные строки ошибок run 46765582123
  (все 3 ОС; логи в `errors/`): sum_div → BigOperators/Field,
  artanh-леммы → Log/Deriv:352,357, div-positivity → Order/Field/Basic:738.
- Остальные ошибки лога классифицированы как каскады (следуют за unknown
  в тех же файлах; `numerals are data`/`missing end of character literal` —
  разобраны в slice 33). Если ubuntu покажет новые корни — slice 35.
- НЕ заявлены: зелёность CI, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 (ID тождественны)
proof files           : 82 (KernelMathlib.lean; хеш обновлён)
toolchain claims      : 84 (без изменений); mathlib rev untouched
live checkers/claims  : 107 / 107 (без изменений)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice 34 принят к push. Дальше: CI-оракул (ожидается зелень всех 3 ОС).
Level 4 не объявляется.

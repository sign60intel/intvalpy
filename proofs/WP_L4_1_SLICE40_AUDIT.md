# WP-L4-1 slice 40 — narrow audit (removal of machine_checked_series_remainders non-claim)

Дата: 2026-12-06.
Тип: шестой slice строгого пути Level 3 (WP-4, снятие общего non-claim).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `018e14c` (slice 39, sqrt outward rounding; CI run 47601218721 —
3-OS green без rerun).

## 1. Diff под аудитом

```text
intvalpy/kernel/proof_carrying.py : удалён 'machine_checked_series_remainders'
                                   из 4 _NON_CLAIMS-кортежей (exp/log/cos/sin)
proofs/theorem_registry.json      : 8 теорем — excluded_claims без токена
proofs/theorem_manifest.json     : регенерация (94 теорем, 87 файлов)
doc/generate_proof_specs.py      : без изменений (генерация из спек)
doc/src/proof_specs.rst          : регенерация
test/test_*_core.py (8 файлов)   : EXCLUDED_CLAIMS синхронизированы
proofs/WP_L4_1_SLICE40_SPEC.md   : spec (new)
proofs/WP_L4_1_SLICE40_AUDIT.md  : этот файл (new)
```

НЕТ: изменения stage/status, freeze-tag, verified-ID, toolchain rev,
Level 3/4 closure-документов, role-checker.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0.
- Python-код менялся; dev-venv обновлён копией `proof_carrying.py`.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 94, proof files 87.
- Registry: 94 теоремы; 8 теорем без `machine_checked_series_remainders`
  в `excluded_claims`; остальные (sqrt + binary64 + stage5) — без изменений.
- Toolchain: 89 allowed claims, mathlib rev untouched.
- Docs: `--check` current.
- Live checker'ов/claims: 112 / 112 (без изменений).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
полный unittest (installed wheel, чистый cwd) : Ran 3517 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Снятие ограничено 8 теоремами и одним токеном, где Mathlib series
  remainder реально используется. `transcendental_operations`,
  `global_argument_reduction`, `machine_checked_series_remainders` (sqrt,
  system-level) остаются excluded.
- Не заявляются: зелёность CI на новом коммите (pendant), Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 94
toolchain claims      : 89
live checkers/claims  : 112 / 112
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI (N/A — Lean не тронут)
```

Slice 40 принят к push. Дальше: WP-5 compiled conformance или F-04/C6/C10.
Level 3/4 не объявляется.

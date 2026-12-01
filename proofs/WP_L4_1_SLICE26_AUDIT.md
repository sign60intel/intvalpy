# WP-L4-1 slice 26 — narrow audit (inclusion → polynomial-core bridge)

Дата: 2026-12-01.
Тип: технический replay. Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Второй шаг WP-L4-3: isotonicity-привязка per-instance inclusion к
machine-checked ядру (первый шаг — slice 25, fail-closed whitelist).

## 1. Diff под аудитом

```text
intvalpy/kernel/solver_core_bridge.py : +3 функции from_inclusion (мост) + импорт
intvalpy/kernel/__init__.py            : +3 экспорта
test/test_expression_inclusion_core_bridge.py : new, 7 тестов (56-й модуль suite)
.github/workflows/proof.yml           : +1 модуль (было 55, стало 56)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/WP_L4_1_SLICE26_SPEC.md         : spec (new)
```

НЕТ: Lean, registry (89), toolchain (84), manifest, status/stage, freeze-tag,
fingerprint, `library_sha256`, новых claim ID, изменённых claim ID,
`verified`, Windows, Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет.
- Dev-venv переустановлен из исходника (`--no-deps`) только для локального
  прогона; пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest/docs `--check` current без перегенерации (состав 89/107 не менялся).
- Контракт CI — точное равенство (56 модулей, один unittest-вызов, матрица
  2 ОС, Windows deferred).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_expression_inclusion_core_bridge : Ran 7 tests — OK
test_proof_ci_workflow_contract       : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3389 tests — OK (skipped=4)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Мост читает только конверт источника (claim + envelope + proof inputs);
  флаги `inclusion_preserved`/`is_certified` источника НЕ наследуются —
  пересчёт делегирован `expression_polynomial_core_facts` (проверено кодом
  и тестом на совпадение флага с пересчётом, а не с копией).
- Division/power inclusion отвергаются мостом (`outside the proper rational
  polynomial fragment`), а не аппроксимируются; per-instance inclusion при
  этом продолжает работать как раньше (регрессии нет — полный сьют зелёный).
- Невалидный источник (испорченный envelope) → `ValueError`, не молчаливый
  пропуск. Чужой claim (form) → `ValueError`, не cross-claim promotion.
- НЕ заявлены: покрытие division/power Lean-ядром, привязка форм к theorem ID
  (следующий шаг), mean-value/Baumann, Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений)
fingerprint           : без изменений
ORACLE_NON_CLAIMS     : 5; live hyp 2; global excluded 10; WP-6 local 9
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
live checkers/claims  : 107 / 107 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 26 принят. Дальше по WP-L4-3: привязка centered/slope/bicentric форм к
theorem ID (slice 27+). Level 4 не объявляется.

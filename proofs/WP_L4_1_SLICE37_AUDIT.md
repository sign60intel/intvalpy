# WP-L4-1 slice 37 — narrow audit (cos outward rounding)

Дата: 2026-12-06.
Тип: третий slice строгого пути Level 3 (WP-4, элементарные функции).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `a8a5554` (slice 36, log outward rounding; CI run 47592325934 —
3-OS green: ubuntu/windows success, macOS green после rerun транзиентного
SIGABRT на `Binary64OutwardRounding`).

## 1. Diff под аудитом

```text
proofs/kernel/CosOutwardRounding.lean : new theorem cos_outward_rounding
proofs/lakefile.toml                  : +root kernel.CosOutwardRounding
proofs/theorem_registry.json          : +1 теорема (91 → 92)
proofs/toolchain.json                 : +1 allowed claim (86 → 87)
proofs/theorem_manifest.json          : регенерация (92 теорем, 85 файлов)
doc/generate_proof_specs.py           : +cos outward rounding section
doc/src/proof_specs.rst               : регенерация
intvalpy/kernel/proof_carrying.py     : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py           : экспорт 4 символов
test/test_cos_outward_rounding_core.py: new (20 тестов)
test/test_generated_proof_specs.py    : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
test/test_theorem_manifest.py         : EXPECTED_CLAIMS +1
test/test_trusted_base.py             : expected claims +1
.github/workflows/proof.yml           : proof matrix +1 модуль
proofs/WP_L4_1_SLICE37_SPEC.md        : spec (new)
proofs/WP_L4_1_SLICE37_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, toolchain rev, Level 3/4 closure-документов.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
  `CosOutwardRounding.lean`, spec, audit и тест — untracked, добавляются
  адресно; `errors/`, `build/`, `*.txt` не входят.
- Python-код менялся, поэтому dev-venv обновлён копией двух pure-Python
  файлов (`proof_carrying.py`, `kernel/__init__.py`); Cython-расширение не
  пересобиралось.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 92, proof files 85.
- Registry: 92 теоремы, `kernel.cos_outward_rounding.v1` с
  `external_hypotheses = []` и non-empty `excluded_claims`.
- Toolchain: 87 allowed claims, mathlib rev untouched.
- Docs: stale → штатная регенерация из чистого cwd; `--check` current.
- Новый proof-модуль добавлен в `PROOF_MODULES` и CI matrix; тест
  `test_proof_ci_workflow_contract` подтверждает совпадение.
- Live checker'ов/claims: 110 / 110 (109 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
focused unittest (6 модулей)    : Ran 178 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3472 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль даёт +20 тестов
(3451 → 3471) плюс 1 документационный (→ 3472).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы Python-checker'ом:
  альтернирующая сумма, симметричный остаток, witness-неравенства,
  `inRange`, directed-неравенства. Нет непроверяемой гипотезы
  `lo ≤ Real.cos x ≤ hi`.
- Проверено, что checker не принимает false/missing facts и non-plain wire;
  directed rounding реально сдвигает концы (тест с квантом 1/10000).
- НЕ заявлены: зелёность CI, Level 3/4, снятие non-claims.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 92
proof files           : 85 (KernelMathlib.lean + CosOutwardRounding.lean)
toolchain claims      : 87 (86 + kernel.cos_outward_rounding.v1)
live checkers/claims  : 110 / 110 (109 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice 37 принят к push. Дальше: CI-оракул на 3 ОС; при зелени — sin
outward rounding (slice 38). Level 3/4 не объявляется.

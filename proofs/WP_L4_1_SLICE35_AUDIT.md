# WP-L4-1 slice 35 — narrow audit (exp outward rounding)

Дата: 2026-12-06.
Тип: первый slice строгого пути Level 3 (WP-4, элементарные функции).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).

## 1. Diff под аудитом

```text
proofs/kernel/ExpOutwardRounding.lean : new theorem exp_outward_rounding
proofs/lakefile.toml                  : +root kernel.ExpOutwardRounding
proofs/theorem_registry.json          : +1 теорема (89 → 90)
proofs/toolchain.json                 : +1 allowed claim (84 → 85)
proofs/theorem_manifest.json          : регенерация (90 теорем, 83 файла)
doc/generate_proof_specs.py           : +exp outward rounding section
doc/src/proof_specs.rst               : регенерация
intvalpy/kernel/proof_carrying.py     : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py           : экспорт 4 символов
test/test_exp_outward_rounding_core.py: new (20 тестов)
test/test_generated_proof_specs.py    : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
test/test_theorem_manifest.py         : EXPECTED_CLAIMS +1
test/test_trusted_base.py             : expected claims +1
.github/workflows/proof.yml           : proof matrix +1 модуль
proofs/WP_L4_1_SLICE35_SPEC.md        : spec (new)
proofs/WP_L4_1_SLICE35_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, toolchain rev, Level 3/4 closure-документов.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
  `proofs/kernel/ExpOutwardRounding.lean`, spec, audit и тест — untracked,
  добавляются адресно; `errors/`, `build/`, `*.txt` не входят.
- Python-код менялся, поэтому dev-venv обновлён копией двух pure-Python
  файлов (`proof_carrying.py`, `kernel/__init__.py`); Cython-расширение не
  пересобиралось.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 90, proof files 83.
- Registry: 90 теорем, `kernel.exp_outward_rounding.v1` с
  `external_hypotheses = []` и non-empty `excluded_claims`.
- Toolchain: 85 allowed claims, mathlib rev untouched.
- Docs: stale → штатная регенерация из чистого cwd; `--check` current.
- Новый proof-модуль добавлен в `PROOF_MODULES` и CI matrix; тест
  `test_proof_ci_workflow_contract` подтверждает совпадение.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
focused unittest (7 модулей)    : Ran 200 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3430 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль даёт +20 тестов
(3409 → 3429) плюс 1 документационный (→ 3430).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы Python-checker'ом:
  частичная сумма и остаток `Real.exp_bound`, witness-неравенства,
  `inRange`, directed-неравенства. Нет непроверяемой гипотезы
  `lo ≤ Real.exp x ≤ hi`.
- Проверено, что checker не принимает false/missing facts и non-plain wire;
  directed rounding реально сдвигает концы (тест `1/36` quantum).
- НЕ заявлены: зелёность CI, Level 3/4, снятие non-claims.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 90
proof files           : 83 (KernelMathlib.lean + ExpOutwardRounding.lean)
toolchain claims      : 85 (84 + kernel.exp_outward_rounding.v1)
live checkers/claims  : 108 / 108 (107 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice 35 принят к push. Дальше: CI-оракул на 3 ОС; при зелени — log
outward rounding (slice 36). Level 3/4 не объявляется.

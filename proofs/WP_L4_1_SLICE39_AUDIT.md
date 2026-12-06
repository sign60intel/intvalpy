# WP-L4-1 slice 39 — narrow audit (sqrt outward rounding)

Дата: 2026-12-06.
Тип: пятый и последний slice directed-rounding четвёрки WP-4
(exp, log, cos, sin, sqrt) на строгом пути Level 3.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `c936b76` (slice 38, sin outward rounding; CI run 47598295341 —
3-OS green без rerun).

## 1. Diff под аудитом

```text
proofs/kernel/SqrtOutwardRounding.lean : new theorem sqrt_outward_rounding
proofs/lakefile.toml                   : +root kernel.SqrtOutwardRounding
proofs/theorem_registry.json           : +1 теорема (93 → 94)
proofs/toolchain.json                  : +1 allowed claim (88 → 89)
proofs/theorem_manifest.json           : регенерация (94 теорем, 87 файлов)
doc/generate_proof_specs.py            : +sqrt outward rounding section
doc/src/proof_specs.rst                : регенерация
intvalpy/kernel/proof_carrying.py      : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py            : экспорт 4 символов
test/test_sqrt_outward_rounding_core.py: new (20 тестов)
test/test_generated_proof_specs.py     : +документационный контракт
test/test_proof_ci_workflow_contract.py: PROOF_MODULES +1
test/test_theorem_manifest.py          : EXPECTED_CLAIMS +1
test/test_trusted_base.py              : expected claims +1
.github/workflows/proof.yml            : proof matrix +1 модуль
proofs/WP_L4_1_SLICE39_SPEC.md         : spec (new)
proofs/WP_L4_1_SLICE39_AUDIT.md        : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims, изменений stage/status,
freeze-tag, toolchain rev, Level 3/4 closure-документов.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
  `SqrtOutwardRounding.lean`, spec, audit и тест — untracked, добавляются
  адресно; `errors/`, `build/`, `*.txt` не входят.
- Python-код менялся, поэтому dev-venv обновлён копией двух pure-Python
  файлов (`proof_carrying.py`, `kernel/__init__.py`); Cython-расширение не
  пересобиралось.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 94, proof files 87.
- Registry: 94 теоремы, `kernel.sqrt_outward_rounding.v1` с
  `external_hypotheses = []` и non-empty `excluded_claims`.
- Toolchain: 89 allowed claims, mathlib rev untouched.
- Docs: stale → штатная регенерация из чистого cwd; `--check` current.
- Новый proof-модуль добавлен в `PROOF_MODULES` и CI matrix; тест
  `test_proof_ci_workflow_contract` подтверждает совпадение.
- Live checker'ов/claims: 112 / 112 (111 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
focused unittest (6 модулей)    : Ran 175 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3517 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль даёт +20 тестов
(3496 → 3516) плюс 1 документационный (→ 3517).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы Python-checker'ом:
  неотрицательность/порядок концов, квадратный bracket, `inRange`,
  directed-неравенства. Нет непроверяемой гипотезы
  `lo ≤ Real.sqrt x ≤ hi`.
- Проверено, что checker не принимает false/missing facts и non-plain wire;
  directed rounding реально сдвигает концы (квант 1/10).
- НЕ заявлены: зелёность CI, Level 3/4, снятие non-claims.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 94
proof files           : 87 (KernelMathlib.lean + SqrtOutwardRounding.lean)
toolchain claims      : 89 (88 + kernel.sqrt_outward_rounding.v1)
live checkers/claims  : 112 / 112 (111 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice 39 принят к push. Дальше: CI-оракул на 3 ОС; при зелени — отдельный
slice на снятие общих non-claims и `_RATIONAL_WITNESS_BROAD_HYPOTHESIS`,
затем WP-5. Level 3/4 не объявляется.

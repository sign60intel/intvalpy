# C3-strict slice 3 — narrow audit (sin/cos primary enclosure)

Дата: 2026-12-06.
Тип: третий slice строгого пути C3 (WP-4-расширение).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `5efa9f7` (slice 2, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosPrimaryEnclosure.lean : new (theorem + композиция)
proofs/lakefile.toml                      : +root kernel.SinCosPrimaryEnclosure
                                            (отладочный дубликат убран)
proofs/theorem_registry.json              : +1 теорема (96 → 97)
proofs/toolchain.json                     : +1 allowed claim (91 → 92)
proofs/theorem_manifest.json              : регенерация (97 теорем, 90 файлов)
doc/generate_proof_specs.py               : +section
doc/src/proof_specs.rst                   : регенерация
intvalpy/kernel/proof_carrying.py         : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py               : экспорт 4 символов
test/test_sin_cos_primary_enclosure_core.py : new (18 тестов)
test/test_generated_proof_specs.py        : +документационный контракт
test/test_proof_ci_workflow_contract.py   : PROOF_MODULES +1 (67 → 68)
test/test_theorem_manifest.py             : EXPECTED_CLAIMS +1
test/test_trusted_base.py                 : expected claims +1
.github/workflows/proof.yml               : proof matrix +1 модуль
proofs/C3_STRICT_SLICE03_SPEC.md          : spec (new)
proofs/C3_STRICT_SLICE03_AUDIT.md         : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
KernelMathlib НЕ тронут (все леммы уже в closure после slice 2).

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально (`lake build kernel.SinCosPrimaryEnclosure`,
  exit 0, см. N4).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 97, proof files 90.
- Registry: 97 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 92 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (68) == workflow.
- Live checker'ов/claims: 115 / 115 (114 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SinCosPrimaryEnclosure (локально) : exit 0, без warnings
  (if_pos/if_neg заменены на ite_eq_left/ite_eq_right — deprecated)
focused unittest (6 модулей)    : Ran 176 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3575 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +18 тестов
(3556 → 3575) плюс 1 документационный (входит в 3575).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: series-значения
  `S`/`R` — точные `Fraction`-пересчёты тех же сумм, что в Lean
  (дословно скопированы из witness-теорем); ветви `|s| ≤ 1` / `0 ≤ s`
  решаются checker'ом точно.
- In-ball ветвь — композиция принятых теорем (не перепроверка рядов);
  outer-ветвь — только `±1` (Mathlib bounds), без претензии на tightness.
- Output-range `|s| ≤ q/4` — проверка входа из slice 2 (checker-only,
  прецедент `endpoint_order`); Lean её не требует.
- НЕ заявлены: зелёность CI, tight-рамка на кольце, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 97
proof files           : 90 (SinCosPrimaryEnclosure.lean)
toolchain claims      : 92 (91 + kernel.sin_cos_primary_enclosure.v1)
live checkers/claims  : 115 / 115 (114 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС; при зелени — slice 4
(композиция 1+2+3 с outward-моделью). Level 3/4 не объявляется.

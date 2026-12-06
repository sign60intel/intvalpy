# C3-strict slice 2 — narrow audit (sin/cos symmetry reduction)

Дата: 2026-12-06.
Тип: второй slice строгого пути C3 (WP-4-расширение).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `8f9c481` (slice 1, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosSymmetryReduction.lean : new (symmDelta, theorem)
proofs/kernel/KernelMathlib.lean            : +import Trigonometric.Bounds
proofs/lakefile.toml                        : +root kernel.SinCosSymmetryReduction
proofs/theorem_registry.json                : +1 теорема (95 → 96)
proofs/toolchain.json                       : +1 allowed claim (90 → 91)
proofs/theorem_manifest.json                : регенерация (96 теорем, 89 файлов)
doc/generate_proof_specs.py                 : +section
doc/src/proof_specs.rst                     : регенерация
intvalpy/kernel/proof_carrying.py           : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py                 : экспорт 4 символов
test/test_sin_cos_symmetry_reduction_core.py: new (21 тест)
test/test_generated_proof_specs.py          : +документационный контракт
test/test_proof_ci_workflow_contract.py     : PROOF_MODULES +1 (66 → 67)
test/test_theorem_manifest.py               : EXPECTED_CLAIMS +1
test/test_trusted_base.py                   : expected claims +1
.github/workflows/proof.yml                 : proof matrix +1 модуль
proofs/C3_STRICT_SLICE02_SPEC.md            : spec (new)
proofs/C3_STRICT_SLICE02_AUDIT.md           : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально (`lake env lean`, exit 0, см. N4).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 96, proof files 89.
- Registry: 96 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 91 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (67) == workflow.
- Live checker'ов/claims: 114 / 114 (113 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake env lean SinCosSymmetryReduction : exit 0 (локально, pinned toolchain)
focused unittest (6 модулей)    : Ran 175 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3556 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +20 тестов
(3536 → 3556) плюс 1 документационный (входит в 3556).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: period-bounds против
  фиксированных d20-литералов, case ∈ {0,1,2}, case-уравнение, per-case
  quality, output-range `|s| ≤ q/4`.
- Знаки (`+1/+1`, `+1/−1`, `−1/−1`) определяются ветвью `k`; знаки и `s`
  пересчитываются checker'ом, а не доверяются.
- Ошибки `ds`/`dc` — экзистенциальные с явной рамкой `10^-20`; Lean
  доказывает их существование через Липшиц + точные симметрии.
- Ключевой отладочный факт: `simp` на голе реструктурирует `Exists`
  (превращает в `And`), поэтому `if`-ветви чистятся только на гипотезах,
  а гол фиксируется через `show`. Проверено локальным элаборатором.
- НЕ заявлены: зелёность CI, enclosure на `s`, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 96
proof files           : 89 (KernelMathlib.lean + SinCosSymmetryReduction.lean)
toolchain claims      : 91 (90 + kernel.sin_cos_symmetry_reduction.v1)
live checkers/claims  : 114 / 114 (113 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake env lean exit 0; полный lake build — CI-оракул)
```

Slice принят к push (KernelMathlib-расширение Bounds — CI-риск для
Windows-кеша). Дальше: CI-оракул на 3 ОС; при зелени — slice 3
(монотонный enclosure). Level 3/4 не объявляется.

# C3-strict slice 4 — narrow audit (full sin/cos outward enclosure)

Дата: 2026-12-06.
Тип: четвёртый slice строгого пути C3 (WP-4-расширение).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `047091d` (slice 3, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosFullOutwardEnclosure.lean : new (theorem + композиция)
proofs/lakefile.toml                      : +root kernel.SinCosFullOutwardEnclosure
proofs/theorem_registry.json              : +1 теорема (97 → 98)
proofs/toolchain.json                     : +1 allowed claim (92 → 93)
proofs/theorem_manifest.json              : регенерация (98 теорем, 91 файл)
doc/generate_proof_specs.py               : +section
doc/src/proof_specs.rst                   : регенерация
intvalpy/kernel/proof_carrying.py         : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py               : экспорт 4 символов
test/test_sin_cos_full_outward_enclosure_core.py : new (21 тест)
test/test_generated_proof_specs.py        : +документационный контракт
test/test_proof_ci_workflow_contract.py   : PROOF_MODULES +1 (68 → 69)
test/test_theorem_manifest.py             : EXPECTED_CLAIMS +1
test/test_trusted_base.py                 : expected claims +1
.github/workflows/proof.yml               : proof matrix +1 модуль
proofs/C3_STRICT_SLICE04_SPEC.md          : spec (new)
proofs/C3_STRICT_SLICE04_AUDIT.md         : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
KernelMathlib НЕ тронут (все леммы уже в closure после slices 1–3).

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально (`lake build kernel.SinCosFullOutwardEnclosure`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 98, proof files 91.
- Registry: 98 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 93 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (69) == workflow.
- Live checker'ов/claims: 116 / 116 (115 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SinCosFullOutwardEnclosure (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 161 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3597 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +21 тест
(3575 → 3596) плюс 1 документационный (входит в 3597).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: series-значения
  `S/R/C/Rc/NC/NRc` — точные `Fraction`-пересчёты тех же сумм, что в Lean
  (дословно скопированы из witness-теорем); `E`, `r = x − n·q`,
  `|r| ≤ q/2`, `s`, `symm_qual`, `inRange` решаются checker'ом точно.
- Исправлен знак нижних концов sign-flipped ветвей: черновик использовал
  `−(S−R)` вместо `−(S+R)`; контрпример `order=1, s=1/2, k=2, n=0`
  (`−S+R ≈ −0.4792` против истинного `−S−R ≈ −0.5208`) показал ложность
  черновика. Верхние концы уже были корректны; доказательство подтверждает
  исправленную постановку.
- Outer-ветвь — только `±1` (Mathlib bounds), без претензии на tightness.
- НЕ заявлены: зелёность CI, tight-рамка на кольце, Level 3/4,
  compiled/IEEE-754/libm/fenv поведение.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 98
proof files           : 91 (SinCosFullOutwardEnclosure.lean)
toolchain claims      : 93 (92 + kernel.sin_cos_full_outward_enclosure.v1)
live checkers/claims  : 116 / 116 (115 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС; при зелени — следующий
slice (tight-рамка на кольце или перенос outward-композиции на exp/log).
Level 3/4 не объявляется.

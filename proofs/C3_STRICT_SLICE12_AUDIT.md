# C3-strict slice 12 — narrow audit (q-independent monotone ring)

Дата: 2026-12-08.
Тип: двенадцатый slice строгого пути C3 (q-независимое кольцо).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `62c20fd` (slice 11, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosMonotoneRingQ.lean : new (wrapper над slice 5)
proofs/lakefile.toml                    : +root kernel.SinCosMonotoneRingQ
proofs/theorem_registry.json            : +1 теорема (120 → 121)
proofs/toolchain.json                   : +1 allowed claim (115 → 116)
proofs/theorem_manifest.json            : регенерация (121 теорема, 114 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_sin_cos_monotone_ring_q_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (91 → 92)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE12_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE12_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slice 5 (`SinCosMonotoneRing.lean`) не тронут. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.SinCosMonotoneRingQ`, exit 0, 4609 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу: дословное копирование witness-гипотез slice 5 дало лишний
  парен в cos-остатке (`: ℚ))` вместо `: ℚ)`); найден программным
  диффом против оригинала, исправлен; сборка после фикса — с первой
  попытки.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 121, proof files 114.
- Registry: 121 теорема, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов, порядок =
  spec, проверено программно).
- Toolchain: 116 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (92) == workflow.
- Live checker'ов/claims: 139 / 139 (138 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SinCosMonotoneRingQ (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 181 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4044 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 18 тестов
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `p ≤ piHalfLo`
  (против литерала `twoPiLo/4`), `1 ≤ |s| ≤ p`, series/endpoint —
  точные `Fraction`-пересчёты; `p` — вход, а не доверяемая константа.
- Нового аналитического содержания нет (честно): транзитивность
  `|s| ≤ p ≤ piHalfLo` + принятый slice 5. Ценность — снятие
  захардкоженной константы из контракта (документированный кандидат
  slice 6).
- Автоматический выбор `p` — вне slice (`bound_within_ring` проверяет,
  а не выбирает).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 121
proof files           : 114 (SinCosMonotoneRingQ.lean)
toolchain claims      : 116 (115 + kernel.sin_cos_monotone_ring_q.v1)
live checkers/claims  : 139 / 139 (138 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

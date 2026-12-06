# C3-strict slice 5 — narrow audit (tight monotone ring)

Дата: 2026-12-06.
Тип: пятый slice строгого пути C3 (WP-4-расширение).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `4a9d439` (slice 4, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosMonotoneRing.lean    : new (piHalfLo + ring theorem)
proofs/lakefile.toml                     : +root kernel.SinCosMonotoneRing
proofs/theorem_registry.json             : +1 теорема (98 → 99)
proofs/toolchain.json                    : +1 allowed claim (93 → 94)
proofs/theorem_manifest.json             : регенерация (99 теорем, 92 файла)
doc/generate_proof_specs.py              : +section
doc/src/proof_specs.rst                  : регенерация
intvalpy/kernel/proof_carrying.py        : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py              : экспорт 4 символов
test/test_sin_cos_monotone_ring_core.py  : new (16 тестов)
test/test_generated_proof_specs.py       : +документационный контракт
test/test_proof_ci_workflow_contract.py  : PROOF_MODULES +1 (69 → 70)
test/test_theorem_manifest.py            : EXPECTED_CLAIMS +1
test/test_trusted_base.py                : expected claims +1
.github/workflows/proof.yml              : proof matrix +1 модуль
proofs/C3_STRICT_SLICE05_SPEC.md         : spec (new)
proofs/C3_STRICT_SLICE05_AUDIT.md        : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
KernelMathlib НЕ тронут (все леммы уже в closure).

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально (`lake build kernel.SinCosMonotoneRing`,
  exit 0, 4607 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 99, proof files 92.
- Registry: 99 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 94 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (70) == workflow.
- Live checker'ов/claims: 117 / 117 (116 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SinCosMonotoneRing (локально) : exit 0 (4607 jobs)
focused unittest (5 модулей)    : Ran 157 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3614 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +16 тестов
(3597 → 3613) плюс 1 документационный (входит в 3614).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: ring range
  `1 ≤ |s| ≤ piHalfLo`, серии `S(1)/R(1)/C(1)/Rc(1)` — точные
  `Fraction`-пересчёты тех же сумм, что в Lean; witness-границы при `1`
  дословно совпадают с принятыми `sin/cos_rational_witness_enclosure`.
- `piHalfLo = twoPiLo / 4` — рациональная константа; `piHalfLo ≤ π/2`
  доказана из `twoPiLo_le_two_pi`, без новых digits of π.
- Ring-ветвь — монотонность + принятые witness-теоремы; грубый `±1`
  больше не используется на `1 < |s| ≤ piHalfLo`.
- Slice даёт только ring-lemma; композиция в full outward enclosure —
  отдельный следующий slice (не заявлена).
- НЕ заявлены: зелёность CI, Level 3/4, compiled/IEEE-754/libm/fenv.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 99
proof files           : 92 (SinCosMonotoneRing.lean)
toolchain claims      : 94 (93 + kernel.sin_cos_monotone_ring.v1)
live checkers/claims  : 117 / 117 (116 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 3df9087 (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС; при зелени — slice 6
(композиция ring-lemma в full outward enclosure). Level 3/4 не
объявляется.

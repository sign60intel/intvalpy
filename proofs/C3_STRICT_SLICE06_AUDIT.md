# C3-strict slice 6 — narrow audit (tight full outward enclosure)

Дата: 2026-12-07.
Тип: шестой slice строгого пути C3 (WP-4-расширение).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `b63a21e` (slice 5, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosTightFullOutwardEnclosure.lean : new (theorem + композиция)
proofs/lakefile.toml                     : +root kernel.SinCosTightFullOutwardEnclosure
proofs/theorem_registry.json             : +1 теорема (99 → 100)
proofs/toolchain.json                    : +1 allowed claim (94 → 95)
proofs/theorem_manifest.json             : регенерация (100 теорем, 93 файла)
doc/generate_proof_specs.py              : +section
doc/src/proof_specs.rst                  : регенерация
intvalpy/kernel/proof_carrying.py        : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py              : экспорт 4 символов
test/test_sin_cos_tight_full_outward_enclosure_core.py : new (18 тестов)
test/test_generated_proof_specs.py       : +документационный контракт
test/test_proof_ci_workflow_contract.py  : PROOF_MODULES +1 (70 → 71)
test/test_theorem_manifest.py            : EXPECTED_CLAIMS +1
test/test_trusted_base.py                : expected claims +1
.github/workflows/proof.yml              : proof matrix +1 модуль
proofs/C3_STRICT_SLICE06_SPEC.md         : spec (new)
proofs/C3_STRICT_SLICE06_AUDIT.md        : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Сlice 4 claim не тронут (остаётся с грубым `±1`); новый claim —
отдельная tight-версия. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.SinCosTightFullOutwardEnclosure`, exit 0, 4613 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 100, proof files 93.
- Registry: 100 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов).
- Toolchain: 95 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (71) == workflow.
- Live checker'ов/claims: 118 / 118 (117 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SinCosTightFullOutwardEnclosure (локально) : exit 0 (4613 jobs)
focused unittest (5 модулей)    : Ran 160 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3633 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +18 тестов
(3614 → 3632) плюс 1 документационный (входит в 3633).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `q = twoPiLo`,
  `r = x − n·q`, `|r| ≤ q/2`, `s`, `symm_qual`, endpoint-1 series
  `S(1)/R(1)/C(1)/Rc(1)`, in-ball series, `E`, `inRange` — точные
  `Fraction`-пересчёты.
- Outer-ветвь использует tight ring `[sin1_lo, 1]` / `[0, cos1_hi]`
  со знаком симметрии; грубый `±1` больше не применяется на
  `1 < |s| ≤ piHalfLo`. Проверка checker'ом: `sin_lo = 0` на
  `case0_outer` принимается (в slice 4 coarse frame его отверг бы).
- `q = twoPiLo` — рациональная нижняя d20-граница `2π`; `q ≤ 2π`,
  поэтому `|s| ≤ q/4 = piHalfLo ≤ π/2` (монотонность применима).
- Slice 4 claim не тронут; tight-версия — отдельный claim.
- НЕ заявлены: зелёность CI, Level 3/4, compiled/IEEE-754/libm/fenv.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 100
proof files           : 93 (SinCosTightFullOutwardEnclosure.lean)
toolchain claims      : 95 (94 + kernel.sin_cos_tight_full_outward_enclosure.v1)
live checkers/claims  : 118 / 118 (117 + 1)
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
кандидат (exp/log tight-композиция или q-независимая tight-версия).
Level 3/4 не объявляется.

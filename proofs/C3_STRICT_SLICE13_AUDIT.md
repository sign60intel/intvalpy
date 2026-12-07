# C3-strict slice 13 — narrow audit (q-independent tight full enclosure)

Дата: 2026-12-08.
Тип: тринадцатый slice строгого пути C3 (q-независимый tight-full).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `b115925` (slice 12, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/SinCosTightFullOutwardEnclosureQ.lean : new (трансформация slice 6)
proofs/lakefile.toml                    : +root kernel.SinCosTightFullOutwardEnclosureQ
proofs/theorem_registry.json            : +1 теорема (121 → 122)
proofs/toolchain.json                   : +1 allowed claim (116 → 117)
proofs/theorem_manifest.json            : регенерация (122 теоремы, 115 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_sin_cos_tight_full_outward_enclosure_q_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (92 → 93)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C3_STRICT_SLICE13_SPEC.md        : spec (new)
proofs/C3_STRICT_SLICE13_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (7 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slice 6 (`SinCosTightFullOutwardEnclosure.lean`) не тронут.
KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.SinCosTightFullOutwardEnclosureQ`, exit 0,
  4615 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу: файл получен копией slice 6 (329 строк) + 6 точечных правок
  скриптом с assert'ами на единственность каждого шаблона; сборка —
  с первой попытки, без новых cast-проблем (все `exact_mod_cast`
  уже закрыты в оригинале; `rw [if_pos/if_neg]` не используется —
  файл изначально на `ite_eq_left/ite_eq_right`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 122, proof files 115.
- Registry: 122 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (7 токенов, порядок =
  spec, проверено программно).
- Toolchain: 117 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (93) == workflow.
- Live checker'ов/claims: 140 / 140 (139 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build SinCosTightFullOutwardEnclosureQ (локально) : exit 0 (4615 jobs)
focused unittest (5 модулей)    : Ran 184 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4065 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 20 тестов
(18 + 2 новых bound-теста) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `twoPiLo ≤ q`,
  `q ≤ twoPiHi`, `p ≤ piHalfLo`, `q/4 ≤ p`, stripping/symmetry/
  endpoint/inRange — точные `Fraction`-пересчёты; `p`/`q` — входы.
- **Покрытие не расширено (зафиксировано честно)**: из `twoPiLo ≤ q`,
  `q/4 ≤ p`, `p ≤ twoPiLo/4` следует `q ≤ twoPiLo`, т.е. `q = twoPiLo`
  и `p = piHalfLo`. Эффективное множество сертификатов совпадает со
  slice 6. Ценность slice — структурная: (а) контракт выражает три
  односторонние границы вместо равенства литералу, каждая проверяется
  отдельно (отрицательные тесты на каждую); (б) Lean доказывает, что
  slices 1–2 используют только широкий диапазон, а сторона
  `q ≤ twoPiLo` обслуживает исключительно кольцо (через `p`);
  (в) будущая смена литерала затронет только checker, не Lean-доказательство.
- Endpoint-пересчёты Python побайтово совпадают со slice 6
  (трансформация скриптом, не ручной рерайт).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 122
proof files           : 115 (SinCosTightFullOutwardEnclosureQ.lean)
toolchain claims      : 117 (116 + kernel.sin_cos_tight_full_outward_enclosure_q.v1)
live checkers/claims  : 140 / 140 (139 + 1)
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

# C4-strict slice 17 — narrow audit (automatic binade selection, multiplication)

Дата: 2026-12-08.
Тип: семнадцатый slice строгого пути C4 (automatic binade selection,
positive-product multiplication).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `4f4b069` (C4-strict slice 16, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeSelectionMultiplication.lean : new (трансформация slice 15)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeSelectionMultiplication
proofs/theorem_registry.json            : +1 теорема (123 → 124)
proofs/toolchain.json                   : +1 allowed claim (118 → 119)
proofs/theorem_manifest.json            : регенерация (124 теоремы, 117 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_selection_multiplication_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (94 → 95)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE17_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE17_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 3c1–3c4/3d/3e и 1–16 не тронуты. KernelMathlib НЕ тронут.

Non-claims slice 17 (39 токенов) = побайтово те же что slices 15–16;
`automatic_binade_selection` остаётся снятым как покрытый enclosure,
`cross_binade_renormalization` остаётся снятым. Порядок = spec,
проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64AutomaticBinadeSelectionMultiplication`,
  exit 0, 4605 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 124, proof files 117.
- Registry: 124 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 119 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (95) == workflow.
- Live checker'ов/claims: 142 / 142 (141 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeSelectionMultiplication (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 184 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4103 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 18 тестов
(4084 → 4102 в ядре) плюс 1 документационный (итого 4103).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  бит-паттерны обоих операндов (mantissas `< 2^52`), декоды,
  точное положительное произведение, `scaled_nonneg`/`scaled_le`
  (рациональные `Fraction`-пересчёты), контейнеры floor/ceil, оба
  неравенства. Нулевое/отрицательное произведение даёт `scaled` вне
  `[0, 2^52-1]` → reject; крошечные произведения (`< 2^-1021`) не
  покрываются ни одним `F ≥ 1` → reject как недоказанные (не заявляются).
- Алгебра: прямой вызов принятого 3b на произведении декодов; F
  выводится из `down_bits[0]` и проверяется на согласованность с
  `up_bits[0]` и корректность бинады (scaled range). Автоматическая
  *политика* выбора F остаётся non-claim.
- По ходу: тест создан трансформацией slice-16 скриптом с assert'ами
  на каждое вхождение; CASES подняты в средние бинады осознанно (см.
  SPEC §2, порог `2^-1021`); ручных правок после генерации не
  потребовалось — 18/18 OK с первого прогона.
- GATE-3 strict остаётся `BLOCKER`: автоматическая политика выбора F,
  division с автоматическим F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 124
proof files           : 117 (Binary64AutomaticBinadeSelectionMultiplication.lean)
toolchain claims      : 119 (118 + kernel.binary64_automatic_binade_selection_multiplication.v1)
live checkers/claims  : 142 / 142 (141 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
GATE-3 strict         : BLOCKER (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

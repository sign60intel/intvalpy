# C4-strict slice 18 — narrow audit (automatic binade selection, division)

Дата: 2026-12-08.
Тип: восемнадцатый slice строгого пути C4 (automatic binade selection,
positive-quotient division). Закрывает семейство auto-F для всех операций.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `16aa034` (C4-strict slice 17, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeSelectionDivision.lean : new (трансформация slice 15)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeSelectionDivision
proofs/theorem_registry.json            : +1 теорема (124 → 125)
proofs/toolchain.json                   : +1 allowed claim (119 → 120)
proofs/theorem_manifest.json            : регенерация (125 теорем, 118 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_selection_division_core.py : new (18 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (95 → 96)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE18_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE18_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39 сохранены),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 3c1–3c4/3d/3e и 1–17 не тронуты. KernelMathlib НЕ тронут.

Non-claims slice 18 (39 токенов) = побайтово те же что slices 15–17;
`automatic_binade_selection` остаётся снятым как покрытый enclosure,
`cross_binade_renormalization` остаётся снятым. Порядок = spec,
проверено программно.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64AutomaticBinadeSelectionDivision`,
  exit 0, 4605 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 125, proof files 118.
- Registry: 125 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec).
- Toolchain: 120 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (96) == workflow.
- Live checker'ов/claims: 143 / 143 (142 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeSelectionDivision (локально) : exit 0 (4605 jobs)
focused unittest (5 модулей)    : Ran 185 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4122 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 18 тестов
(4103 → 4121 в ядре) плюс 1 документационный (итого 4122).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  бит-паттерны обоих операндов (mantissas `< 2^52`), декоды,
  точное положительное частное, `scaled_nonneg`/`scaled_le`
  (рациональные `Fraction`-пересчёты), контейнеры floor/ceil, оба
  неравенства. Нулевое/отрицательное частное даёт `scaled` вне
  `[0, 2^52-1]` → reject; крошечные частные (`< 2^-1021`) не покрываются
  ни одним `F ≥ 1` → reject как недоказанные (не заявляются).
  Делитель — всегда positive normal (`1 ≤ E2 ≤ 2044`), деления на ноль
  нет по построению.
- Алгебра: прямой вызов принятого 3b на частном декодов; F выводится из
  `down_bits[0]` и проверяется на согласованность с `up_bits[0]` и
  корректность бинады (scaled range). Автоматическая *политика* выбора
  F остаётся non-claim.
- По ходу: Python-блок и тест созданы трансформацией slice-17 скриптами
  с assert'ами (`block.count(' * ') == 1` для единственного арифметического
  отличия; в тесте одна избыточная замена удалена как уже покрытая
  общей); ручных правок после генерации не потребовалось — 18/18 OK
  с первого прогона.
- GATE-3 strict остаётся `BLOCKER`: автоматическая политика выбора F,
  связь с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 125
proof files           : 118 (Binary64AutomaticBinadeSelectionDivision.lean)
toolchain claims      : 120 (119 + kernel.binary64_automatic_binade_selection_division.v1)
live checkers/claims  : 143 / 143 (142 + 1)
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

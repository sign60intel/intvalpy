# C4-strict slice 28 — narrow audit (reversed nonpositive addition)

Дата: 2026-12-08.
Тип: двадцать восьмой slice строгого пути C4 (reversed orientation,
nonpositive sum). Зеркало slice 27. Завершает nonpositive mixed-sign
суммы обеих ориентаций.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `14fbd25` (C4-strict slice 27, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignAdditionReversedNonpositive.lean : new (мост slice 27, знаки/пара переставлены; ядро slice 12)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignAdditionReversedNonpositive
proofs/theorem_registry.json            : +1 теорема (134 → 135)
proofs/toolchain.json                   : +1 allowed claim (129 → 130)
proofs/theorem_manifest.json            : регенерация (135 теорем, 128 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (105 → 106)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE28_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE28_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19–27), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–27
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignAdditionReversedNonpositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 27 скриптом с assert'ом
  уникальности каждой подстановки (знаки, CASES, zero-тест, мутации,
  non-integer блок); остаток проверен grep'ом.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 135, proof files 128.
- Registry: 135 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 130 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (106) == workflow.
- Live checker'ов/claims: 153 / 153 (152 + 1).
- `conclusion`-токен
  `exact_cross_binade_reversed_mixed_sign_nonpositive_sum_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignAdditionReversedNonpositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 197 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4325 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 20 тестов
(19 зеркальных + zero-boundary) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = false` через positive shape,
  `right.sign = true` через negative shape, контейнеры — negative
  shape), бит-паттерны, декоды, точная неположительная сумма,
  `scaled_nonneg`/`scaled_le` для разности `mR − mL` (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
- Ядро вызвано на переставленной паре `(rightPos, leftPos)` с (E2, E1) —
  проверено чтением Lean-файла; порядок соответствует `mR − mL`.
- Нулевой кейс исключён механически: `test_zero_sum_is_rejected`
  (`sum_nonpositive is True`, но `scaled_nonneg is False` → reject);
  ноль остаётся доменом slice 6.
- Тесты 20/20 с первого запуска (все assert'ы генерации прошли сразу —
  уроки slice 27 про проверку подстановок применены заранее).
- GATE-3 strict остаётся `BLOCKER`: automatic policy F, связь с
  реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 135
proof files           : 128 (Binary64CrossBinadeMixedSignAdditionReversedNonpositive.lean)
toolchain claims      : 130 (129 + kernel.binary64_cross_binade_mixed_sign_addition_reversed_nonpositive.v1)
live checkers/claims  : 153 / 153 (152 + 1)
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

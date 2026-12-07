# C4-strict slice 22 — narrow audit (cross-binade mixed-sign division negative)

Дата: 2026-12-08.
Тип: двадцать второй slice строгого пути C4 (cross-binade mixed-sign,
negative quotient). Симметрия slice 21. Завершает mixed-sign семейство
для четырёх операций (19: add, 20: sub, 21: mul, 22: div).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `b2b01b4` (C4-strict slice 21, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignDivisionNegative.lean : new (мост slice 21 + ядро slice 14)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignDivisionNegative
proofs/theorem_registry.json            : +1 теорема (128 → 129)
proofs/toolchain.json                   : +1 allowed claim (123 → 124)
proofs/theorem_manifest.json            : регенерация (129 теорем, 122 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_division_negative_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (99 → 100)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE22_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE22_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19/20/21), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–21
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignDivisionNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 129, proof files 122.
- Registry: 129 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 124 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (100) == workflow.
- Live checker'ов/claims: 147 / 147 (146 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignDivisionNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 190 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4202 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
19 тестов плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = true` через negative shape,
  `right.sign = false` через positive shape, контейнеры — negative
  shape), бит-паттерны, декоды, точное отрицательное частное,
  `scaled_nonneg`/`scaled_le` для magnitude-частного (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
- Делитель ненулевой структурно: правая магнитуда — positive normal
  decode (`> 0` всегда); отдельной гипотезы не нужно — как в slice 14.
- Отрицательность структурна: `−(mL/mR) < 0` при любых валидных входах.
- Мост slice-19/20/21 подтверждён в четвёртый раз: `exact henc` через
  proof irrelevance без `rw` по магнитудам; сборка с первой попытки;
  `ring` закрывает `(-mL)/mR = -(mL/mR)` (деление на атом).
- По ходу тестов: базовый кейс `(520,521,0,0)` даёт частное ровно `-1/2`
  (и оба контейнера `-1/2` при `scaled = 0`), поэтому подмена `-1/2` была
  no-op — поймано 3 падениями; исправлено подменой на `-1/3` с
  комментарием в тесте. После фикса — 19/19.
- `test_positive_container_sign_is_rejected` фиксирует границу
  явно: позитивные контейнеры не могут enclose отрицательное частное.
- GATE-3 strict остаётся `BLOCKER`: обратная ориентация mul/div,
  nonpositive суммы, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 129
proof files           : 122 (Binary64CrossBinadeMixedSignDivisionNegative.lean)
toolchain claims      : 124 (123 + kernel.binary64_cross_binade_mixed_sign_division_negative.v1)
live checkers/claims  : 147 / 147 (146 + 1)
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

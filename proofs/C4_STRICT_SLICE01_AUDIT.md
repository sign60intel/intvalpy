# C4-strict slice 1 — narrow audit (negative-normal addition)

Дата: 2026-12-08.
Тип: первый slice строгого пути C4 (negative operands).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `652294f` (slice 9, LEAN_VERDICT_GREEN).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64NegativeNormalAddition.lean : new (decodeSigned + theorem)
proofs/lakefile.toml                    : +root kernel.Binary64NegativeNormalAddition
proofs/theorem_registry.json            : +1 теорема (103 → 104)
proofs/toolchain.json                   : +1 allowed claim (98 → 99)
proofs/theorem_manifest.json            : регенерация (104 теоремы, 97 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_negative_normal_addition_core.py : new (19 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (74 → 75)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE01_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE01_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (31 excluded, 4 новых
negative-токена добавлены, ни один не снят), изменений stage/status,
freeze-tag, Level 3/4 closure-документов. Slices 3c1–3c4/3d/3e не
тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64NegativeNormalAddition`, exit 0,
  4607 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу slice: прямой вызов теоремы 3c1 отвергнут (её гипотезы
  `sign = false` невыполнимы на negative входах); итог — прямой вызов
  accepted 3b + `eup`/`edn`. `simp` для decode-лемм потребовал раскрытия
  `decodePositiveNormal` (игнорирует `sign`).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 104, proof files 97.
- Registry: 104 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (31 токен = список 3c1 +
  4 negative-токена; порядок синхронизирован со spec программно).
- Toolchain: 99 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (75) == workflow.
- Live checker'ов/claims: 122 / 122 (121 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64NegativeNormalAddition (локально) : exit 0 (4607 jobs)
focused unittest (5 модулей)    : Ran 165 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3715 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: +19 тестов
(3695 → 3714) плюс 1 документационный (входит в 3715).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, знаковые
  bit-контейнеры (`sign = true`), magnitude-декоды, сумма, scaled
  average/range, swapped контейнеры, оба неравенства — точные
  `Fraction`/bool-пересчёты; `sign=False` входы отвергаются
  (`_binary64_negative_bits_shape` требует `True`).
- Симметрия знака: точная сумма негативов = негированная сумма модулей;
  outward-контейнеры — sign-флипнутые positive (down/up swapped);
  тест `test_negation_symmetry_swaps_the_containers` фиксирует swap
  (`down=ceil`), тест `test_wrong_output_bits_are_rejected` отвергает
  unswapped контейнеры.
- GATE-3 strict остаётся `BLOCKER`: slice покрывает только
  negative-negative addition в одном бинаде; negative sub/mul/div,
  mixed-sign, cross-binade и связь с реальным `double` (WP-5) — открыты.
  Ни один excluded-claim не снят.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 104
proof files           : 97 (Binary64NegativeNormalAddition.lean)
toolchain claims      : 99 (98 + kernel.binary64_negative_normal_addition.v1)
live checkers/claims  : 122 / 122 (121 + 1)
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

Slice принят к push. GATE-3 strict НЕ пройден этим slice. Дальше:
CI-оракул на 3 ОС; затем C4-strict slice 2 (negative sub или mul).
Level 3/4 не объявляется.

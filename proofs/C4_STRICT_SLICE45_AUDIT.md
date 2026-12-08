# C4-strict slice 45 — narrow audit (automatic-binade mixed-sign subtraction, negative)

Дата: 2026-12-09.
Тип: пятый slice семейства auto-binade для mixed-sign, первый для
вычитания (derived-F, non-reversed ориентация, отрицательная разность,
sign-flipped order-swapped контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `688e2dd` (slice 44, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeMixedSignSubtractionNegative.lean : new (зеркало сл. 20; сл.-10 ядро)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeMixedSignSubtractionNegative
proofs/theorem_registry.json            : +1 теорема (151 → 152)
proofs/toolchain.json                   : +1 allowed claim (146 → 147)
proofs/theorem_manifest.json            : регенерация (152 теоремы, 145 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_mixed_sign_subtraction_negative_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (122 → 123)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE45_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE45_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–44 не тронуты. KernelMathlib НЕ тронут. Баг docstring'а
сл.-20 чекера НЕ правится (вне scope'а; сл.-45 docstring корректен).

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 20 с узким scope
  [slice20, slice21) + guard-ассёртами неизменности границ; вставка —
  только новый блок (334+/0-).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл собран из файла сл. 20 скриптом (переименованы только
  header/docstring/theorem-name + одна doc-фраза); проверка локально
  (`lake build kernel.Binary64AutomaticBinadeMixedSignSubtractionNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 20 скриптом; CASES те же;
  знаковая ловушка (positive container) сохранена как отдельный тест;
  остаток проверен чтением. Баг docstring'а шаблона исправлен в новом
  файле (не наоборот).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 152, proof files 145.
- Registry: 152 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 147 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (123) == workflow.
- Live checker'ов/claims: 170 / 170 (169 + 1).
- `conclusion`-токен
  `exact_automatic_binade_mixed_sign_difference_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeMixedSignSubtractionNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 214 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4685 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`false`), бит-паттерны, декоды, точная
  отрицательная разность `−(mL + mR)`, scaled-диапазон суммы магнитуд,
  sign-flipped контейнеры, оба неравенства.
- Нулевого случая нет в принципе (`mL + mR > 0` всегда) — отдельных
  zero-тестов не требуется (в отличие от add-семейства).
- Derived-F — уровень чеккера (`F = down_bits[0]`); Lean повторяет
  сл. 20 (как пара сл. 10/15) — зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: reversed auto sub, auto mul/div,
  auto neg/neg, policy выбора F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 152
proof files           : 145 (Binary64AutomaticBinadeMixedSignSubtractionNegative.lean)
toolchain claims      : 147 (146 + kernel.binary64_automatic_binade_mixed_sign_subtraction_negative.v1)
live checkers/claims  : 170 / 170 (169 + 1)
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

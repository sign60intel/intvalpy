# C4-strict slice 43 — narrow audit (automatic-binade reversed mixed-sign addition, positive)

Дата: 2026-12-09.
Тип: третий slice семейства auto-binade для mixed-sign (derived-F,
reversed-ориентация, положительный результат, positive контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `d7192e1` (slice 42 + CI-deviation note 2/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeMixedSignAdditionReversedPositive.lean : new (зеркало сл. 26; сл.-12 ядро)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeMixedSignAdditionReversedPositive
proofs/theorem_registry.json            : +1 теорема (149 → 150)
proofs/toolchain.json                   : +1 allowed claim (144 → 145)
proofs/theorem_manifest.json            : регенерация (150 теорем, 143 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_mixed_sign_addition_reversed_positive_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (120 → 121)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE43_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE43_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–42 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 26 с узким scope
  [slice26, slice27) + guard-ассёртами неизменности границ; вставка —
  только новый блок (313+/0-).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл собран из файла сл. 26 скриптом (переименованы только
  header/docstring/theorem-name + одна doc-фраза); проверка локально
  (`lake build kernel.Binary64AutomaticBinadeMixedSignAdditionReversedPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 26 скриптом; CASES те же;
  знаковые ловушки (nonpositive через правый операнд, negative
  container) сохранены как отдельные тесты; остаток проверен чтением.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 150, proof files 143.
- Registry: 150 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 145 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (121) == workflow.
- Live checker'ов/claims: 168 / 168 (167 + 1).
- `conclusion`-токен
  `exact_automatic_binade_reversed_mixed_sign_sum_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeMixedSignAdditionReversedPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 213 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4642 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест (19 зеркальных + nonpositive + container-sign + consistency)
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`false`/`true`), бит-паттерны, декоды, точная
  положительная сумма `mL − mR`, scaled-диапазон разности магнитуд,
  positive контейнеры, оба неравенства.
- Derived-F — уровень чекера (`F = down_bits[0]`;
  `up_bits[0] == F`); Lean повторяет сл. 26 (как пара сл. 10/15) —
  зафиксировано в SPEC §2.
- Знаки в тесте: левый/контейнеры — `sign=False`, правый — `sign=True`;
  мутации невалидны по паттерну/знаку, ловушек нет. 21/21 с первого
  прогона.
- GATE-3 strict остаётся `BLOCKER`: reversed nonpositive, auto
  sub/mul/div, auto neg/neg, policy выбора F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 150
proof files           : 143 (Binary64AutomaticBinadeMixedSignAdditionReversedPositive.lean)
toolchain claims      : 145 (144 + kernel.binary64_automatic_binade_mixed_sign_addition_reversed_positive.v1)
live checkers/claims  : 168 / 168 (167 + 1)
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

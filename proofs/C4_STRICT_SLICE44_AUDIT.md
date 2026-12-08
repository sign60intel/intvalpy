# C4-strict slice 44 — narrow audit (automatic-binade reversed mixed-sign addition, nonpositive)

Дата: 2026-12-09.
Тип: четвёртый slice семейства auto-binade для mixed-sign (derived-F,
reversed-ориентация, неположительный результат, sign-flipped
order-swapped контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `c6301ad` (slice 43, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive.lean : new (зеркало сл. 28; сл.-12 ядро на (right,left))
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive
proofs/theorem_registry.json            : +1 теорема (150 → 151)
proofs/toolchain.json                   : +1 allowed claim (145 → 146)
proofs/theorem_manifest.json            : регенерация (151 теорема, 144 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (121 → 122)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE44_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE44_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–43 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 28 с узким scope
  [slice28, slice29) + guard-ассёртами неизменности границ; вставка —
  только новый блок (321+/0-).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл собран из файла сл. 28 скриптом (переименованы только
  header/docstring/theorem-name + одна doc-фраза); проверка локально
  (`lake build kernel.Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 28 скриптом; CASES те же;
  знаковые ловушки (zero sum, positive container) сохранены как
  отдельные тесты; остаток проверен чтением.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 151, proof files 144.
- Registry: 151 теорема, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 146 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (122) == workflow.
- Live checker'ов/claims: 169 / 169 (168 + 1).
- `conclusion`-токен
  `exact_automatic_binade_reversed_mixed_sign_nonpositive_sum_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений; witness-ключ удалён и из
  zero-sum теста.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 214 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4664 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест (19 зеркальных + zero-sum + container-sign + consistency)
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`false`/`true`), бит-паттерны, декоды, точная
  неположительная сумма `−(mR − mL)`, scaled-диапазон разности магнитуд,
  sign-flipped контейнеры, оба неравенства.
- Derived-F — уровень чеккера (`F = down_bits[0]` у negative-контейнера;
  `up_bits[0] == F`); Lean повторяет сл. 28 (как пара сл. 10/15) —
  зафиксировано в SPEC §2.
- Нулевой случай исключён scaled-диапазоном (`−2^52 < 0`), тест
  `test_zero_sum_is_rejected` зелёный на derived-F.
- GATE-3 strict остаётся `BLOCKER`: auto sub/mul/div, auto neg/neg,
  policy выбора F, связь с реальным `double`, IEEE/fenv/compiled
  открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 151
proof files           : 144 (Binary64AutomaticBinadeMixedSignAdditionReversedNonpositive.lean)
toolchain claims      : 146 (145 + kernel.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive.v1)
live checkers/claims  : 169 / 169 (168 + 1)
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

# C4-strict slice 52 — narrow audit (automatic-binade neg/neg subtraction, negative)

Дата: 2026-12-09.
Тип: второй slice семейства auto-binade для neg/neg (derived-F,
оба операнда negative, отрицательная разность, sign-flipped
order-swapped контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `3f73933` (slice 51, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeNegativeNormalSubtraction.lean : new (restatement сл.-38 ядра; сл.-38 дефы)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeNegativeNormalSubtraction
proofs/theorem_registry.json            : +1 теорема (158 → 159)
proofs/toolchain.json                   : +1 allowed claim (153 → 154)
proofs/theorem_manifest.json            : регенерация (159 теорем, 152 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_negative_normal_subtraction_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (129 → 130)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE52_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE52_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–51 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Scope slice-52 определён чтением сл. 37 (positive операнды,
  отрицательная разность) и сл. 38 (оба negative, отрицательная
  разность при mL ≥ mR): зеркалится сл. 38. Positive-difference
  neg/neg-вариант не имеет witnessed cross-binade зеркала — зафиксирован
  как открытый (SPEC §3/§4), не смешивается со scope'ом.
- Python-блок собран скриптом из блока сл. 38 с узким scope
  [slice38, slice19) + guard-ассёртами; вставка — только новый блок
  (325+/0-). Якорь return-dict в сл. 38 отличается порядком ключей
  (pattern_valid перед знаками) — учтён отдельным ассёртом (вместо
  слепого копирования шаблона сл. 41/42).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл: прямое применение сл.-38 ядра (`exact ...` со всеми
  гипотезами), контейнеры — сл.-38 дефы через импорт, дублирования нет;
  проверка локально
  (`lake build kernel.Binary64AutomaticBinadeNegativeNormalSubtraction`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 38 скриптом; `components()`
  с F-loop; 4-ки CASES; знаковая ловушка изолирована dict-flip'ом;
  остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 159, proof files 152.
- Registry: 159 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 154 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (130) == workflow.
- Live checker'ов/claims: 177 / 177 (176 + 1).
- `conclusion`-токен
  `exact_automatic_binade_negative_normal_difference_enclosed_by_binary64_negative_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeNegativeNormalSubtraction (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 221 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4832 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точная
  отрицательная разность `−(mL − mR)`, scaled-диапазон разности магнитуд,
  sign-flipped контейнеры, оба неравенства.
- Derived-F — уровень чеккера (`F = down_bits[0]`);
  Lean — restatement сл. 38 (как пара сл. 10/15) — зафиксировано в
  SPEC §2.
- Нулевой случай исключён scaled-диапазоном (домен сл. 6).
- GATE-3 strict остаётся `BLOCKER`: positive-difference neg/neg,
  auto neg/neg mul/div, policy выбора F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 159
proof files           : 152 (Binary64AutomaticBinadeNegativeNormalSubtraction.lean)
toolchain claims      : 154 (153 + kernel.binary64_automatic_binade_negative_normal_subtraction.v1)
live checkers/claims  : 177 / 177 (176 + 1)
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

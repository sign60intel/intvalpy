# C4-strict slice 54 — narrow audit (automatic-binade neg/neg multiplication)

Дата: 2026-12-09.
Тип: четвёртый slice семейства auto-binade для neg/neg (derived-F,
оба операнда negative, положительное произведение, positive
контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `429ddd2` (slice 53, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeNegativeNormalMultiplication.lean : new (зеркало сл. 39; сл.-13 ядро + neg_mul_neg)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeNegativeNormalMultiplication
proofs/theorem_registry.json            : +1 теорема (160 → 161)
proofs/toolchain.json                   : +1 allowed claim (155 → 156)
proofs/theorem_manifest.json            : регенерация (161 теорема, 154 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_negative_normal_multiplication_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (131 → 132)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE54_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE54_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–53 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 39 с узким scope
  [slice39, slice14) + guard-ассёртами (проверено; сл.-40 блок лежит
  после сл.-14, вне scope'а); вставка — только новый блок (320+/0-).
  Два якоря сл.-39 отличаются от mixed-sign шаблонов: return-dict с
  `left_pattern_valid` после F (как в сл. 38/42/44) и hyphenated
  error-message в две строки с закрывающей скобкой на отдельной строке —
  оба учтены явными ассёртами (второй — после двух итераций уточнения,
  т.к. глобальный rename покрывает только underscore-имена).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл собран из файла сл. 39 скриптом (переименованы только
  header/docstring/theorem-name + одна doc-фраза); проверка локально
  (`lake build kernel.Binary64AutomaticBinadeNegativeNormalMultiplication`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 39 скриптом; `components()`
  с F-loop (witnessed-F 978 воспроизводится — проверяется фактом);
  CASES — 4-ки; знаковая ловушка (negative container) сохранена;
  остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 161, proof files 154.
- Registry: 161 теорема, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 156 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (132) == workflow.
- Live checker'ов/claims: 179 / 179 (178 + 1).
- `conclusion`-токен
  `exact_automatic_binade_negative_normal_product_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeNegativeNormalMultiplication (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 223 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4875 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точное
  положительное произведение `mL · mR`, scaled-диапазон произведения
  магнитуд, positive контейнеры, оба неравенства.
- Derived-F — уровень чеккера (`F = down_bits[0]`);
  Lean повторяет сл. 39 через `neg_mul_neg` (как пара сл. 10/15) —
  зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: auto neg/neg div, policy выбора F,
  связь с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 161
proof files           : 154 (Binary64AutomaticBinadeNegativeNormalMultiplication.lean)
toolchain claims      : 156 (155 + kernel.binary64_automatic_binade_negative_normal_multiplication.v1)
live checkers/claims  : 179 / 179 (178 + 1)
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

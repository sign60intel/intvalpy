# C4-strict slice 55 — narrow audit (automatic-binade neg/neg division)

Дата: 2026-12-09.
Тип: пятый (финальный) slice семейства auto-binade для neg/neg
(derived-F, оба операнда negative, положительное частное, positive
контейнеры). Закрывает auto neg/neg полностью 5/5.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `c66437e` (slice 54, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeNegativeNormalDivision.lean : new (зеркало сл. 40; сл.-14 ядро + neg_div_neg_eq)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeNegativeNormalDivision
proofs/theorem_registry.json            : +1 теорема (161 → 162)
proofs/toolchain.json                   : +1 allowed claim (156 → 157)
proofs/theorem_manifest.json            : регенерация (162 теоремы, 155 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_negative_normal_division_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (132 → 133)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE55_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE55_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–54 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 40 с узким scope
  [slice40, slice15) + guard-ассёртами (проверено: между сл. 40 и сл. 15
  нет других slice-маркеров; сл.-54 блок лежит перед сл.-14, вне scope'а);
  вставка — только новый блок (330+/0-, зеркально сл.-54).
  Якоря сл.-40 учтены явно: lower-5/upper-7 (против 12/4 у сл.-39 —
  conclusion-токен содержит `quotient`, а не `division`, и правится
  отдельным шагом), hyphen-6 + split-строка `cross-binade negative
  normal `, две идентичные non-dict строки (facts + checker — обе
  завёрнуты в two-line форму), `for a automatic-` → `for an automatic-`.
  Генератор падал трижды на якорях до записи файла (12→5, conclusion,
  count==3→1) — файл правился только скриптом, ручных правок блока нет.
- Отдельный инцидент генератора тестов (не блока): задвоенное
  экранирование `\\n` в `mk_test55.py` дало буквальный `\n` в
  non-dict строке; поймано `py_compile` до запуска тестов, исправлено,
  перегенерировано. Тестовый модуль — 20/20 с первого прогона.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл собран из файла сл. 40 скриптом (переименованы только
  header/docstring/theorem-name + derived-F абзац в header);
  проверка локально
  (`lake build kernel.Binary64AutomaticBinadeNegativeNormalDivision`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 40 скриптом; `components()`
  с F-loop (witnessed-F 1023/1024 воспроизводятся — проверяется фактом);
  CASES — 4-ки; знаковая ловушка (negative container) сохранена;
  остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 162, proof files 155.
- Registry: 162-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 157 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (133) == workflow.
- Live checker'ов/claims: 180 / 180 (179 + 1).
- `conclusion`-токен
  `exact_automatic_binade_negative_normal_quotient_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений.
- Отклонение от шаблона сл.-54: в `test_theorem_manifest.py` два
  словаря (EXPECTED_CLAIMS + spec_map) — первый прогон focused упал
  (KeyError + scoped_only mismatch); добавлен второй ключ, focused —
  224 OK. Честно зафиксировано как машинный улов, не CI-инцидент.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeNegativeNormalDivision (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 224 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4896 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точное
  положительное частное `mL / mR`, scaled-диапазон частного магнитуд,
  positive контейнеры, оба неравенства.
- Derived-F — уровень чекера (`F = down_bits[0]`);
  Lean повторяет сл. 40 через `neg_div_neg_eq` (как пара сл. 10/15) —
  зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: automatic policy выбора F, связь
  с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 162
proof files           : 155 (Binary64AutomaticBinadeNegativeNormalDivision.lean)
toolchain claims      : 157 (156 + kernel.binary64_automatic_binade_negative_normal_division.v1)
live checkers/claims  : 180 / 180 (179 + 1)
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
Семейство auto neg/neg закрыто 5/5 — зафиксировано как факт объёма,
не как closure-решение.

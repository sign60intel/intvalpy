# C4-strict slice 61 — narrow audit (automatic-binade negative subtraction)

Дата: 2026-12-09.
Тип: шестой slice G-кластера (C4-остаток, ячейка G6 по
`proofs/C4_COVERAGE_MAP.md`): auto pos-pos sub neg-результат, зеркало
сл. 37 (схема derived-F).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `3d9ec7d` (slice 60, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeNegativeSubtraction.lean : new (рестейтмент сл.-37, F-параметр + те же гипотезы)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeNegativeSubtraction (после сл.-37)
proofs/theorem_registry.json            : +1 теорема (167 → 168)
proofs/toolchain.json                   : +1 allowed claim (162 → 163)
proofs/theorem_manifest.json            : регенерация (168 теорем, 161 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_negative_subtraction_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (138 → 139)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE61_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE61_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–60 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 37 с узким scope
  [slice37, slice38) + guard-ассёртами (проверено: между сл. 37 и
  сл. 38 нет других slice-маркеров; вставка строго перед заголовком
  сл. 38).
- Якоря сл.-37 учтены явно: lower-5/upper-7 (после замены non-claims
  upper 7→6); hyphen `cross-binade negative subtraction` ×7 (4 сообщения
  + 3 docstring — глобальный rename покрывает все разом);
  split-строка fact-message (`recomputed cross-binade negative `/
  `subtraction fact` — глобальный rename её НЕ достаёт, якорь отдельный);
  cert-message — однострочная (в отличие от сл. 51/52/54/55:
  `... for a cross-binade ...` → `... for an automatic-binade ...`,
  артикль правится пост-rename якорём); sign-facts уже positive (×5+5,
  rename имён не требуется — только checked_facts + holds + return);
  `_binary64_negative_bits_shape` ×3 — контейнеры ОСТАЮТСЯ negative
  (shape-change НЕТ, только down/up биты); non-dict две строки
  (facts + checker) — обе через rename.
- Non-claims сл. 37 — уже канон-39: побайтовое равенство телу сл. 55
  проверено в генераторе, только rename.
- Генератор падал 6 раз на якорях до записи файла (счётчики hyphen 4→7
  и upper 7→6 после замен header/non-claims — якоря пост-rename;
  `_binary64_negative_bits_shape` 2→3; split fact-message; cert-артикль
  пост-rename; sanity-фильтр `nonnegative`) — файл правился только
  скриптом.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл написан вручную по образцу сл. 37 (рестейтмент: F-параметр,
  те же scaled-гипотезы; контейнеры/мосты/linarith-финал — как в сл. 37);
  проверка локально
  (`lake build kernel.Binary64AutomaticBinadeNegativeSubtraction`,
  exit 0, 4609 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 37 скриптом (схема сл. 54):
  `components()` с F-loop по модулю разности (derived-F 1/5/100/2043 —
  совпали с witnessed-F CASES сл. 37, перекрёстная проверка);
  `witness_payload` 4-ки; знаковая ловушка (positive-контейнер)
  сохранена; invalid-output-exponent — derived-версия +
  consistency-тест; `output_exponent`-mutation → down_bits-mutation;
  остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 168, proof files 161.
- Registry: 168-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 163 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (139) == workflow.
- Live checker'ов/claims: 186 / 186 (185 + 1).
- `conclusion`-токен
  `exact_automatic_binade_negative_difference_enclosed_by_binary64_negative_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке: ровно 5 `output_exponent_consistent`, ноль
  `inputs.get('output_exponent')`; нет `cross-binade negative
  subtraction` вне канон-кортежа.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeNegativeSubtraction (локально) : exit 0 (4609 jobs)
focused unittest (5 модулей)    : Ran 230 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5021 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`false`/`false`), бит-паттерны, декоды,
  negative разность `mL − mR`, scaled-диапазон модуля разности,
  sign-flipped контейнеры, оба неравенства.
- Derived-F — уровень чекера (`F = down_bits[0]`);
  Lean повторяет сл. 37 (как пара сл. 10/15) — зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: G7a/G7b, policy выбора F, связь
  с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 168
proof files           : 161 (Binary64AutomaticBinadeNegativeSubtraction.lean)
toolchain claims      : 163 (162 + kernel.binary64_automatic_binade_negative_subtraction.v1)
live checkers/claims  : 186 / 186 (185 + 1)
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
Остаток по карте: G7a + G7b (нужны решения владельца).

# C4-strict slice 58 — narrow audit (same-binade positive multiplication)

Дата: 2026-12-09.
Тип: третий slice G-кластера (C4-остаток, ячейка G3 по
`proofs/C4_COVERAGE_MAP.md`): same-binade pos-pos mul, зеркало сл. 4.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `9a8beab` (slice 57, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64PositiveSameBinadeMultiplication.lean : new (рестейтмент принятого 3c3, мост — тождество)
proofs/lakefile.toml                    : +root kernel.Binary64PositiveSameBinadeMultiplication (после сл.-4)
proofs/theorem_registry.json            : +1 теорема (164 → 165)
proofs/toolchain.json                   : +1 allowed claim (159 → 160)
proofs/theorem_manifest.json            : регенерация (165 теорем, 158 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_positive_same_binade_multiplication_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (135 → 136)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE58_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE58_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–57 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 4 с узким scope
  [slice4, slice5) + guard-ассёртами (проверено: между сл. 4 и сл. 5
  нет других slice-маркеров; 3c3-remainder (`positive_normal_multiplication_facts`)
  лежит ПОСЛЕ сл.-4 блока — вставка строго перед заголовком сл. 5 его
  не трогает, suffix-guard это фиксирует).
- Якоря сл.-4 учтены явно: lower-5/upper-7 (conclusion-токен
  `exact_negative_product_...`, правится отдельным шагом; после замены
  non-claims upper 7→6); hyphen `negative multiplication` ×4 +
  `negative-normal multiplication` ×2 + split-строка fact-message
  (`recomputed negative `/`multiplication fact` — глобальный rename её
  не достаёт, якорь отдельный); sign-rename ×5+5;
  `_binary64_negative_bits_shape` ×3 (helper-def в этом блоке НЕТ).
- Генератор падал 3 раза на якорях до записи файла (fact-msg split;
  header-фразы `negative-operand (slice 4)` и `needs no negation` —
  легитимны, внесены в allow-фильтры sanity-чека) — файл правился
  только скриптом.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл написан вручную по образцу сл. 4 (рестейтмент 3c3 БЕЗ
  wrapper-def'ов — `multiplicationDownBits/UpBits` уже positive, БЕЗ
  `hprod`-моста — произведение уже `mL·mR`, БЕЗ eup/edn rfl-лемм —
  прямое `exact` после знакового rw); проверка локально
  (`lake build kernel.Binary64PositiveSameBinadeMultiplication`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 4 скриптом; CASES те же
  (произведение магнитуд знак-инвариантно — валидность кейсов не
  меняется); знаковая ловушка input-flip инвертирована, output-flip
  сохранён; остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 165, proof files 158.
- Registry: 165-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 160 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (136) == workflow.
- Live checker'ов/claims: 183 / 183 (182 + 1).
- `conclusion`-токен
  `exact_positive_same_binade_product_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- Non-claims: канон-39, побайтовое равенство телу сл. 55 проверено в
  генераторе (осознанное отличие от старого списка сл. 4 — см. SPEC §2).
- Тест spec-границы: канон-цикл + len==23 сохранён;
  `assertNotIn('binary64_multiplication')` сл. 4 СНЯТ осознанно —
  канон-39 исключает generic multiplication (слайс честно заявляет
  только same-binade охват); заменён на automatic/cross NotIn'ы как в
  сл. 56/57.
- В новом блоке нет `_binary64_negative_bits_shape`.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64PositiveSameBinadeMultiplication (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 227 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4958 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + inexact/lower-bound probes) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `1 ≤ E ≤ 2044`, `1 ≤ F ≤ 2045`, `F + 1075 = 2·E + k`, знаки
  (`false`/`false`), бит-паттерны, мантиссы, shifted-диапазон,
  positive контейнеры, оба неравенства.
- Знаковый мост — тождество; произведение уже `mL·mR` —
  зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: G4, G5/G6, G7a/G7b, policy выбора F,
  связь с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 165
proof files           : 158 (Binary64PositiveSameBinadeMultiplication.lean)
toolchain claims      : 160 (159 + kernel.binary64_positive_same_binade_multiplication.v1)
live checkers/claims  : 183 / 183 (182 + 1)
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
Следующий кандидат G-кластера — G4 (зеркало сл. 5).

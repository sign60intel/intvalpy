# C4-strict slice 59 — narrow audit (same-binade positive division)

Дата: 2026-12-09.
Тип: четвёртый slice G-кластера (C4-остаток, ячейка G4 по
`proofs/C4_COVERAGE_MAP.md`): same-binade pos-pos div, зеркало сл. 5.
Закрывает same-positive кластер 4/4.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `e4f7c9e` (slice 58, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64PositiveSameBinadeDivision.lean     : new (рестейтмент принятого 3c4, мост — тождество)
proofs/lakefile.toml                    : +root kernel.Binary64PositiveSameBinadeDivision (после сл.-5)
proofs/theorem_registry.json            : +1 теорема (165 → 166)
proofs/toolchain.json                   : +1 allowed claim (160 → 161)
proofs/theorem_manifest.json            : регенерация (166 теорем, 159 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_positive_same_binade_division_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (136 → 137)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE59_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE59_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–58 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 5 с узким scope
  [slice5, slice6) + guard-ассёртами (проверено: между сл. 5 и сл. 6
  нет других slice-маркеров; вставка строго перед заголовком сл. 6).
- Якоря сл.-5 учтены явно: lower-5/upper-7 (conclusion-токен
  `exact_negative_quotient_...`, правится отдельным шагом; после замены
  non-claims upper 7→6); hyphen `negative division` ×4 +
  `negative-normal division` ×2 + split-строка fact-message
  (`recomputed negative `/`division fact` — глобальный rename её не
  достаёт, якорь отдельный); sign-rename ×5+5;
  `_binary64_negative_bits_shape` ×3 (helper-def в этом блоке НЕТ);
  extra guards сл. 5 (mantissa-range, shift-range) — сохранены как есть,
  guard-комментарий — sign-neutral wording (`negative mantissa` →
  `mantissa`, якорь отдельный).
- Non-claims сл. 5 — особый случай: 10-токенный префикс
  (`verified_compiled_kernel`, ...) + 28 suffix (НЕ
  `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS`); заменён каноном-39 целиком,
  побайтовое равенство телу сл. 55 проверено в генераторе.
- Генератор падал 3 раза на якорях до записи файла (fact-msg split;
  guard-комментарий `unchecked negative mantissa` — легитимен как guard,
  переформулирован нейтрально; header-фразы `negative-operand (slice 5)`
  и `needs no negation` — легитимны, в allow-фильтрах sanity-чека) —
  файл правился только скриптом.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл написан вручную по образцу сл. 5 (рестейтмент 3c4 БЕЗ
  wrapper-def'ов — `divisionDownBits/UpBits` уже positive, БЕЗ
  decode-лемм, БЕЗ `hquot`-моста через `ring` — частное уже `mL/mR`,
  БЕЗ eup/edn rfl-лемм — прямое `exact` после знакового rw);
  проверка локально
  (`lake build kernel.Binary64PositiveSameBinadeDivision`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 5 скриптом; CASES те же
  (частное магнитуд знак-инвариантно — валидность кейсов не меняется,
  включая unit-quotient и shifted-probes); знаковая ловушка input-flip
  инвертирована, output-flip и mantissa/binade-probes сохранены;
  остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 166, proof files 159.
- Registry: 166-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 161 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (137) == workflow.
- Live checker'ов/claims: 184 / 184 (183 + 1).
- `conclusion`-токен
  `exact_positive_same_binade_quotient_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- Non-claims: канон-39 (осознанное отличие от старого списка сл. 5 —
  см. SPEC §2).
- Тест spec-границы: канон-цикл + len==23 сохранён;
  `assertNotIn('binary64_division')` сл. 5 СНЯТ осознанно (канон-39
  исключает generic division — слайс заявляет только same-binade охват);
  заменён на automatic/cross NotIn'ы как в сл. 56–58.
- В новом блоке нет `_binary64_negative_bits_shape`.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64PositiveSameBinadeDivision (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 228 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4979 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + inexact/unit/shifted probes) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `1 ≤ E ≤ 2044`, `1 ≤ F ≤ 2045`, `F + k = 1023`, знаки
  (`false`/`false`), бит-паттерны, мантиссы, shifted-диапазон,
  positive контейнеры, оба неравенства.
- Знаковый мост — тождество; частное уже `mL/mR` — зафиксировано
  в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: G5/G6, G7a/G7b, policy выбора F,
  связь с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 166
proof files           : 159 (Binary64PositiveSameBinadeDivision.lean)
toolchain claims      : 161 (160 + kernel.binary64_positive_same_binade_division.v1)
live checkers/claims  : 184 / 184 (183 + 1)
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
Same-positive кластер закрыт 4/4. Следующие кандидаты — G5/G6.

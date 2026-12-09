# C4-strict slice 60 — narrow audit (witnessed cross-binade neg-neg subtraction, positive difference)

Дата: 2026-12-09.
Тип: пятый slice G-кластера (C4-остаток, ячейка G5 по
`proofs/C4_COVERAGE_MAP.md`): witnessed cross-binade neg-neg sub
pos-результат, зеркало свежего сл. 53. Закрывает witnessed cross-binade
neg/neg полностью 5/5.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `bae6660` (slice 59 + CI-deviation 2/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeNegativeNormalSubtractionPositive.lean : new (fresh-композиция 3c-ядра сл.-12, без stripped-копий)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeNegativeNormalSubtractionPositive (после сл.-38)
proofs/theorem_registry.json            : +1 теорема (166 → 167)
proofs/toolchain.json                   : +1 allowed claim (161 → 162)
proofs/theorem_manifest.json            : регенерация (167 теорем, 160 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_negative_normal_subtraction_positive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (137 → 138)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE60_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE60_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–59 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 53 с узким scope
  [slice53, slice46) + guard-ассёртами (проверено: между сл. 53 и
  сл. 46 нет других slice-маркеров — сл.-25 блок лежит ПЕРЕД сл. 53,
  сл.-54 блок — далеко после; вставка строго перед заголовком сл. 46).
- Якоря сл.-53 учтены явно: lower-5/upper-7 (после замены non-claims
  upper 7→6); hyphen `automatic-binade negative subtraction` ×3 +
  split-строка fact-message (`recomputed automatic-binade `/
  `negative subtraction fact`); cert-message — ОДНОСТРОЧНАЯ (в отличие
  от сл. 51/52/54/55: `... for an automatic-binade negative subtraction
  certificate`); docstrings ×3; `output_exponent_consistent` ×5 +
  `down_bits[0]` ×1, witness-входов 0.
- Обратный transform (derived-F → witness, инверсия сл. 41):
  `output_exponent`-парсинг + integer-check + asserts возвращены;
  derived-блок и consistency (checked_facts/holds/return) удалены;
  conclusion-токен заменён явно; checker integer-fields + `output_exponent`;
  cert-артикль `an` → `a` (поймано пост-rename якорём: глобальный rename
  переписал строку раньше якоря).
- Non-claims сл. 53 — уже канон-39: побайтовое равенство телу сл. 55
  проверено в генераторе, только rename.
- Генератор падал 3 раза на якорях до записи файла (cert-msg одно- vs
  двухстрочная; cert-якорь после глобального rename; sanity-фильтры) —
  файл правился только скриптом.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл написан вручную по образцу сл. 53, но ПРОЩЕ оригинала:
  ядро сл. 12 не требует sign-гипотез → БЕЗ `let leftPos/rightPos`,
  БЕЗ `hrightPos_mag/hleftPos_mag`, БЕЗ `hscaled_*`-мостов, БЕЗ
  `hdown_eq/hup_eq`-мостов (conclusion сразу в `decodePositiveNormal`,
  как сл. 40); финал — `rw [hleft, hright]` (малый goal, контейнеры
  не затрагиваются — урок whnf-цикла учтён) + `constructor <;> linarith`;
  проверка локально
  (`lake build kernel.Binary64CrossBinadeNegativeNormalSubtractionPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 53 скриптом; CASES — 5-ки,
  F вычислен тем же loop'ом (520/599/999/470 — совпало с независимым
  ручным расчётом, зафиксировано в AUDIT как перекрёстная проверка);
  `witness_payload` с F-witness + assert F; consistency-тест удалён;
  мёртвый первый `test_nonpositive_difference_is_rejected` удалён
  (никогда не исполнялся — второй def перекрывает первый; честно
  зафиксировано здесь, жив swap-вариант сохранён; тест test-docstring
  сл. 53 «reversed mixed-sign difference» — copy-paste wart —
  исправлен на точный); добавлен float-mutation output_exponent;
  остаток проверен чтением. 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 167, proof files 160.
- Registry: 167-я теорема — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 162 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (138) == workflow.
- Live checker'ов/claims: 185 / 185 (184 + 1).
- `conclusion`-токен
  `exact_cross_binade_negative_normal_positive_difference_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `output_exponent_consistent`; ровно один
  `inputs.get('output_exponent')`; нет `automatic-binade`.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeNegativeNormalSubtractionPositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 229 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5000 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING_CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + float-mutation) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды,
  positive разность `mR − mL`, scaled-диапазон, positive контейнеры,
  оба неравенства.
- Lean проще сл. 53 (без stripped-копий и decode-мостов) — причина
  зафиксирована: ядро сл. 12 не требует sign-гипотез; проверено сборкой.
- GATE-3 strict остаётся `BLOCKER`: G6, G7a/G7b, policy выбора F, связь
  с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 167
proof files           : 160 (Binary64CrossBinadeNegativeNormalSubtractionPositive.lean)
toolchain claims      : 162 (161 + kernel.binary64_cross_binade_negative_normal_subtraction_positive.v1)
live checkers/claims  : 185 / 185 (184 + 1)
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
Остаток по карте: G6 + G7a/G7b.

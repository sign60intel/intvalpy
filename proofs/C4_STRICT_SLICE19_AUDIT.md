# C4-strict slice 19 — narrow audit (cross-binade mixed-sign addition positive)

Дата: 2026-12-08.
Тип: девятнадцатый slice строгого пути C4 (cross-binade mixed-sign,
positive sum). Первый знаковый slice в разных бинадах.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `a02c59a` (C4-strict slice 18, LEAN_VERDICT_GREEN на 3 ОС).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignAdditionPositive.lean : new (мост slice 7 + ядро slice 12)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignAdditionPositive
proofs/theorem_registry.json            : +1 теорема (125 → 126) + repair записей 17/18
proofs/toolchain.json                   : +1 allowed claim (120 → 121)
proofs/theorem_manifest.json            : регенерация (126 теорем, 119 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
                                          + repair кортежей 17/18
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_addition_positive_core.py : new (19 тестов)
test/test_binary64_automatic_binade_selection_multiplication_core.py : repair списка токенов
test/test_binary64_automatic_binade_selection_division_core.py : repair списка токенов
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (96 → 97)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_SLICES17_18_EXCLUDED_CLAIMS_ERRATUM.md : explicit record ремонта
proofs/C4_STRICT_SLICE19_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE19_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — см. §5), изменений stage/status, freeze-tag, Level 3/4
closure-документов. Lean-ядра slices 1–18 не тронуты. KernelMathlib
НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignAdditionPositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- По ходу: первая версия перепутала порядок бинад в вызове ядра
  (`E1 E2` вместо `E2 E1` — stripped-пара идёт как (right,left));
  поймано элаборатором (application type mismatch), исправлено до
  коммита.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 126, proof files 119.
- Registry: 126 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно); записи 17/18 переписаны из спека
  (см. §5).
- Toolchain: 121 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (97) == workflow.
- Live checker'ов/claims: 144 / 144 (143 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignAdditionPositive (локально) : exit 0 (4611 jobs)
focused unittest (7 модулей)    : Ran 223 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4142 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation. Новый модуль: 19 тестов
(4122 → 4141 в ядре) плюс 1 документационный (итого 4142).

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки (`left.sign = true` через negative shape,
  `right.sign = false` через positive shape), бит-паттерны, декоды,
  точная положительная сумма, `scaled_nonneg`/`scaled_le`
  (рациональные `Fraction`-пересчёты), контейнеры floor/ceil, оба
  неравенства. Нулевая/отрицательная сумма даёт `scaled` вне
  `[0, 2^52-1]` → reject; отдельный nonpositive-slice не заявляется
  (есть явный негативный тест).
- Знаковый мост: stripped-копии + `decodeSigned`-леммы; связь со
  slice-12 ядром — дефиниitional unfolding + proof irrelevance, БЕЗ
  `rw` по магнитудам: `rw ... at henc` и `rw [hdiff]` в целях с
  контейнерами зацикливают унификатор (`whnf`-таймаут на 200k
  heartbeats — воспроизведено дважды в scratch). Причина: 3b-контейнеры
  несут proof-аргументы с магнитудами, и motive-абстракция уходит в
  разворачивание `Int.floor`/`Int.ceil`. Обход зафиксирован в комментарии
  файла: `rw` только в маленьких целях без контейнеров + прямые `exact`.
  Это нетривиальное ограничение для всех будущих знаковых слайсов
  поверх 3b-стиля.
- По ходу Python: checker сначала сравнивал `left_bits` позитивным
  шейпом (`None != tuple`, 5 ложных падений) — исправлено на negative
  shape по образцу checker'а slice 7; тест nonpositive-сумм переписан
  (мутация валидного пейлоада вместо `components()`, который для них
  assert'ится). После фиксов — 19/19 OK с первого полного прогона.
- Collateral repair 17/18 (см. erratum-файл): дефект реален
  (дубли + потеря 6/10 токенов + 4/2 неологизма), поведение checker'ов
  не менялось, скоуп не расширялся (набор возвращён к каноническому,
  а не урезан). Зелёность CI 17/18 при дефекте объяснена:
  set-сравнение схлопывает дубли, обе стороны были искажены одинаково.
  Урок зафиксирован в erratum.
- GATE-3 strict остаётся `BLOCKER`: cross-binade mixed-sign
  subtraction/mul/div, nonpositive суммы, automatic policy F, связь
  с реальным `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 126
proof files           : 119 (Binary64CrossBinadeMixedSignAdditionPositive.lean)
toolchain claims      : 121 (120 + kernel.binary64_cross_binade_mixed_sign_addition_positive.v1)
live checkers/claims  : 144 / 144 (143 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
GATE-3 strict         : BLOCKER (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг + задокументированный repair) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

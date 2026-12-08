# C4-strict slice 29 — narrow audit (same-binade mixed-sign multiplication negative)

Дата: 2026-12-08.
Тип: двадцать девятый slice строгого пути C4 (same-binade mixed mul,
left-negative). Открывает семейство same-binade mixed mul/div.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `5368f0c` (C4-strict slice 28, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignMultiplicationNegative.lean : new (структура slice 4 + sign flip; ядро 3c3)
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignMultiplicationNegative (+порядок)
proofs/theorem_registry.json            : +1 теорема (135 → 136)
proofs/toolchain.json                   : +1 allowed claim (130 → 131)
proofs/theorem_manifest.json            : регенерация (136 теорем, 129 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_multiplication_negative_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (106 → 107)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE29_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE29_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15–28; решение задокументировано
в SPEC §2), изменений stage/status, freeze-tag, Level 3/4
closure-документов. Slices 1–28 не тронуты. KernelMathlib НЕ тронут.
lakefile-правка порядка — только переупорядочивание строк, корней не
добавляет/не убирает.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64MixedSignMultiplicationNegative`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 4 скриптом; остаток
  проверен grep'ом (`negative_normal_multiplication`, старые факты — 0,
  кроме намеренной мутации).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 136, proof files 129.
- Registry: 136 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 131 allowed claim, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (107) == workflow.
- Live checker'ов/claims: 154 / 154 (153 + 1).
- Spec: 24 checked facts (23 как slice 4 + `product_negative_holds`).
- `conclusion`-токен
  `exact_mixed_sign_negative_product_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignMultiplicationNegative (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 199 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4347 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест (18 зеркальных + inexact/exact/scaled-тесты + container-sign)
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E/F/k`,
  `F + 1075 = 2E + k`, знаки (negative/positive шейпы, контейнеры —
  negative shape), бит-паттерны, декоды, точное отрицательное
  произведение (`(-mL)*mR = −(mL*mR)`), significand-диапазон
  (`2^52 ≤ P/2^k ≤ 2^53 − 1`, рациональный пересчёт),
  sign-flipped контейнеры, оба неравенства.
- Отрицательность структурна: `−(mL*mR) < 0`; `product_negative_holds`
  (`< 0`) добавлен сверх slice-4 (там знака факта нет) — по образцу
  slices 21/22.
- Scaled-математика сверена с Lean: `scaledMantissa F (mL*mR)`
  (положительная магнитуда) = `P/2^k − 2^52` через лемму
  `multiplication_scaled_mantissa`; в facts `scaled` — magnitude scaled,
  `scaled_matches_shifted_product` — строгое равенство.
- По ходу генерации теста: (а) scaled от знакового произведения —
  поймано 17 падениями; исправлено на magnitude scaled; (б) non-dict
  message slice-4 — поймано 1 падением. После фиксов — 21/21.
- `test_positive_container_sign_is_rejected` изолирует знак (точная
  мантисса down=4, мутирован только `sign`).
- GATE-3 strict остаётся `BLOCKER`: reversed mixed mul, same-binade
  mixed div, reversed addition, negative differences позитивов,
  cross-binade neg/neg, automatic policy F, связь с реальным `double`,
  IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 136
proof files           : 129 (Binary64MixedSignMultiplicationNegative.lean)
toolchain claims      : 131 (130 + kernel.binary64_mixed_sign_multiplication_negative.v1)
live checkers/claims  : 154 / 154 (153 + 1)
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

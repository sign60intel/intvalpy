# C4-strict slice 51 — narrow audit (automatic-binade neg/neg addition)

Дата: 2026-12-09.
Тип: первый slice семейства auto-binade для neg/neg (derived-F,
оба операнда negative, отрицательная сумма, sign-flipped контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `9d69b75` (slice 50, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeNegativeAddition.lean : new (restatement сл.-36 ядра; сл.-36 дефы)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeNegativeAddition
proofs/theorem_registry.json            : +1 теорема (157 → 158)
proofs/toolchain.json                   : +1 allowed claim (152 → 153)
proofs/theorem_manifest.json            : регенерация (158 теорем, 151 файл)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_negative_addition_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (128 → 129)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE51_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE51_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–50 не тронуты (включая сл. 11/12, оказавшиеся между сл. 36 и
сл. 37, — см. N1). KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок: первичный scope [slice36, slice37) отклонён guard'ом —
  внутри лежат блоки сл. 11 и сл. 12 (неконтигуально); scope сужен до
  [slice36, slice11) с guard-ассёртами (уникальность границ +
  `endswith(')\\n\\n\\n')` + неизменность суффикса); вставка — только
  новый блок (323+/0-).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл: прямое применение сл.-36 ядра (`exact ...` со всеми
  гипотезами), контейнеры — сл.-36 дефы через импорт; проверка локально
  (`lake build kernel.Binary64AutomaticBinadeNegativeAddition`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`). Дублирования
  def'ов нет.
- Тестовый модуль сгенерирован из теста сл. 36 скриптом; `components()`
  с F-loop (witnessed-F == loop-F проверено до генерации на всех
  CASES); остаток проверен чтением. Первый прогон: 18 errors
  (`NameError: output_exponent` — неубранная ссылка в теле payload);
  исправлено в генераторе (не руками в тесте), перегенерировано —
  20/20.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 158, proof files 151.
- Registry: 158 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 153 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (129) == workflow.
- Live checker'ов/claims: 176 / 176 (175 + 1).
- `conclusion`-токен
  `exact_automatic_binade_negative_sum_enclosed_by_binary64_negative_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeNegativeAddition (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 220 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4811 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точная
  отрицательная сумма `−(mL + mR)`, scaled-диапазон суммы магнитуд,
  sign-flipped контейнеры, оба неравенства.
- Derived-F — уровень чеккера (`F = down_bits[0]`);
  Lean — restatement сл. 36 (как пара сл. 10/15) — зафиксировано в
  SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: auto neg/neg sub/mul/div, policy
  выбора F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 158
proof files           : 151 (Binary64AutomaticBinadeNegativeAddition.lean)
toolchain claims      : 153 (152 + kernel.binary64_automatic_binade_negative_addition.v1)
live checkers/claims  : 176 / 176 (175 + 1)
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

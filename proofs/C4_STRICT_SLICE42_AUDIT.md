# C4-strict slice 42 — narrow audit (automatic-binade mixed-sign addition, nonpositive)

Дата: 2026-12-08.
Тип: второй slice семейства auto-binade для mixed-sign (derived-F,
неположительный результат, sign-flipped order-swapped контейнеры).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `5186d86` (slice 41 + CI-deviation note 2/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeMixedSignAdditionNonpositive.lean : new (зеркало сл. 27; сл.-12 ядро)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeMixedSignAdditionNonpositive
proofs/theorem_registry.json            : +1 теорема (148 → 149)
proofs/toolchain.json                   : +1 allowed claim (143 → 144)
proofs/theorem_manifest.json            : регенерация (149 теорем, 142 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_mixed_sign_addition_nonpositive_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (119 → 120)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE42_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE42_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–41 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 27 с узким scope
  [slice27, slice28) + guard-ассёртами неизменности границ; вставка —
  только новый блок (321+/0-).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл собран из файла сл. 27 скриптом (переименованы только
  header/docstring/theorem-name); проверка локально
  (`lake build kernel.Binary64AutomaticBinadeMixedSignAdditionNonpositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 27 скриптом; CASES те же;
  знаковые ловушки (positive container, zero sum) сохранены как
  отдельные тесты; остаток проверен чтением.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 149, proof files 142.
- Registry: 149 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 144 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (120) == workflow.
- Live checker'ов/claims: 167 / 167 (166 + 1).
- `conclusion`-токен
  `exact_automatic_binade_mixed_sign_nonpositive_sum_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений; witness-ключ удалён и из
  zero-sum теста (F выводится из контейнеров).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeMixedSignAdditionNonpositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 212 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4620 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест (19 зеркальных + zero-sum + container-sign + consistency)
плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`false`), бит-паттерны, декоды, точная
  неположительная сумма `−(mL − mR)`, scaled-диапазон разности магнитуд,
  sign-flipped контейнеры, оба неравенства.
- Derived-F — уровень чекера (`F = down_bits[0]` у negative-контейнера —
  тот же tuple-индекс; `up_bits[0] == F`); Lean повторяет сл. 27 (как
  пара сл. 10/15) — зафиксировано в SPEC §2.
- Нулевой случай исключён scaled-диапазоном (`−2^52 < 0`), тест
  `test_zero_sum_is_rejected` зелёный на derived-F.
- GATE-3 strict остаётся `BLOCKER`: reversed, auto sub/mul/div, auto
  neg/neg, policy выбора F, связь с реальным `double`, IEEE/fenv/compiled
  открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 149
proof files           : 142 (Binary64AutomaticBinadeMixedSignAdditionNonpositive.lean)
toolchain claims      : 144 (143 + kernel.binary64_automatic_binade_mixed_sign_addition_nonpositive.v1)
live checkers/claims  : 167 / 167 (166 + 1)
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

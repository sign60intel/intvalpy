# C4-strict slice 41 — narrow audit (automatic-binade mixed-sign addition)

Дата: 2026-12-08.
Тип: первый slice семейства auto-binade для mixed-sign (derived-F,
положительный результат сложения left-neg/right-pos).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `2e6460c` (slice 40 + CI-closure 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeMixedSignAddition.lean : new (зеркало сл. 19; сл.-12 ядро)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeMixedSignAddition
proofs/theorem_registry.json            : +1 теорема (147 → 148)
proofs/toolchain.json                   : +1 allowed claim (142 → 143)
proofs/theorem_manifest.json            : регенерация (148 теорем, 141 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_mixed_sign_addition_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (118 → 119)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE41_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE41_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–40 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Python-блок собран скриптом из блока сл. 19 с узким scope
  [slice19, slice20) + guard-ассёртами неизменности границ; вставка —
  только новый блок (323+/0-), префикс/суффикс проверены ассёртами.
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64AutomaticBinadeMixedSignAddition`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста сл. 19 скриптом; CASES те же
  (F выводится из тех же контейнеров); остаток проверен чтением:
  переименование покрыло claim/theorem/other-claim (assert'ы в генераторе).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 148, proof files 141.
- Registry: 148 теорем, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 143 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (119) == workflow.
- Live checker'ов/claims: 166 / 166 (165 + 1).
- `conclusion`-токен
  `exact_automatic_binade_mixed_sign_sum_enclosed_by_binary64_floor_ceil`
  уникален (проверено: ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')` (witness удалён);
  `output_exponent_consistent` — 5 вхождений (spec/holds/return×2/derive).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeMixedSignAddition (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 210 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4598 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + consistency) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`false`), бит-паттерны, декоды, точная
  положительная сумма `mR − mL`, scaled-диапазон, positive контейнеры,
  оба неравенства.
- Derived-F — уровень чекера: `F = down_bits[0]`,
  `up_bits[0] == F`; Lean-формулировка повторяет сл. 19 (как пара
  сл. 10/15) — зафиксировано в SPEC §2, дублирование не скрывается.
- Знаки в тесте: левый — `sign=True`, остальные — `sign=False`;
  мутации невалидны по паттерну/экспоненте, знаковых ловушек нет.
  20/20 с первого прогона.
- GATE-3 strict остаётся `BLOCKER`: nonpositive-вариант, reversed,
  auto sub/mul/div, auto neg/neg, policy выбора F, связь с реальным
  `double`, IEEE/fenv/compiled открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 148
proof files           : 141 (Binary64AutomaticBinadeMixedSignAddition.lean)
toolchain claims      : 143 (142 + kernel.binary64_automatic_binade_mixed_sign_addition.v1)
live checkers/claims  : 166 / 166 (165 + 1)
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

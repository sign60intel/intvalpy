# C4-strict slice 53 — narrow audit (automatic-binade neg/neg subtraction, positive difference)

Дата: 2026-12-09.
Тип: третий slice семейства auto-binade для neg/neg (derived-F,
оба операнда negative, положительная разность, positive контейнеры).
Без witnessed cross-binade зеркала: свежая композиция сл.-12 ядра.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `a5e19ad` (slice 52, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64AutomaticBinadeNegativeSubtractionPositive.lean : new (fresh сл.-12 композиция по образцу сл. 19)
proofs/lakefile.toml                    : +root kernel.Binary64AutomaticBinadeNegativeSubtractionPositive
proofs/theorem_registry.json            : +1 теорема (159 → 160)
proofs/toolchain.json                   : +1 allowed claim (154 → 155)
proofs/theorem_manifest.json            : регенерация (160 теорем, 153 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_automatic_binade_negative_subtraction_positive_core.py : new (21 тест)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (130 → 131)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE53_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE53_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический набор),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–52 не тронуты (включая сл. 46 между сл. 25 и сл. 26 — см. N1).
KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Scope slice-53 определён чтением сл. 37/сл. 38: зеркалится несуществующая
  комбинация (оба negative, положительная разность) — честно
  зафиксирована как новая территория в SPEC §1/§4 и в registry
  `formal_statement`.
- Python-блок собран скриптом из блока сл. 25 с узким scope
  [slice25, slice46) + guard-ассёртами (первичный scope [slice25, slice26)
  отклонён: внутри лежит блок сл. 46; return-якорь сл. 25 с иным
  порядком ключей — учтён отдельным ассёртом); вставка — только новый
  блок (324+/0-).
- Запрещённые глобальные замены не применялись (урок сл. 17/18 и сл. 37).
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл: свежий (не дословный mirror — нет witnessed зеркала);
  собран скриптом из файла сл. 19 с заменами (header/docstring/имя/sign/
  conclude `-`); проверка локально: первая сборка УПАЛА
  (`linarith failed` — заключение унаследовало `+` из шаблона, т.е.
  формулировка была ложной; машина поймала); исправлено на `-`;
  итог `lake build ... exit 0 (4611 jobs)`, без
  `sorry`/`admit`/`axiom`/`unsafe`.
- Тестовый модуль сгенерирован из теста сл. 25 скриптом; CASES с
  mR > mL; F-значения: loop-F == witnessed-F по построению
  (проверяется фактом `output_exponent` в `test_facts_recompute`);
  nonpositive-тест построен swap'ом операндов (F/контейнеры не меняются)
  + zero-кейс; остаток проверен чтением. Первый прогон 20/21
  (negative-кейс нельзя строить прямым `witness_payload` — assert
  F-loop'а); исправлен генератор, перегенерировано — 21/21.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 160, proof files 153.
- Registry: 160 теорем, новая — с `external_hypotheses = []`,
  allowed axioms, non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно) и явной оговоркой об отсутствии
  witnessed-зеркала.
- Toolchain: 155 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (131) == workflow.
- Live checker'ов/claims: 178 / 178 (177 + 1).
- `conclusion`-токен
  `exact_automatic_binade_negative_positive_difference_enclosed_by_binary64_floor_ceil`
  уникален (ровно 1 вхождение в новом блоке).
- В новом блоке нет `inputs.get('output_exponent')`;
  `output_exponent_consistent` — 5 вхождений; `left_sign_positive` — 0
  вхождений.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64AutomaticBinadeNegativeSubtractionPositive (локально) : exit 0 (4611 jobs) [2-я попытка; 1-я упала честно]
focused unittest (5 модулей)    : Ran 223 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4854 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
21 тест (19 зеркальных + nonpositive + consistency) плюс 1
документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  `1 ≤ F ≤ 2045`, знаки (`true`/`true`), бит-паттерны, декоды, точная
  положительная разность `mR − mL`, scaled-диапазон разности магнитуд,
  positive контейнеры, оба неравенства.
- Derived-F — уровень чеккера (`F = down_bits[0]`);
  Lean — свежая композиция сл.-12 ядра — зафиксировано в SPEC §2.
- GATE-3 strict остаётся `BLOCKER`: auto neg/neg mul/div, policy
  выбора F, связь с реальным `double`, IEEE/fenv/compiled открыты
  (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 160
proof files           : 153 (Binary64AutomaticBinadeNegativeSubtractionPositive.lean)
toolchain claims      : 155 (154 + kernel.binary64_automatic_binade_negative_subtraction_positive.v1)
live checkers/claims  : 178 / 178 (177 + 1)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze (не двигается)
Level 3/4 closure-docs: НЕ ТРОНУТЫ
GATE-3 strict         : BLOCKER (без изменений)
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
(local lake build exit 0 со 2-й попытки после честного исправления; полный IntvalpyKernel — CI-оракул)
```

Slice принят к push. Дальше: CI-оракул на 3 ОС. Level 3/4 не объявляется.

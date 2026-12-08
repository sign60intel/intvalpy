# C4-strict slice 27 — narrow audit (mixed-sign addition nonpositive)

Дата: 2026-12-08.
Тип: двадцать седьмой slice строгого пути C4 (nonpositive sum,
left-negative orientation). Аналог slice 8 в разных бинадах.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `596ad0d` (C4-strict slice 26, LEAN_VERDICT_GREEN на 3 ОС с
первой попытки).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64CrossBinadeMixedSignAdditionNonpositive.lean : new (мост slice 20 + ядро slice 12)
proofs/lakefile.toml                    : +root kernel.Binary64CrossBinadeMixedSignAdditionNonpositive
proofs/theorem_registry.json            : +1 теорема (133 → 134)
proofs/toolchain.json                   : +1 allowed claim (128 → 129)
proofs/theorem_manifest.json            : регенерация (134 теоремы, 127 файлов)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + registry
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_cross_binade_mixed_sign_addition_nonpositive_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (104 → 105)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE27_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE27_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия/добавления non-claims (39, канонический
набор — побайтово равен наборам slices 15/16/19–26), изменений
stage/status, freeze-tag, Level 3/4 closure-документов. Slices 1–26
не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в индексе нет.
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Lean-файл проверен локально
  (`lake build kernel.Binary64CrossBinadeMixedSignAdditionNonpositive`,
  exit 0, 4611 jobs, без `sorry`/`admit`/`axiom`/`unsafe`).
- Тестовый модуль сгенерирован из теста slice 20 скриптом; две ошибки
  генерации пойманы тестами и исправлены (см. N5).

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 134, proof files 127.
- Registry: 134 теоремы, новая — с `external_hypotheses = []`,
  allowed axioms и non-empty `excluded_claims` (39 токенов, порядок =
  spec, проверено программно).
- Toolchain: 129 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (105) == workflow.
- Live checker'ов/claims: 152 / 152 (151 + 1).
- `conclusion`-токен
  `exact_cross_binade_mixed_sign_nonpositive_sum_enclosed_by_binary64_floor_ceil`
  уникален.

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64CrossBinadeMixedSignAdditionNonpositive (локально) : exit 0 (4611 jobs)
focused unittest (5 модулей)    : Ran 196 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 4304 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: ожидаются те же 4 Stage 5 native-attestation. Новый модуль:
20 тестов (19 зеркальных + zero-boundary) плюс 1 документационный.

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E1/E2/F`,
  знаки, бит-паттерны, декоды, точная неположительная сумма,
  `scaled_nonneg`/`scaled_le` для разности магнитуд (рациональные
  `Fraction`-пересчёты), sign-flipped контейнеры, оба неравенства.
- Нулевой кейс исключён механически: равенство магнитуд возможно лишь
  same-binade (доказательство через significand-ratio в SPEC §2);
  `test_zero_sum_is_rejected` фиксирует: `sum_nonpositive_holds is True`,
  но `scaled_nonneg is False` → reject. Ноль остаётся доменом slice 6.
- По ходу генерации теста: (а) три использования `magnitude_sum`
  внутри `components` не были переименованы — поймано 18 ошибками
  (`NameError`, свидетели не строились); (б) блок мутаций не заменился
  (тихая незамена без assert) — поймано 1 падением: валидный
  `bits(521, 0, sign=True)` проходил как «wrong exponent», т.к. E1=521.
  Оба исправлены; после фиксов — 20/20.
- Подмены `Fraction(−1, 2)` genuine (истинная сумма базового кейса
  `−2^-503`).
- GATE-3 strict остаётся `BLOCKER`: reversed nonpositive суммы,
  automatic policy F, связь с реальным `double`, IEEE/fenv/compiled
  открыты (см. SPEC §3).
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 134
proof files           : 127 (Binary64CrossBinadeMixedSignAdditionNonpositive.lean)
toolchain claims      : 129 (128 + kernel.binary64_cross_binade_mixed_sign_addition_nonpositive.v1)
live checkers/claims  : 152 / 152 (151 + 1)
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

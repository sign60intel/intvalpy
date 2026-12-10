# C4-strict slice 63 — narrow audit (mixed-sign zero sum, G7b)

Дата: 2026-12-10.
Тип: восьмой slice G-кластера (C4-остаток, ячейка G7b по
`proofs/C4_COVERAGE_MAP.md`): orientation-free same-binade mixed-sign
zero-sum, закрытие C4-остатка карты.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).
Baseline: `17c0a03` (slice 62, CI 3/3).

## 1. Diff под аудитом

```text
proofs/kernel/Binary64MixedSignZeroSum.lean : new (orientation-free mixed-sign zero sum)
proofs/lakefile.toml                    : +root kernel.Binary64MixedSignZeroSum (после сл.-62)
proofs/theorem_registry.json            : +1 теорема (169 → 170)
proofs/toolchain.json                   : +1 allowed claim (164 → 165)
proofs/theorem_manifest.json            : регенерация (170 теорем, 163 файла)
doc/generate_proof_specs.py             : +section
doc/src/proof_specs.rst                 : регенерация
intvalpy/kernel/proof_carrying.py       : claim/spec/facts/checker + mixed-shape helper + claim-def + __all__ + registry-mapping
intvalpy/kernel/__init__.py             : экспорт 4 символов
test/test_binary64_mixed_sign_zero_sum_core.py : new (20 тестов)
test/test_generated_proof_specs.py      : +документационный контракт
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1 (140 → 141)
test/test_theorem_manifest.py           : EXPECTED_CLAIMS +1 (+spec_map +1)
test/test_trusted_base.py               : expected claims +1
.github/workflows/proof.yml             : proof matrix +1 модуль
proofs/C4_STRICT_SLICE63_SPEC.md        : spec (new)
proofs/C4_STRICT_SLICE63_AUDIT.md       : этот файл (new)
```

НЕТ: `verified`-ID, снятия non-claims (состав 39 зафиксирован в SPEC §3),
изменений stage/status, freeze-tag, Level 3/4 closure-документов.
Slices 1–62 не тронуты. KernelMathlib НЕ тронут.

## 2. N1 — diff и чистое дерево

- Проектное решение G7b зафиксировано в SPEC §2: orientation-free
  same-binade форма, один claim на обе ориентации; cross/auto
  exact-zero подслучаи остаются отвергнутыми их собственными формами.
- Lean-файл написан вручную; case split по `left.sign`, знак правого
  выводится из `left.sign ≠ right.sign`; сборка локально
  (`lake build kernel.Binary64MixedSignZeroSum`, exit 0, 4613 jobs,
  без `sorry`/`admit`/`axiom`/`unsafe`).
- Python-блок вставлен одним куском перед заголовком сл. 7; добавлен
  private helper `_binary64_mixed_bits_shape` (sign Bool + exponent +
  mantissa); claim-def/`__all__`/registry-mapping — точечными правками.
- `git diff --check` — exit 0 (проверяется перед коммитом).
- Python-код менялся → dev-venv обновлён копией двух pure-Python файлов.
- Тестовый модуль написан по образцу сл. 6: обе ориентации, mixed-shape
  парсинг, same-sign rejection; 20/20 с первого прогона.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + `--check` → current; stage `stage6` / status
  `scoped_only` не тронуты; теорем 170, proof files 163.
- Registry: 170 теорем, новая — с `external_hypotheses = []`, allowed
  axioms и non-empty `excluded_claims` (39 токенов, порядок = spec,
  проверено программно).
- Toolchain: 165 allowed claims, mathlib rev untouched.
- Docs: `--check` current. `PROOF_MODULES` (141) == workflow.
- Live checker'ов/claims: 188 / 188 (187 + 1).

## 4. N4 — replay

```text
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
lake build Binary64MixedSignZeroSum (локально) : exit 0 (4613 jobs)
focused unittest (5 модулей)    : Ran 232 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 5062 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

## 5. N5 — честность

- Все гипотезы Lean-теоремы рационально проверяемы: `E`, знаки
  (ровно один negative), bit-паттерны, magnitude/signed-декоды,
  равенство мантисс, нулевая сумма, канонический zero-контейнер
  `(0, 0)`, `kind = 'zero'`, `decodeSubnormal`-значения, оба
  неравенства — точные `Fraction`/`bool`-пересчёты.
- Алгебра: `(−mL) + mL = 0` и `mL + (−mL) = 0` при равных экспоненте и
  мантиссе; `decodeSubnormal {sign:=false, exponent:=0, mantissa:=0} = 0`.
- Orientation-free statement честен: сложение коммутативно; claim
  покрывает обе ориентации, что явно зафиксировано в SPEC §2.
- Cross/auto mixed-add формы не расширены: exact-zero подслучай там
  по-прежнему отвергается `scaled_nonneg`; это записано в SPEC §2/§4.
- Signed-zero семантика вне slice (`signed_zero_semantics` — non-claim);
  модель хранит только `Bool`/натуральные поля, `−0` не различается.
- GATE-3 strict остаётся `BLOCKER`: automatic policy F, связь с реальным
  `double` (C5 `OPEN`), Level 3/4 closure открыты.
- НЕ заявлены: зелёность CI, IEEE-754/compiled/fenv, Level 3/4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 170
proof files           : 163 (Binary64MixedSignZeroSum.lean)
toolchain claims      : 165 (164 + kernel.binary64_mixed_sign_zero_sum.v1)
live checkers/claims  : 188 / 188 (187 + 1)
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

Slice принят к push. GATE-3 strict НЕ пройден этим slice. C4-остаток
карты (G1–G7b) закрыт; Level 3/4 не объявляется без отдельного решения
владельца.

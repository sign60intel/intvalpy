# WP-L4-1 slice 20 — narrow audit (legacy inventory + tripwire)

Дата: 2026-12-01.
Тип: технический replay + механический подсчёт (не proof, не review).
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6), WP-L4-2 шаг 2 (после slice 19).

## 1. Diff под аудитом

```text
proofs/WP_L4_2_LEGACY_INVENTORY.md : new (классификация P1/P2/W/H/N)
proofs/WP_L4_1_SLICE20_SPEC.md     : spec (new)
test/test_legacy_witness_marking.py : new (tripwire, 6 тестов, 53-й модуль suite)
.github/workflows/proof.yml        : +1 модуль (стало 53)
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
```

НЕТ: production-кода, Lean, registry (89), toolchain, manifest, status/stage,
freeze-tag, fingerprint, `library_sha256`, новых claim ID, `verified`,
Windows, Level 3/4 wording. Diff — только документы и тесты.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов в diff не входят.
- Dev-venv переустановлен из исходника после slice 19 (`--no-deps`); пины и
  attested artifact не тронуты.

## 3. Инвентаризация (метод)

Полный обход публичного `ip`-дерева (рекурсия с защитой от циклов, глубина 4):
242 класса. Классификация — только по месту определения `is_certified` в MRO
(`property` в `__dict__` vs AnnAssign), без чтения семантики:
P1 = 20 checker-backed свойств, P2 = 15 предикатных свойств,
F = 79 plain полей. Перекрёстная проверка тремя независимыми подсчётами
(AST по исходникам, runtime-walk, co_names-анализ свойств); расхождения
разобраны: 4 AST-ложноположительных (нет такого атрибута в runtime) +
1 property-shadowing (`SchultzIterationResult` — P2, не F).

Дополнительно проверено перебором: ни один F-класс не имеет атрибута `claim`,
т.е. ни один не может попасть в trusted-base dispatch (ключуется claim-строками).

## 4. N4 — replay

```text
test_legacy_witness_marking        : Ran 6 tests — OK
test_proof_ci_workflow_contract    : Ran 16 tests — OK
manage_theorem_manifest --check    : current (без изменений)
generate_proof_specs --check       : current (без изменений)
полный unittest (installed wheel, чистый cwd) : Ran 3348 tests — OK (skipped=4)
```

По пути поймана и исправлена собственная опечатка в pinned-списке
(`OmegaLowerBoundResult` вместо `OmegaLowerBoundCertificate`) — tripwire
сработал как задумано: несоответствие множеств роняет тест с точным diff.
Зафиксировано здесь, а не заметено.

## 5. N5 — честность границ

- Инвентарь — снимок, не доказательство полноты data-flow: поштучный аудит
  чтений всех 79 H-флагов как финальных вердиктов — за пределами slice;
  критичные пути 8 семейств проверены (все P1) + единственная живая
  theorem-контрактная сборка (`proof_pipeline` → Krawczyk) зафиксирована.
- Массовых docstring-правок НЕ делалось сознательно: выборочная проверка
  показала честную маркировку в рискованных местах (hansen witness-only +
  тест; Rohn enclosure note; legacy PSS/PPS "returns only"; Gauss-Seidel
  "external estimate"; NotWorse без is_certified); blanket-ярлыки рискуют
  неверно описать точные пересчёты. Точечные правки — отдельными решениями.
- Не заявлены: Level 3/4 статусы, Windows, verified, conformance.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 / proof files 81
toolchain claims      : 84 (без изменений)
fingerprint           : без изменений
proof modules         : 53 (был 52)
live checkers/claims  : 107 / 107 (без изменений)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN
```

Slice 20 принят. RAG-переиндексация пропущена (MCP-процесс недоступен) —
наверстать пакетно при восстановлении. Следующий шаг — slice 21:
встраивание контрактов в живые API (дизайн — от инвентаря: единственный живой
путь сегодня — proof_pipeline → Krawczyk). Level 4 не объявляется.

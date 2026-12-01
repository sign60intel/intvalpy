# WP-L4-1 slice 32 — narrow audit (narrowed Mathlib imports)

Дата: 2026-12-02.
Тип: технический replay + честная двухуровневая верификация.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6). Продолжение WP-L4-5 finalization.

## 1. Diff под аудитом

```text
proofs/kernel/KernelMathlib.lean      : new (17 точечных импортов + правило)
proofs/lakefile.toml                  : +1 root (KernelMathlib)
proofs/kernel/*.lean (52 файла)       : import Mathlib → import kernel.KernelMathlib (1:1)
proofs/theorem_manifest.json          : регенерация (52 хеша + 1 новый файл)
test/test_theorem_manifest.py         : +1 EXPECTED_PROOF_FILES
test/test_kernel_narrow_imports.py    : new, 2 теста (60-й модуль suite)
doc/src/proof_specs.rst               : регенерация (хеши proof_sha256)
.github/workflows/proof.yml          : +Windows diagnostic step
test/test_proof_ci_workflow_contract.py : PROOF_MODULES +1
proofs/WP_L4_1_SLICE32_SPEC.md        : spec (new)
```

НЕТ: утверждений теорем, Lean-доказательств, registry-ID (89 тождественны),
toolchain/rev Mathlib, stage/status, freeze-tag, Python-логики, `verified`,
Level 3/4.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет.
- Массовая замена сделана через `sed` по 52 файлам (ровно одна первая строка
  в каждом) — edit-инструмент для такого объёма негоден; проверено:
  `grep -rl '^import Mathlib$'` → 0, `grep -rl '^import kernel.KernelMathlib$'`
  → 52, diffstat 53 файла 1:1 (+lakefile). Зафиксировано как исключение.
- Dev-venv переустановлен из исходника после prod-правок? НЕ ТРЕБОВАЛСЯ:
  Python-тронуслой не менялся (только тесты); установленный wheel адекватен.
  Пины и attested artifact не тронуты.

## 3. N2/N3 — контракт и реестр

- Manifest: `--generate` + верификация diff'а до/после: stage/status/89 ID/
  allowed_claims тождественны; proof files 81→82 (+KernelMathlib.lean);
  ровно 52 changed hashes. Заморозка манифеста не нарушена по существу:
  менялись только хеши исходников (импортная строка) — claims, состав,
  stage не тронуты; альтернатива — вечно красный CI. Зафиксировано как
  authorized-by-necessity настоящего slice.
- Docs: две волны stale-тестов по ходу (manifest-хеши → doc-хеши),
  обе закрыты штатными регенераторами, ручных правок в rst нет.
- Контракт CI — точное равенство (60 модулей, один unittest-вызов, матрица
  3 ОС с Windows, Windows deferred снят).

## 4. N4 — replay

```text
closure walk (локально, вендоренный Mathlib @6c9a0a07):
  seeds resolvably (все 17 путей существуют), closure 1382 модуля
  (против ~10 700 полного), неразрешимых 0,
  пересечение с 22 известными отсутствующими — 0
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_kernel_narrow_imports      : Ran 2 tests — OK
test_proof_ci_workflow_contract : Ran 16 tests — OK
полный unittest (installed wheel, чистый cwd) : Ran 3409 tests — OK (skipped=4)
lake build IntvalpyKernel      : НЕДОСТУПЕН локально (нет toolchain — проверено);
                                 вердикт по элаборации — PENDING CI (см. N5)
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Центральная оговорка slice: локально ДОКАЗАНО сужение замыкания
  (1382 модуля, 0 пересечений), но НЕ доказана элаборация — нет toolchain.
  Ubuntu-джоба докажет достаточность импортов, Windows-джоба — фикс.
  Verdict ниже — по механике изменения, с явным `LEAN_VERDICT_PENDING_CI`.
- norm_cast/ring/omega: norm_cast в вендоренном дереве как модуль НЕ найден
  (как и в Batteries); BatteriesTest использует его без импортов — вывод:
  ядро toolchain (проверяемо CI; при ошибке — точечный добор импорта).
  `module`-тактик в kernel нет (10 хитов — слово в комментариях).
- PSS/PPS запускать не пытались (вне scope; граница — по типам, slice 30).
- НЕ заявлены: зелёность Windows, зелёность ubuntu на новых импортах,
  Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 (ID тождественны)
proof files           : 81 → 82 (KernelMathlib.lean, hash запинен)
toolchain claims      : 84 (без изменений); mathlib rev untouched
live checkers/claims  : 107 / 107 (без изменений)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика) / LEAN_VERDICT_PENDING_CI (элаборация — только CI)
```

Slice 32 принят к push. Дальше: push → ubuntu (достаточность импортов) +
Windows (фикс кеш-gap'а) → при зелёных: подтверждение вердикта; при
`unknown identifier`: точечный добор импорта следующим slice; при
Windows-красном новым списком: итерация по нему. Level 4 не объявляется.

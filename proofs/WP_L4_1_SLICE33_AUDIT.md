# WP-L4-1 slice 33 — narrow audit (targeted seed additions)

Дата: 2026-12-02.
Тип: технический replay + точечный добор по CI-ошибкам run 46765582123.
Схема: `NARROW_AUDIT_SCHEME.md` (N1–N6).

## 1. Diff под аудитом

```text
proofs/kernel/KernelMathlib.lean : +9 seed'ов (Field.Power, Finset.Max,
                                     7 Analysis.SpecialFunctions)
proofs/theorem_manifest.json      : регенерация (хеш KernelMathlib.lean)
doc/src/proof_specs.rst           : регенерация (хеш KernelMathlib.lean)
proofs/WP_L4_1_SLICE33_SPEC.md    : spec (new)
```

НЕТ: доказательств, утверждений, registry-ID (89 тождественны),
toolchain/rev, stage/status, Python-логики, `verified`, Level 3/4.
Lakefile roots и 52 замены slice 32 не тронуты.

## 2. N1 — diff и чистое дерево

- `git diff --check` — exit 0. Build-артефактов нет (walk-скрипт в /tmp).
- Одна аварийная починка запуска: doc-генератор был вызван из cwd репо и
  упал на затенении исходниками (`interval_arithmetics` — штатный эффект
  запуска вне чистого cwd, не регрессия); перезапуск из чистого cwd —
  штатно. Зафиксировано.
- Один ложный прогон сьюта (179 тестов/154 ошибки) — артефакт конкурентной
  записи manifest'а во время regen; повторный чистый прогон — 3409 OK.

## 3. N2/N3 — контракт и реестр

- Manifest `--generate` + ручная верификация diff'а: только хеш
  KernelMathlib.lean; stage/status/89 ID/allowed_claims тождественны.
- Docs: stale → штатная регенерация, ручных правок нет.
- Closure re-walk после всех 9 seed'ов: 1926 модулей, неразрешимых 0,
  пересечение с 22 известными отсутствующими — 0.

## 4. N4 — replay

```text
closure walk (вендоренный Mathlib @6c9a0a07) : 1926 модулей / 0 неразрешимых /
  пересечение с 22 известными отсутствующими — 0
  (InfiniteSum-модули транзитивно уже были в замыкании;
  прямой импорт нужен именно для нотаций)
manage_theorem_manifest --check : current (exit 0)
generate_proof_specs --check    : current (exit 0)
test_kernel_narrow_imports      : OK (в полном сьюте)
полный unittest (installed wheel, чистый cwd) : Ran 3409 tests — OK (skipped=4)
lake build IntvalpyKernel       : НЕДОСТУПЕН локально — вердикт PENDING CI
```

Skip'ы: те же 4 Stage 5 native-attestation.

## 5. N5 — честность

- Каждый seed замаплен на конкретную CI-ошибку или пре-маппинг использования:
  Field.Power → zpow-positivity (точная строка атрибута найдена);
  Finset.Max → min'/max' (def строка найдена); 7 Analysis — пре-маппинг
  7 witness/transfer-файлов (других Mathlib-зависимостей у них нет).
  Слепых добавлений «на всякий случай» нет.
- Открытый пункт на момент написания (потом разобран по логам run 2):
  `ElementaryTransfer.lean:26:14: Type mismatch` — оказался каскадом
  нерesolved `Real.*` имён (полный текст из `errors/`: десятки Unknown
  identifier + Type mismatch как следствия); покрывается Analysis-seeds.
  Отдельно разобран `∑'`-парсинг (см. spec §1 п.4).
- Наблюдена транзиентная флейка коллекции unittest (179 тестов/154 ошибки
  сразу после regen в одной цепочке; повторный чистый прогон — 3409 OK
  дважды). Механика не установлена; контролём служит повторный прогон.
  В CI (изолированный раннер) не ожидается.
- НЕ заявлены: зелёность ubuntu/Windows, Level 4.

## 6. N6 — governance

```text
manifest stage/status : stage6 / scoped_only; theorems 89 (ID тождественны)
proof files           : 82 (KernelMathlib.lean; хеш обновлён)
toolchain claims      : 84 (без изменений); mathlib rev untouched
live checkers/claims  : 107 / 107 (без изменений)
verified IDs added    : 0
freeze-tag            : stage6-scoped-only-freeze → 1171aa5 (не двигается)
Level 3 closure-docs  : НЕ ТРОНУТЫ
```

## 7. Verdict

```text
AUDIT_CLEAN (механика + маппинг) / LEAN_VERDICT_PENDING_CI
```

Slice 33 принят к push. Дальше: ubuntu-джоба — оракул (зелень либо новые
имена/классы ошибок) + полный текст ElementaryTransfer-ошибки от владельца.
Level 4 не объявляется.

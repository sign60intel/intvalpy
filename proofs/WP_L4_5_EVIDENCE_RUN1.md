# WP-L4-5 — evidence run 1 (3-OS proof job on slice 31)

Дата: 2026-12-02 (CI run 2026-12-01/02).
SHA: `1e10247` (WP-L4-5 slice 31: Windows return).
Run: https://github.com/sign60intel/intvalpy/actions/runs/46675076138
Тип: техническая evidence-запись, не аудит и не verdict. Фиксирует наблюдаемые
факты для DoD-пункта «authenticated cross-platform CI» и критерия A2/A6.

## 1. Исходы по ОС

```text
ubuntu-latest  : GREEN (Proof tests passed; владелец: "ubuntu succesfull")
macos-latest   : GREEN (Proof tests passed; job 142740553486; очередь ~13 мин
                 на занятый пул shared-раннеров — ожидание инфраструктуры,
                 не отказ)
windows-latest : RED (шаг "Compile machine-checked kernel slice":
                 lake build IntvalpyKernel; до Python-сьюта не дошло)
```

## 2. Сигнатура Windows-отказа (дословно из лога)

```text
error: kernel/<Module>.lean:1:0: failed to read file
  'D:\a\intvalpy\intvalpy\proofs\.lake\packages\mathlib\.lake\build\lib\lean\Mathlib\Tactic\...olean(.private|.server)'
```

Затронуты ~30 kernel-модулей (OettliCore, SolverContractCore, все
Binary64*/RationalWitness, решёточные/арифметические ядра и др.); все отказы —
чтение отсутствующих Mathlib-олеанов (tactic-боковики `.private`/`.server`),
ни одного отказа по содержанию собственных файлов (свои модули — `Built`/`Ran`).

## 3. Классификация

- Класс отказа — тот же, что run 46548174310 (зафиксирован в
  `WINDOWS_PROOF_DEFERRED.md` §2 до SUPERSEDED): неполнота Mathlib-кеша
  (`lake exe cache get`) именно на Windows. Окружение/кеш, НЕ теоремы, код,
  манифест или спеки.
- Достигнутый прогресс сборки (до [18442] целей, большинство своих модулей
  собраны) подтверждает: content корректен, не хватает только чужих
  артефактов кеша.
- Двухплатформенное scoped evidence (D7, Ubuntu+macOS) настоящим run'ом
  подтверждено заново: обе джобы зелёные на финальном SHA.

## 4. Следствия

- DoD-пункт «authenticated cross-platform CI зелёный» остаётся ОТКРЫТЫМ
  (нужны 3 зелёные; есть 2).
- Windows proof evidence отсутствует; scoped-заявления (D7, stage6/scoped_only)
  не затронуты; strict 3-ОС не достигнут.
- Ничего из настоящего run'а не меняет Lean/registry/toolchain/manifest/
  status/stage/fingerprint.

## 5. Дальше (решение владельца, criterion A6)

- Вариант (a): явное повторное отложение Windows новым решением с причинами
  (deferral-документ, DoD-пункт остаётся открытым, Level 4 без 3-ОС
  не объявляется).
- Вариант (b): одна bounded попытка чинки кеша (докачка/фолбэк-сборка
  недостающих olean) — каждая попытка стоит часы CI; 6h-лимит остаётся риском.
- Молчание недопустимо: настоящий документ фиксирует факт, решение — отдельно.

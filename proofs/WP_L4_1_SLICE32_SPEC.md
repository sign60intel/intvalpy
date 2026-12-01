# WP-L4-1 slice 32 — narrowed Mathlib imports for the kernel (spec)

Дата: 2026-12-02.
Baseline: `bf1244f` (WP-L4-5 evidence run 1: Ubuntu+macOS GREEN, Windows RED).
Триггер: evidence run 1 — Windows падает на чтении отсутствующих
Mathlib-олеанов (класс run 46548174310, окружение/кеш, не контент).

## 1. Диагноз (измерен локально, не предположён)

52 из 81 kernel-файлов делают `import Mathlib` целиком → `lake build`
требует всё замыкание ~10 700 целей, включая каждый тактик/линтер с
cache-gap'ами. Все отсутствующие на Windows файлы из лога run 1 —
tactic/linter/геометрические углы (`Tactic.Inclusion`, `ITauto`,
`Linter.FindDeprecations`, `ModCases`, `NormNum` sidecars, `Goursat`,
`Predictable`, ...), ни одного базового алгебраического модуля.
Наши доказательства используют: simp/omega/decide/ext/congr (ядро Lean),
linarith/ring/norm_num/positivity/field_simp/gcongr (фронтенды),
norm_cast (ядро — в вендоренном дереве определения нет, в BatteriesTest
используется без импортов), Finset-суммы, Int.floor/ceil, Rat.floor,
List.mergeSort. Exotic-зависимостей нет.

## 2. Что меняется

- Новый файл `proofs/kernel/KernelMathlib.lean`: ровно 17 точечных импортов
  (6 tactic-фронтендов + 11 data-модулей; все пути проверены существованием
  на пине `6c9a0a07`), + docstring с правилом «никаких `import Mathlib`
  в kernel-файлах». В `lakefile.toml` добавлен в roots.
- `import Mathlib` → `import kernel.KernelMathlib` в 52 файлах (механическая
  замена одной первой строки; семантика файлов не тронута).
- Локальная проверка замыкания (скрипт, не коммитится): 1382 модуля против
  ~10 700; пересечение с 22 известными отсутствующими — 0; неразрешимых — 0.
- Диагностический Windows-only шаг в `proof.yml` после `cache get`: счётчик
  скачанных olean + проба дюжины известных отсутствующих файлов (остаётся
  навсегда — следующий красный run сразу различает кэш/контент).

## 3. Верификация (честно двухуровневая)

- Локально: closure walk (1382 / 0 / 0) + полный python-сьют зелёный
  (Lean-правки Python не касаются).
- Lean-элаборация — только в CI (локального toolchain нет, проверено):
  ubuntu-джоба доказывает корректность суженных импортов;
  Windows-джоба доказывает фикс. Аудит фиксирует это явно как
  `LEAN_VERDICT_PENDING_CI`, не как чистый PASS.

## 4. Что slice НЕ делает

- НЕ меняет утверждения теорем, Lean-доказательства, registry (89),
  toolchain (84), manifest, status/stage, freeze-tag, fingerprint, Python.
- НЕ обновляет rev Mathlib (pin untouched). НЕ трогает Level 3 closure-документы.
  НЕ открывает ничего, кроме сужения импортов. НЕ объявляет Level 4.
- Если ubuntu покраснеет на `unknown identifier` — это ожидаемая итерация
  (маппинг идентификатор→модуль по вендоренному дереву, следующий push).

## 5. Ожидаемо

- ubuntu/macOS: зелёный build + зелёный сьют (импортов достаточно).
- Windows: зелёный build (дыры обходятся) + зелёный сьют — либо новый
  конкретный список отсутствующих (вторая итерация), либо 6h-лимит
  (тогда вопрос уже не к импортам).

# C4-strict slice 40 — CI deviation record (accepted 2/3, windows pending)

Дата: 2026-12-08.
Slice: `4f2ca64` (C4-strict slice 40: cross-binade neg-neg division).

## Факты CI

- Tests `48102501447`: success (`headSha 4f2ca64` = HEAD).
- Proof `48102501483` на момент приёма: `ubuntu-latest` success,
  `macos-latest` success, `windows-latest` in_progress.
- Приём произведён на основании 2/3 OS (ubuntu + macos) по решению
  владельца — не ждать windows-раннер, переходить к slice-41.

## Поглощение отклонения (closure, 3/3)

- Финальный итог `48102501483`: `completed/success`, все три джоба
  (`ubuntu`, `macos`, `windows`) — success, `headSha 4f2ca64` совпадает.
  Watcher: `✓ Complete job`, `Proof tests on ubuntu-latest: .github#2`
  (аннотация только про Node.js 20 deprecation).
- Отклонение «2/3» ПОГЛОЩЕНО: slice 40 зелёный на 3 OS + Tests 3/3.
  Зелёность macOS для slice 39 по-прежнему НЕ заявлена (отдельная запись).

## Решение владельца

Slice 40 ПРИНЯТ при 2/3 OS + Tests на основании:
ubuntu/macos-исполнения полного proof-сьюта на том же `headSha`.
Отклонение от правила «3 OS» — сознательное, разовое.
Кодовых ошибок нет: зелёные джобы — на том же `headSha`.

## Последствия

- Зелёность windows для slice 40 НЕ заявлена до завершения джоба.
- GATE-3 strict остаётся `BLOCKER` (без изменений).
- Stage/status `stage6`/`scoped_only`, freeze-tag, `verified`-ID —
  без изменений.
- Если поздний windows-джоб позеленеет, эта запись считается поглощённой
  (факт 3/3 фиксируется отдельно по `gh run view`).
  → Наступило: см. раздел «Поглощение» выше.
- Фоновый `gh run watch` Proof-прогона завершён итогом success 3/3.

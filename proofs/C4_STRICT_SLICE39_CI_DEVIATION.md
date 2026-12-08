# C4-strict slice 39 — CI deviation record (macOS infra-blocked, accepted 2/3)

Дата: 2026-12-08.
Slice: `9cf4c95` (C4-strict slice 39: cross-binade neg-neg multiplication).

## Факты CI

- Tests `48087288980`: success (`headSha 9cf4c95...` = HEAD).
- Proof `48087289206`: `ubuntu-latest` success, `windows-latest` success
  (все 13 шагов, включая compile kernel slice и proof-carrying suite),
  `macos-latest` — 3 отмены подряд ДО старта шагов.
- Причина отмен (аннотации job): «The job was not acquired by Runner of
  type hosted even after multiple attempts» + «Due to capacity constraints,
  jobs targeting macOS arm64 runners may experience longer queue times».
  Ретраев выполнено: 3 (`gh run rerun --failed`, только macOS job).
  Кодовых ошибок нет: тот же `headSha` зелёный везде, где раннеры были.

## Решение владельца

Slice 39 ПРИНЯТ при 2/3 OS + Tests на основании:
ubuntu/windows-исполнения полного proof-сьюта на том же `headSha`.
Отклонение от правила «3 OS» — сознательное, разовое, только по
инфра-причине (ни одного выполненного macOS-шага к отмене не привело).

## Последствия

- Зелёность macOS для slice 39 НЕ заявлена.
- GATE-3 strict остаётся `BLOCKER` (без изменений).
- Stage/status `stage6`/`scoped_only`, freeze-tag, `verified`-ID —
  без изменений.
- Если поздний macOS-реран позеленеет, эта запись считается поглощённой
  (факт 3/3 фиксируется отдельно по `gh run view`).

# C4-strict slice 41 — CI deviation record (macOS infra-cancelled, accepted 2/3)

Дата: 2026-12-08.
Slice: `534b416` (C4-strict slice 41: automatic-binade mixed-sign
addition, positive result).

## Факты CI

- Tests `48107279485`: success (`headSha 534b416...` = HEAD).
- Proof `48107279134`: `ubuntu-latest` success, `windows-latest` success,
  `macos-latest` — cancelled ДО старта шагов (0 executed steps,
  ~15 мин в очереди: `started 16:32:53 → completed 16:47:55`).
- Тот же runner-capacity паттерн, что у slice 39 (очередь macOS arm64
  без захвата раннером). Кодовых ошибок нет: тот же `headSha` зелёный
  на ubuntu/windows + Tests.

## Решение владельца

Slice 41 ПРИНЯТ при 2/3 OS + Tests на основании:
ubuntu/windows-исполнения полного proof-сьюта на том же `headSha`.
Отклонение от правила «3 OS» — сознательное, разовое, только по
инфра-причине (ни одного выполненного macOS-шага к отмене не привело).

## Последствия

- Зелёность macOS для slice 41 НЕ заявлена.
- GATE-3 strict остаётся `BLOCKER` (без изменений).
- Stage/status `stage6`/`scoped_only`, freeze-tag, `verified`-ID —
  без изменений.
- Если поздний macOS-реран позеленеет, эта запись считается поглощённой
  (факт 3/3 фиксируется отдельно по `gh run view`).

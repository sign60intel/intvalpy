# C4-strict slice 59 — CI deviation record (macOS infra-cancelled, accepted 2/3)

Дата: 2026-12-09.
Slice: `a09ef67` (C4-strict slice 59 / G4: same-binade positive division).

## Факты CI

- Tests `48324384979`: success (`headSha a09ef67...` = HEAD).
- Proof `48324385212`: `ubuntu-latest` success, `windows-latest` success,
  `macos-latest` — cancelled ДО старта шагов (0 executed steps,
  ~15 мин в очереди: `started 14:29:08 → completed 14:44:10`).
- Тот же runner-capacity паттерн, что у slices 39/41/42 (очередь macOS
  arm64 без захвата раннером). Кодовых ошибок нет: тот же `headSha`
  зелёный на ubuntu/windows + Tests, плюс локальные `lake build`
  (4611 jobs) и полный unittest (4979 OK).
- Targeted rerun отменённой macOS-джобы не выполнен (решение владельца —
  принять 2/3 и идти дальше, как в сл. 39/41/42).

## Решение владельца

Slice 59 ПРИНЯТ при 2/3 OS + Tests на основании:
ubuntu/windows-исполнения полного proof-сьюта на том же `headSha`.
Отклонение от правила «3 OS» — сознательное, разовое, только по
инфра-причине (ни одного выполненного macOS-шага к отмене не привело).

## Последствия

- Зелёность macOS для slice 59 НЕ заявлена.
- GATE-3 strict остаётся `BLOCKER` (без изменений).
- Stage/status `stage6`/`scoped_only`, freeze-tag, `verified`-ID —
  без изменений.
- Если поздний macOS-реран позеленеет, эта запись считается поглощённой
  (факт 3/3 фиксируется отдельно по `gh run view`).

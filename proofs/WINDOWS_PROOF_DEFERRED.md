# Windows proof verification deferral — SUPERSEDED (WP-L4-5 finalization)

> Статус: **SUPERSEDED 2026-12-01**. Триггер WP-L4-5 finalization сработал
> (exit WP-L4-4 `WP_L4_4_SCOPED_DONE` + явное разрешение владельца):
> `windows-latest` возвращён в матрицу `proof.yml` (slice 31),
> `DEFERRED_PROOF_OS` пуст. Подтверждение 2026-12-02: evidence run 2
> (run 46776259919, SHA `322fc48`) — Windows GREEN наравне с остальными.
> Ниже — историческая запись решения D7/deferral,
> сохранена без изменений ради трассируемости. Актуальный статус Windows —
> только по наблюдаемым CI-логам на 3 ОС.

Дата исходного решения: 2026-12-01.

## 1. Решение (историческое)

Windows-проверка в `.github/workflows/proof.yml` временно исключена из
рассмотрения до завершения Level 4. Решением **D7** F-04/C6 закрыт на
двухплатформенном authenticated evidence (Ubuntu+macOS). Это **не** расширяет
claim scope и **не** объявляет Level 3.

```text
proof.yml matrix   : ubuntu-latest, macos-latest
build_wheels.yml   : ubuntu-latest, windows-latest, macos-latest
Windows wheels     : продолжают собираться
Windows proof      : DEFERRED UNTIL LEVEL 4
F-04 / C6          : CLOSED_BY_D7 (Ubuntu+macOS, до Level 4)
GATE-5 scoped      : PASSED (proofs/GATE5_SCOPED_RECORD.md)
GATE-5 strict      : NOT PASSED
D6                 : ACCEPTED → manifest scoped_only (stage6)
Level 3            : НЕ ОБЪЯВЛЕН
```

## 2. Причина

`lake exe cache get` ускорил Linux и macOS, но на Windows кеш Mathlib не
покрывает все olean-файлы. Сборка `lake build IntvalpyKernel` падала при чтении
отсутствующего объекта:

```text
error: kernel/IntervalWidthAdditivity.lean:1:0:
  failed to read file
  '...\mathlib\.lake\build\lib\lean\Mathlib\LinearAlgebra\PiTensorProduct\DFinsupp.olean'
✖ [18341/18442] Building kernel.IntervalWidthAdditivity
```

Без кеша Windows собирал ~10 700 целей Mathlib и упирался в жёсткий лимит
GitHub Actions (6 часов). Оба сценария — ограничение CI/Windows-окружения, а не
ошибка теорем, кода или манифеста.

Подтверждающие логи:

```text
run 46445787181 (SHA 865ae46) : Windows cancelled на 6h лимите
run 46548174310 (SHA afa4c72) : Windows failed на отсутствующем Mathlib olean
```

## 3. Что изменено в контракте

`test/test_proof_ci_workflow_contract.py`:

```python
DEFERRED_PROOF_OS = frozenset({'windows-latest'})
DEFERRAL_DOC = 'WINDOWS_PROOF_DEFERRED.md'
```

`test_all_supported_platforms_are_covered` теперь требует:

1. proof matrix — подмножество wheel matrix;
2. отсутствовать может только платформа из `DEFERRED_PROOF_OS`;
3. при наличии deferral документ `WINDOWS_PROOF_DEFERRED.md` существует и
   содержит `Level 4`, `F-04`, `Level 3`.

Любое другое расхождение матриц по-прежнему валит тест. `build_wheels.yml`
не менялся, Windows-колёса продолжают собираться.

## 4. Границы claim

Это осознанное временное сужение scope проверки, зафиксированное явно:

- Windows proof evidence отсутствует;
- F-04/C6 закрыт решением D7 на двухплатформенном authenticated evidence;
  это не утверждение о проверенности Windows и не три ОС;
- GATE-5 scoped PASSED по D7, GATE-5 strict NOT PASSED;
- WP-9/D6 применён отдельно: `"stage6"/"scoped_only"`, без `verified`;
- manifest не заявляет Windows proof и не расширяет claim scope;
- `library_sha256`, ADR и attested Stage 5 artifact не менялись.

## 5. Как вернуть Windows на Level 4

1. Добавить `windows-latest` обратно в матрицу `proof.yml`.
2. Убрать `windows-latest` из `DEFERRED_PROOF_OS` в контракт-тесте.
3. Удалить этот документ или пометить его как `SUPERSEDED`.
4. Прогнать `proof.yml` на трёх ОС и получить зелёный Windows-лог.

До этого момента Windows не считается проверенным.

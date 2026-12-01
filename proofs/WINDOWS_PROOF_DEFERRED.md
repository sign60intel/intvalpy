# Windows proof verification deferred until Level 4

Дата: 2026-12-01.

## 1. Решение

Windows-проверка в `.github/workflows/proof.yml` временно исключена из
рассмотрения до завершения Level 4. Это **не** закрывает F-04/C6 и **не**
расширяет claim scope.

```text
proof.yml matrix   : ubuntu-latest, macos-latest
build_wheels.yml   : ubuntu-latest, windows-latest, macos-latest
Windows wheels     : продолжают собираться
Windows proof      : DEFERRED UNTIL LEVEL 4
F-04 / C6          : OPEN
GATE-5 strict      : NOT PASSED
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
- F-04/C6 остаётся OPEN, потому что для закрытия нужен зелёный proof job на
  всех трёх ОС;
- GATE-5 strict NOT PASSED;
- WP-9/D6 не применяется;
- manifest остаётся `"stage": "stage6"`, `"status": "declared"`, без `verified`;
- `library_sha256`, ADR и attested Stage 5 artifact не менялись.

## 5. Как вернуть Windows на Level 4

1. Добавить `windows-latest` обратно в матрицу `proof.yml`.
2. Убрать `windows-latest` из `DEFERRED_PROOF_OS` в контракт-тесте.
3. Удалить этот документ или пометить его как `SUPERSEDED`.
4. Прогнать `proof.yml` на трёх ОС и получить зелёный Windows-лог.

До этого момента Windows не считается проверенным.

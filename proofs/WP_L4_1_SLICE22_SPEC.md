# WP-L4-1 slice 22 — embedding theorem contracts into live APIs (spec)

Дата: 2026-12-01.
Baseline: `3f3ce16` (slice 21). Windows закрыт до финализации Level 4.
Настоящий slice — встраивание контрактов: единая точка входа
`theorem_contract_for(result)` от живого solver-результата до theorem
contract для всех 8 семейств. Lean/registry/toolchain/manifest НЕ меняются
(89/81, `stage6`/`scoped_only`, fingerprint прежний).

## 1. Проблема

После slice 21 построить контракт умеет только тот, кто знает нужный builder
или диспетчер И где лежит base certificate: 6 семейств отдают base cert
напрямую, а 2 — внутри конверта (`PreconditioningResult.certificate`,
`ProofCarryingRohnEnumeration.guarantee`). Встраивание = один вызов для всех.

## 2. Дизайн (без магии, без ломки API)

```python
def theorem_contract_for(result):
    # 1. claim результата напрямую в маппинге base → builder
    # 2. иначе .certificate с claim из маппинга (PreconditioningResult, ...)
    # 3. иначе .guarantee с claim из маппинга (Jansson enumeration, ...)
    # 4. иначе ValueError (не прячет ошибку в checker)
```

Правила безопасности:
- Выборка — ТОЛЬКО по claim из маппинга slice 21; неизвестное — ValueError.
- Функция НЕ доверяет результату: она лишь маршрутизирует; всё проверяет
  checker при последующем `.check()` (поддельный claim не проходит
  рекомпутацию).
- Контракты (у которых есть `.base_certificate`, но нет base-claim) —
  отвергаются: контракт не является base.
- Новых полей/методов в result-классы НЕ добавляется; сигнатуры живого API
  не меняются (pure addition одной функции + экспорт).

## 3. Что slice делает

- `theorem_contract_for` в `solver_theorem_certificates.py` + экспорт.
- Документация рецепта (где живёт base cert для каждого семейства) — в
  docstring функции.
- Тесты: все 8 семейств live → контракт → check идёт через единую точку;
  конверты обоих видов; чужие объекты/контракты/None → ValueError.
- Живые вызовы builders напрямую НЕ переписываются (работают; покрыты).

## 4. Что slice НЕ делает

- НЕ меняет builders, checker'ы, контракты, registry, toolchain, manifest,
  status/stage, freeze-tag, fingerprint, `library_sha256`.
- НЕ меняет сигнатуры solver entry-points (без опциональных флагов и новых
  полей в result'ах) — это было бы API-решением с изменением контрактов
  вызывающего кода; настоящий slice только добавляет путь, ничего не убирая.
- НЕ трогает Level 3 closure-документы. НЕ открывает Windows. НЕ объявляет Level 4.

## 5. Тесты

- Новый раздел в `test_solver_theorem_contracts.py` (без нового CI-модуля:
  файл уже в матрице): 8 live-семейств через единую точку + rejections.
- Живые бейзы берутся из существующих хелперов смежных тест-модулей?
  НЕТ — кросс-тестовых импортов нет; payload'ы минимально дублируются
  inline (скалярные системы 1–2 стр.).
- Ожидаемо: manifest/docs `--check` current (состав не менялся);
  полный сьют зелёный.

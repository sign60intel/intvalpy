# WP-L4-1 slice 21 — generic theorem-contract dispatcher (spec)

Дата: 2026-12-01.
Baseline: `c6b7cb2` (slice 20). Windows закрыт до финализации Level 4.
Настоящий slice — первый шаг встраивания контрактов в живые API:
единая точка входа `build_theorem_contract(base_certificate)` вместо
8 именованных builders + перевод единственного живого вызова
(`proof_pipeline.py` → Krawczyk) на диспетчер. Без смены поведения:
тот же builder, тот же контракт, тот же checker.

## 1. Что делается

Новый `build_theorem_contract(base_certificate)` в
`intvalpy/kernel/solver_theorem_certificates.py`:

```text
base claim (8 шт., 1:1) → builder
PRECONDITIONING_CLAIM        → preconditioning_theorem_certificate
EXISTENCE_UNIQUENESS_CLAIM   → krawczyk_uniqueness_theorem_certificate
OETTLI_MEMBERSHIP_CLAIM      → oettli_membership_theorem_certificate
ORTHANT_CELL_CLAIM           → rohn_cell_feasibility_theorem_certificate
CELL_ENUMERATION_CLAIM       → jansson_guarantee_theorem_certificate
SUBDIVISION_BOUNDS_CLAIM     → subdivision_guarantee_theorem_certificate
FORMAL_AE_INNER_CLAIM        → formal_ae_inner_theorem_certificate
FORMAL_AE_MAXIMALITY_CLAIM   → formal_ae_maximality_theorem_certificate
unknown / None               → ValueError (не прячет ошибку в checker)
```

Плюс `extra_inputs`/`kwargs`? НЕТ — сигнатура `(base_certificate)`,
никаких новых параметров: linkage-входы вычисляются внутри builders
(как раньше). Диспетчер — только выборка.

`proof_pipeline.py`: заменить прямой вызов krawczyk-builder'а на диспетчер.
Поведение идентично (тот же builder для того же claim); покрыто
end-to-end тестом пайплайна.

## 2. Что slice НЕ делает

- НЕ меняет builders, checker'ы, registry (89), toolchain, manifest,
  status/stage, freeze-tag, fingerprint, `library_sha256`.
- НЕ добавляет контракты в другие живые пути (PSS/PPS, Oettli, Rohn,
  Jansson, formal AE вызываются напрямую только в тестах) — это требует
  API-решения (возвращаемые типы), отдельный слайс.
- НЕ меняет семантику `is_certified`/claim_holds.
- НЕ трогает Level 3 closure-документы. НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Тесты

- Новый `test_theorem_contract_dispatch.py`? НЕТ — тесты идут в
  существующий `test_solver_theorem_contracts.py` рядом с экспортами
  (без нового CI-модуля: файл уже в proof-матрице).
  - все 8 базовых клеймов → правильный контракт (claim совпадает);
  - unknown claim / None / не-сертификат → ValueError;
  - proof_pipeline end-to-end — без изменений, зелёный (покрывает живую встройку).
- Ожидаемо: manifest/docs `--check` current (состав не менялся);
  полный сьют зелёный.

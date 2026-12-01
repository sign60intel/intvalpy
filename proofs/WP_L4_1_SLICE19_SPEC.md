# WP-L4-1 slice 19 — WP-L4-2 instantiation hardening, part 1 (spec)

Дата: 2026-12-01.
Baseline: `eca5a2c` (slice 18). Windows закрыт до финализации Level 4.
Настоящий slice — первый шаг WP-L4-2 (theorem-to-implementation
instantiation): закрытие конкретных пробелов в негативных тестах цепочки
instantiation плюс один найденный краевой дефект. Почти только тесты +
spec/аудит; production-правка — 3-строчный gate в slice-3 linkage
(см. §1c). Lean, registry, toolchain, manifest, docs НЕ меняются
(проверяется `git diff --stat`: только tests + proofs/WP_L4_1_SLICE19_*).

## 1. Что закрывается

(a) Missing-base tests там, где их нет:
- `RohnCellFeasibilityTheoremContracts` — нет;
- `FormalAEMaximalityTheoremContracts` — нет;
- остальные 6 контрактов — есть (проверено чтением).

(b) Tampered linkage-DATA tests для свободных входов slice 3
(единственный linkage с неканоническими входами):
- `k_step_bounded_vector`, нарушающий границу (с пересчётом хеша) → reject;
- `k_step_bounded_vector = 0` (всегда внутри) → holds (механизм работает,
  не только канонический x=v);
- `k_step_count = 5` (глубже канонического k=1) → holds;
- builder rejects: `steps` bool/str/отрицательный, `bounded` не-список.

Остальные linkage'и свободных данных не имеют (всё выводится из base):
там покрыты только flag/отсутствие — достаточно.

## 1b. Найденный краевой дефект: bound r == 0

При подготовке тестов обнаружен реальный (не теоретический) случай:
`precondition_system` на точной единичной системе с identity-стратегией даёт
`spectral_radius_bound == 0.0` при валидном base. Без gate linkage падал с
`'the k-step radius is not positive'` и валил ВЕСЬ контракт (проверено:
`valid: False` до gate). Лемма требует `0 < r`, base допускает `r == 0` —
расхождение устранено 3-строчным gate: `bound <= 0` → пропуск linkage
(та же схема условной применимости, что в slice 8/11/13/16/17).
После gate: `valid True, holds True, errors ()` на r=0-кейсе (измерено).
Покрыто регрессионным тестом `test_zero_radius_bound_skips_linkage_without_errors`.

## 2. Что slice НЕ делает (помимо §1b gate)

- НЕ меняет Lean, registry (89), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, docs, CI-матрицу.
- НЕ меняет поведение checker'ов и builder'ов, кроме r==0-пропуска (§1b).
- НЕ заявляет ничего нового; Level 3/4 статусы не трогает.
- НЕ открывает Windows.

## 3. Тесты

- Rohn: `test_missing_base_certificate_is_rejected` (mirror Oettli/Jansson).
- Maximality: `test_missing_base_certificate_is_rejected` (mirror inner).
- Preconditioning linkage-data: 6 новых тестов (bad steps, non-list vector,
  tampered vector via builder, zero vector, deeper k=5, zero-radius skip).
- Ожидаемо: полный сьют зелёный (ran 3342 tests — OK).

## 4. За рамками (фиксируется, не делается)

- Живые solver-пути вызывают builders только в одном месте
  (`proof_pipeline.py` → Krawczyk); остальные 7 — через тесты. Встраивание
  контрактов в живые API — отдельное API-решение (WP-L4-2, позже), не этот slice.
- Legacy witness-only инвентаризация — отдельный slice.

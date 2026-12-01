# WP-L4-1 slice 3 — rebinding the theorem contract to the iterate core (spec)

Дата: 2026-12-01.
Baseline: `3f36929` (slice 2). Windows закрыт до финализации Level 4.
Настоящий slice привязывает контракт `solver.theorem.preconditioning_section_7_5.v1`
к ядру slice 1–2: контракт теперь всегда несёт проверенный k-step linkage,
выведенный из его же base exact данных. Lean/registry/manifest/toolchain НЕ меняются
(84/81, `stage6`/`scoped_only`, fingerprint прежний).

## 1. Что меняется

`_SOLVER_THEOREM_SPECS[PRECONDITIONING_THEOREM_CLAIM]`:

```text
checked_facts += 'k_step_contraction_linkage_recomputed'   (3 → 4 факта)
```

Новые REQUIRED inputs контракта (только этот claim):

```text
k_step_bounded_vector : list of exact rationals (канонически = positive witness)
k_step_count          : exact int ≥ 0 (канонически 1)
k_step_linkage        : must be True
```

Builder `preconditioning_theorem_certificate(base, k_step_bounded_vector=None,
k_step_count=1)`: `None` → канонический instance (x=v из base proof, k=1).
Канонический instance тривиален по содержанию (x=v ⇒ образ C·v, граница r·v —
та же Collatz-неравенство), но нетривиален по механизму: он прогоняет полный
путь exact-пересчёта условия → k-step цикл → проверка границы внутри
theorem-чекера. Глубокие instance (реальные x из solver-трасс, k>1) — следующие
слайсы; механизм уже общий (произвольные x, k).

Checker (`check_solver_theorem_contract_proof`, ветка только этого claim,
после base-верификации):

1. Извлекает exact (C, v, r) из base proof через общий хелпер
   `_exact_collatz_triple` (выделен из `check_preconditioning_proof` без смены
   сообщений об ошибках — поведение базового чекера не меняется).
2. Валидирует linkage-входы (точные типы, `k_step_linkage is True`).
3. Вызывает `collatz_kstep_contraction_bound(C, v, r, x, k)`; ошибки — в отчёт.

## 2. Что slice 3 НЕ делает

- НЕ меняет `external_hypotheses` (остаются 2) и `excluded_claims` контракта:
  спектральный вывод по-прежнему external. Сужение здесь — механическое
  (k-шаг теперь проверяется внутри контракта), а не логическое.
- НЕ меняет Lean, registry (84), manifest, toolchain, status/stage, freeze,
  fingerprint, `library_sha256`.
- НЕ меняет остальные 7 контрактов (общий builder — только опциональный
  `extra_inputs`, по умолчанию `None`).
- НЕ заявляет `ρ(C) ≤ r`, применимость сверх §7.5, preservation,
  compiled conformance. НЕ открывает Windows. НЕ объявляет Level 4.

## 3. Совместимость

Старые сертификаты (без linkage-входов) новый checker отвергает
(declared-fields mismatch) — корректная эволюция спеки: хеш входов привязывает
версию контракта. Все живые вызовы идут через обновлённый builder, старые
тесты строят свежие сертификаты и адаптируются автоматически.

## 4. Тесты

- `PreconditioningTheoremContracts`: canonical linkage holds; custom (x, k=2)
  holds; подмена bounded/steps/flag (с пересчётом хеша) → reject; отсутствие
  linkage-входов (с пересчётом хеша) → reject; `steps` bool/str → reject.
- Остальное без изменений; контракт CI — без изменений (46 модулей).
- Ожидаемо: manifest/docs `--check` current после перегенерации docs;
  полный сьют зелёный.

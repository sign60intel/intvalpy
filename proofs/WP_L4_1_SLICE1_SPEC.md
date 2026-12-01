# WP-L4-1 slice 1 — preconditioning k-step contraction (spec)

Дата: 2026-12-01.
Baseline: `f803dca`. Windows остаётся закрытым до финализации Level 4.
Настоящий slice не меняет manifest, registry, toolchain, freeze-tag,
`ORACLE_NON_CLAIMS`, excluded claims, status/stage и не заявляет spectral
theorem. Только: один Lean-лемма + одна чистая Python-рекомпутация + один
тест-модуль + workflow/contract-расширение.

## 1. Цель slice 1

Сузить первую external hypothesis контракта
`solver.theorem.preconditioning_section_7_5.v1`:

```text
positive_vector_bound_implies_condition_7_38
```

Не доказывая Collatz–Wielandt (спектральный радиус остаётся external),
доказать machine-checked k-шаговую версию уже имеющегося ядра
`solver.core.preconditioning_weighted.v1`:

```text
C·v ≤ r·v  ⇒  C^k maps boundedBy(v) into boundedBy(r^k·v), ∀ k : ℕ
```

Это даёт проверяемый пересчёт k-шагового сжатия в Python и готовит почву
для будущей spectral-границы (Gelfand остаётся external и здесь не заявляется).

## 2. Lean-обязательства

Файл: `proofs/kernel/SolverContractCore.lean`, тот же namespace
`IntvalpyKernel.SolverContractCore`.

```text
def applyMatrixPow C x : ℕ → Fin n → ℚ
  | 0     => x
  | k+1   => applyMatrix C (applyMatrixPow C x k)

theorem preconditioning_weighted_iterate {n} (C v r hC hv hr hbound x hx k) :
  boundedBy (fun i => (r ^ k) * v i) (applyMatrixPow C x k)
```

Доказательство — индукция по `k` с применением существующего
`preconditioning_weighted_core` к вектору `v' = r^k·v` (положительность и
`hbound` для `v'` выводятся из неотрицательности `C` и `r^k ≥ 0`).
Никаких новых axioms, `sorry/admit/unsafe` запрещены; только стандартные
аксиомы manifest.

## 3. Python-обязательства

Чистая функция (Fraction-only, exact builtins, без чтения solver-флагов):

```text
collatz_kstep_contraction_bound(matrix, positive_vector, radius, bounded_vector, steps)
  -> (ok: bool, image: list[Fraction] | None, errors: tuple)
```

- парсит только конечные рационалы (`_fraction`), отвергает subclass-подмены
  через точную проводку (как соседние checker'ы);
- `steps` — точный `int ≥ 0` (`type(x) is int`), иначе reject;
- пересчитывает образ `C^k·x` и проверяет `|image_i| ≤ r^k·v_i` для всех `i`;
- возвращает ошибки вида `Collatz k-step bound fails at index i`;
- не читает `is_certified`, не доверяет solver-флагам, не является новым
  claim/checker ID: это helper для тестов, регистрация в trusted base
  не меняется.

## 4. Тесты

Новый модуль `test_solver_preconditioning_iterate_core.py`:

- позитив: диагональная/малая матрица, `C·v ≤ r·v`, k=0/1/3 — ok, образ точный;
- k=0 — тождество;
- негатив: нарушение `C·v ≤ r·v` → reject; нарушение образа → reject;
  отрицательный radius → reject; неположительный вектор → reject;
  не-квадрат / рассогласованные размерности → reject; `steps` bool/str →
  reject; subclass `int`/`list` подмены → reject;
- детерминизм: повторный вызов даёт тот же образ.

## 5. CI

- `proof.yml`: добавить модуль в тот же unittest-список (станет 46);
- `test_proof_ci_workflow_contract.py`: добавить в `PROOF_MODULES` в том же
  порядке; контракт-тест остаётся точным равенством списков.

## 6. Что slice НЕ делает

- не меняет `theorem_manifest.json` / `theorem_registry.json` / `toolchain.json`;
- не добавляет theorem/claim ID (тем более с `verified`);
- не меняет status/stage, freeze-tag, fingerprint, non-claims;
- не заявляет `ρ(C) ≤ r`, Collatz–Wielandt, Gelfand, применимость
  предобуславливателя, сохранение solution-set, compiled conformance;
- не открывает Windows;
- не объявляет Level 4.

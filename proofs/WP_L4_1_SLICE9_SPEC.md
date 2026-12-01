# WP-L4-1 slice 9 — Oettli batch core (spec)

Дата: 2026-12-01.
Baseline: `44bac42` (slice 8). Windows закрыт до финализации Level 4.
Настоящий slice — аналог slice 1/4/6 для Oettli: batch-версия уже имеющегося
ядра `solver.core.oettli_united_residual.v1` (необходимость по каждому пункту
пакета), по образцу `bridge_case_rational_enclosure_batch_core`.
Только лемма + helper + тесты + CI. Manifest: только дайджест изменённого
файла. Registry/toolchain/status/stage — без изменений (86/81).

## 1. Цель slice 9

Доказать machine-checked batch-необходимость для конечного списка точек:

```text
∀ w ∈ candidates, (Pert(C,R,A_w) ∧ Rhs(b,bp_w,δ) ∧ Solves(A_w,bp_w,x_w))
  ⇒  ∀ w ∈ candidates, ∀ i, |Σ C·x_w − b| ≤ Σ R·|x_w| + δ
```

Обратное (достаточность, построение возмущённой системы) остаётся external —
как в one-point ядре. Batch нужен перечислению: каждый проверенный ортант /
кандидат несёт свой witness-point, и residual-границы проверяются по всем
сразу.

## 2. Lean-обязательства

Файл `proofs/kernel/OettliCore.lean`, тот же namespace:

```text
structure OettliWitnessPoint (n : Nat) where
  pertMatrix : Fin n → Fin n → ℚ
  pertRhs : Fin n → ℚ
  point : Fin n → ℚ

theorem oettli_united_residual_batch {n} (C R) (b delta)
  (candidates : List (OettliWitnessPoint n))
  (hall : ∀ w ∈ candidates, perturbationBound C w.pertMatrix R ∧
    rightHandSideBound b w.pertRhs delta ∧
    solvesPerturbedSystem w.pertMatrix w.pertRhs w.point) :
  ∀ w ∈ candidates, ∀ i, oettliUnitedResidual C R b delta w.point i
```

Доказательство — разбор гипотез + применение `oettli_united_residual_necessary`.
Только стандартные аксиомы.

## 3. Python-обязательства

Чистая функция (Fraction-only, exact builtins), зеркало one-point чекера:

```text
oettli_batch_residual_bound(center, radius, rhs_center, rhs_radius, points, tolerance)
  -> (ok: bool, per_point: tuple[bool, ...] | None, errors)
```

- `points` — непустой плоский список рациональных векторов;
- `tolerance` — точный `0` (как в one-point ядре: только united с нулевым допуском);
- `solution_set_kind == 'united'` проверяется вызывателем через флаг? Нет —
  helper проверяет только неравенства; kind/tolerance/flag — уровень checker
  (slice 10). Helper: парсинг, размерности, неотрицательность радиусов,
  неравенство по каждой строке каждой точки;
- subclass-подмены отвергаются; `is_certified` не читается;
- helper only, не новый claim/checker ID.

## 4. Тесты

Новый модуль `test_solver_oettli_batch_core.py`:

- позитив: две точки `[(1/2,1/2), (1,1)]`, per-point `(True, True)`;
- одна точка; детерминизм;
- негатив: вторая точка нарушает границу → ok False, per-point `(True, False)`;
  пустой список → reject; неупорядоченные размерности → reject;
  отрицательный радиус → reject; нерациональность → reject;
  `tolerance` ненулевой/bool/str → reject; subclass `int`/`list` → reject.

## 5. CI

- `proof.yml`: +1 модуль (станет 49); `PROOF_MODULES` в том же порядке.

## 6. Что slice НЕ делает

- НЕ регистрирует лемму (slice 10). НЕ меняет spec/checker/контракты, registry,
  toolchain, status/stage.
- НЕ заявляет достаточность Oettli, построение возмущения, LP-верификацию,
  допуски, preservation, conformance.
- НЕ открывает Windows. НЕ объявляет Level 4.

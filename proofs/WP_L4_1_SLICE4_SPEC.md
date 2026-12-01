# WP-L4-1 slice 4 — Krawczyk n-step iteration (spec)

Дата: 2026-12-01.
Baseline: `1f5ce7a` (slice 3). Windows закрыт до финализации Level 4.
Настоящий slice — аналог slice 1 для Krawczyk: n-шаговая версия уже имеющегося
ядра `solver.core.krawczyk_iteration.v1`. Только лемма + чистый Python-хелпер +
тест-модуль + workflow/contract. Manifest: только дайджест изменённого файла.
Registry/toolchain/status/stage/fingerprint — без изменений (по-прежнему 84/81).

## 1. Цель slice 4

Доказать machine-checked n-шаговую форму монотонной итерации:

```text
included (applyBox C X) X  ⇒  ∀ k, included (F^(k+1) X) (F^k X)
```

где `F = applyBox C hC`. Это counterpart slice 1: там Collatz-вектор давал
сжатие с явным радиусом `r^k`, здесь неотрицательное линейное отображение даёт
вложенную цепочку итератов без количественной скорости. Скорость сходимости,
неподвижная точка (Krawczyk fixed-point theorem) и enclosure истинного
якобиана остаются external — прямо как в one-step ядре.

## 2. Lean-обязательства

Файл `proofs/kernel/SolverContractCore.lean`, тот же namespace.

```text
def applyBoxPow C hC X : ℕ → Box n
  | 0 => X
  | k+1 => applyBox C hC (applyBoxPow C hC X k)

theorem krawczyk_iteration_nsteps {n} (C hC) {X : Box n}
  (hincl : included (applyBox C hC X) X) (k : ℕ) :
  included (applyBoxPow C hC X (k+1)) (applyBoxPow C hC X k)
```

Доказательство — индукция по `k` применением `applyBox_inclusion_isotone`.
Никаких новых axioms, `sorry/admit/unsafe` запрещены.

## 3. Python-обязательства

Чистая функция (Fraction-only, exact builtins):

```text
krawczyk_nstep_nesting_bound(matrix, box_lower, box_upper, steps)
  -> (ok, (final_lower, final_upper) | None, errors)
```

- парсит конечные рационалы; `steps` — точный `int ≥ 0` (`type(x) is int`);
- отвергает не-квадрат/рассогласованные размерности, отрицательную матрицу,
  неупорядоченный бокс;
- пересчитывает итераты `F^0 … F^steps`, проверяет каждое вложение
  `F^(i+1) ⊆ F^i` покомпонентно (`lower[i] ≤ image_lower[i]`,
  `image_upper[i] ≤ upper[i]` на каждом шаге);
- возвращает финальный бокс; детерминирован;
- не читает `is_certified`, не новый claim/checker ID (helper для тестов).

## 4. Тесты

Новый модуль `test_solver_krawczyk_nstep_core.py`:

- позитив: вложенный образ, k=0 (тождество + проверка вложения образа),
  k=1/3, детерминизм;
- негатив: образ вне бокса → reject; неупорядоченный бокс → reject;
  отрицательная матрица → reject; не-квадрат/размерности → reject;
  нерациональные входы → reject; `steps` bool/str/float/None/отрицательный →
  reject; subclass `int`/`list` → reject.

## 5. CI

- `proof.yml`: +1 модуль (станет 47); `PROOF_MODULES` в том же порядке.

## 6. Что slice НЕ делает

- НЕ регистрирует новую теорему (лемма proof-only; регистрация — slice 5).
- НЕ меняет spec/checker/контракты, registry (84), toolchain, status/stage.
- НЕ заявляет существование неподвижной точки, скорость сходимости,
  enclosure якобиана, compiled conformance.
- НЕ открывает Windows. НЕ объявляет Level 4.

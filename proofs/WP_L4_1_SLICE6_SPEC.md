# WP-L4-1 slice 6 — affine nesting lemma (spec)

Дата: 2026-12-01.
Baseline: `ca9de75` (slice 5). Windows закрыт до финализации Level 4.

## 0. Ключевая находка (почему не прямая перепривязка)

Прямая перепривязка Krawczyk-контракта к линейному n-step ядру slice 4–5
была бы НЕЧЕСТНОЙ:

- n-step ядро (`krawczyk_iteration_nsteps`) — о НЕОТРИЦАТЕЛЬНЫХ ЛИНЕЙНЫХ
  отображениях `applyBox C` (без сдвига): `F(X) = C·X`, `C ≥ 0`;
- оператор Кравчика — АФФИННЫЙ: `K(X) = m + p + W·(X−m)` с интервальной
  матрицей `W` и остаточным членом `p` (`recomputed_operator` в base checker).

Подстановка аффинного оператора в линейную лемму не проходит по типам и по
математике; "перепривязка" через magnitude-матрицу `|W|` тоже не проходит:
из `K(X) ⊆ X` НЕ следует `|W|·D ⊆ D` для бокса смещений (сдвиг `p` может
делать всю работу). Ширины тоже не дают линейного отображения: ширина
интервального произведения нелинейна. Поэтому slice 6 строит недостающий
честный кусок — аффинную лемму вложенности, — а регистрация (slice 7) и
перепривязка контракта (slice 8) идут следом. Это та же трёхшаговая ритмика,
что у preconditioning (1–3), со сдвигом из-за аффинности.

Настоящий slice — proof-only (аналог slice 1/4): лемма + helper + тесты + CI.
Manifest: только дайджест файла. Registry/toolchain/status/stage — без изменений.

## 1. Цель slice 6

Доказать machine-checked аффинную версию вложенности:

```text
A(X) = t + M·X, M ≥ 0  ⇒  A(X) ⊆ X  →  ∀ k, A^(k+1)(X) ⊆ A^k(X)
```

на рациональных боксах (нижние/верхние границы + явные proof порядка, как в
`Box`). Количественная скорость, неподвижная точка, enclosure истинного
якобиана, compiled conformance — external, как и раньше.

## 2. Lean-обязательства

Файл `proofs/kernel/SolverContractCore.lean`, тот же namespace:

```text
def applyAffine M (hM : nonnegMatrix M) (t : Fin n → ℚ) (X : Box n) : Box n
  -- lower i := t i + Σ j, M i j * X.lower j  (упорядоченность из hM)

theorem affine_nesting_isotone ... : included (applyAffine X) (applyAffine Y)  -- из included X Y
theorem affine_iteration_nsteps ... (hincl : included (applyAffine X) X) (k) :
  included (pow (k+1)) (pow k)
```

Доказательство — индукция применением isotonicity. Только стандартные аксиомы.

## 3. Python-обязательства

Чистая функция (Fraction-only, exact builtins):

```text
affine_nstep_nesting_bound(matrix_M, translation_t, box_lower, box_upper, steps)
  -> (ok, (final_lower, final_upper) | None, errors)
```

- `M` — квадратная неотрицательная рациональная матрица, `t` — рациональный
  вектор той же размерности, бокс упорядочен, `steps` — точный `int ≥ 0`;
- пересчитывает `A^0 … A^steps`, проверяет каждое вложение покомпонентно;
- subclass-подмены отвергаются; `is_certified` не читается;
- helper only, не новый claim/checker ID.

## 4. Тесты

Новый модуль `test_solver_affine_nstep_core.py`:

- позитив: сжимающее аффинное отображение (M=½I, t=0), k=0/1/3, детерминизм;
- константное отображение (M=0) — вырожденный, но честный случай;
- негатив: нарушение вложения → reject; неупорядоченный бокс → reject;
  отрицательная M → reject; размерности/нерациональность → reject;
  `steps`/`t` типовые подмены → reject.

## 5. CI

- `proof.yml`: +1 модуль (станет 48); `PROOF_MODULES` в том же порядке.

## 6. Что slice НЕ делает

- НЕ регистрирует лемму (slice 7). НЕ меняет контракты и реестр.
- НЕ заявляет fixed-point, скорость, enclosure, preservation, conformance.
- НЕ открывает Windows. НЕ объявляет Level 4.

# P1/глава 8 — Krawczyk uniqueness core: SPEC

Дата: 2026-12-15.
Статус: scoped slice трека `BOOK_VALUE_PLAN.md` (P1, глава 8).
Не меняет stage/status, freeze-tag, non-claims, гейты и Level 3/4.

Book reference: 8.3.3. Позиция индекса 8.3.3 привязана к этому claim'у
(`_BOOK_REFERENCES`); BCI не меняется (M partial = C partial по весу).

## 1. Книга и граница

§8.3, предложения 8.3.2–8.3.3:

- 8.3.2: `K(X, x̃) ⊆ X` и `Λ` неособенна ⟹ в `X` есть решение
  (доказательство через теорему Брауэра о неподвижной точке);
- 8.3.3: `(K(X, x̃))_i ⊊ X_i` ⟹ `S` сильно неособенна и решение в `X`
  ровно одно (доказательство через `ρ(|I − ΛS|) < 1` и теорему Шрёдера).

Брауэр, Шрёдер и спектральный радиус явно вне границы claim'ов
(Perron–Frobenius/ρ зафиксированы как non-claim). В границе остаётся
алгебраическая часть единственности: строгое Collatz-сжатие.

## 2. Claim

`kernel.krawczyk_uniqueness_core.v1` — `kernel/KrawczykUniquenessCore.lean`.

- `weighted_strict_collatz_zero` — если `M ≥ 0`, `v > 0`,
  `M v < v` покоординатно и `|z| ≤ M |z|`, то `z = 0` (отношение
  `|z_i|/v_i` в максимальной координате даёт противоречие);
- `krawczyk_zero_unique` — если для бруса `X` и Krawczyk-бруса `K`
  выполнено `rad K_i < rad X_i`, матрица `C = I − ΛS` (правильные элементы)
  удовлетворяет `Σ_j mag(C_ij) rad(X_j) ≤ rad(K_i)`, и для любых двух точек
  `x, y ∈ X` есть `Cx ∈ C` с `x − y = Cx (x − y)`, то `x = y`.

Существование нуля, сильная неособенность `S` и `ρ` не доказываются.

## 3. Python-контракт

`intvalpy/kernel/proof_carrying.py`:

- `KRAWCZYK_UNIQUENESS_CORE_CLAIM`;
- `_KRAWCZYK_UNIQUENESS_CORE_SPEC` с полями `theorem_name`,
  `external_hypotheses = ()`, `checked_facts` (`source_data_proper`,
  `positive_radius`, `krawczyk_box_refines_radius`,
  `collatz_radius_bound`, `slope_matrix_member`, `residual_identity`,
  `strict_collatz_witness`, `unique_zero`), `excluded_claims`,
  `conclusion`;
- `krawczyk_uniqueness_core_facts` — точный rational пересчёт радиусов,
  `mag`-матрицы, Collatz-границы, вхождения `Cx ∈ C`, тождества
  `x − y = Cx (x − y)` и строгого свидетеля в максимальной координате;
- `check_krawczyk_uniqueness_core_proof` — сверка объявленных флагов;
- `_TRUSTED_BASE_CHECKERS`; `_BOOK_REFERENCES` → `('8.3.3',)`.

## 4. Границы

- Только rational концы и абстрактное отображение `F` (представление
  наклона `x − y = Cx (x − y)` — гипотеза на уровне ядра).
- Существование решения (Брауэр), сильная неособенность `S`,
  спектральный радиус, true Jacobian enclosure, binary64/compiled не
  покрыты.

# BOOK_THEOREM_INDEX — курируемый указатель теорем монографии Шарого

Дата: 2026-12-10.
База: `b145dee` (manifest `stage6` / `scoped_only`, 173 теоремы,
191 live claim, 168 Lean-backed).
Статус: **измерительный документ**. Не доказательство, не governance-переход.
Не меняет manifest, claims, non-claims, stage/status, freeze-tag, CI и гейты.

Источник: `book/shary_finite_dimensional_interval_analysis.md`
(С.П. Шарый, «Конечномерный интервальный анализ», ред. 2026).

Назначение: дать **theorem-level** базу для `BOOK_COVERAGE_MAP.md` и
`tools/book_coverage.py`. `PACKAGE_ANALYSIS.md` отвечает «что реализовано»;
этот файл — «какие теоремы книги доказаны и на каком уровне».

## 1. Правила

- Список фиксирован: **65 позиций** (60 на Phase 0 + 5 добавлены в P1:
  §2.3 нормы, §1.9.3 метрика, §2.5 критерий Неймана, §2.7 оценка обратной,
  §2.9 H-матрицы).
  Дальнейшее расширение — отдельным решением, чтобы BCI нельзя было улучшить
  добавлением лёгких теорем.
- Каждая позиция привязана к конкретному номеру теоремы/предложения книги.
- `claim` — точный идентификатор из `intvalpy/kernel/proof_carrying.py`.
- `status` вычисляется из кода, а не назначается вручную:
  - **M** — claim есть в `proofs/theorem_manifest.json` (Lean-теорема);
  - **C** — claim есть в registry, но не в manifest (контракт);
  - **W** — claim нет, есть реализация/тесты;
  - **A** — нет ни реализации, ни claim.
- `scope`:
  - `full` — claim покрывает утверждение книги целиком;
  - `partial` — покрыт фрагмент (оговорён в `note`);
  - `none` — покрытия нет.

## 2. Вес и BCI

```text
w(M, full)    = 1.0
w(M, partial) = 0.5
w(C, partial) = 0.5
w(W, none)    = 0.1
w(A, none)    = 0.0

BCI = Σ w / 65
```

Текущий baseline: **BCI ≈ 0.3185** (20.7 / 65 после округления весов).
Уточняется скриптом, не вручную.

## 3. Замечание о главе 4

В главе 4 («Постановки интервальных задач») нет нумерованных теорем или
предложений: это определения и классификация трёх парадигм. Поэтому глава 4
не входит в 65 позиций; её покрытие измеряется отдельно по наличию
`ae_uncertainty.py` и characterization-контрактов (статус W) в
`BOOK_COVERAGE_MAP.md`.

## 4. Индекс (машиночитаемый)

```json
{
  "book": {
    "title": "Конечномерный интервальный анализ",
    "author": "С.П. Шарый",
    "edition": "2026",
    "source": "book/shary_finite_dimensional_interval_analysis.md"
  },
  "theorems": [
    {
      "id": "1.2.1",
      "kind": "proposition",
      "chapter": 1,
      "title": "Развёрнутые формулы концов интервальных операций",
      "claim": "kernel.operation_endpoint.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональные концы; не compiled-арифметика"
    },
    {
      "id": "1.2.2",
      "kind": "proposition",
      "chapter": 1,
      "title": "Монотонность интервальных операций по включению",
      "claim": "kernel.inclusion_isotone.v1",
      "status": "M",
      "scope": "full",
      "note": "изотонность по включению доказана для сложения, вычитания, умножения и деления (деление — при zero-free внешнем делителе, как в книжной формуле (1.5)); также монотонность reciprocal и его proper-ность на zero-free интервалах"
    },
    {
      "id": "1.4.1",
      "kind": "theorem",
      "chapter": 1,
      "title": "Основная теорема интервальной арифметики",
      "claim": "kernel.rational_division_dag_inclusion.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked: основная теорема интервальной арифметики для рациональных выражений с делением (RationalDivisionDag): если внутренний брус включён во внешний, константы proper, а знаменатели на внешнем брусе не содержат нуля, то значение DAG на внутреннем брусе включено в значение на внешнем; полиномиальный случай — существующее ядро, деление — через irDiv = krDiv и included_krDiv. Случай точного равенства (каждая переменная один раз в первой степени), неправильные исходные брусы, степени и трансцендентные функции вне claim"
    },
    {
      "id": "1.7.1",
      "kind": "proposition",
      "chapter": 1,
      "title": "Формулы Лакеева для умножения в KR",
      "claim": "kernel.lakaev_multiplication.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональные концы: общая формула Лакеева = krMul; (1.70) при одном правильном множителе; (1.71) при ровно одном правильном; формулы деления KR, binary64 и compiled-арифметика — вне claim"
    },
    {
      "id": "1.8.1",
      "kind": "theorem",
      "chapter": 1,
      "title": "Основная теорема для комплексных интервальных арифметик",
      "claim": "kernel.complex_interval_main_theorem.v1",
      "status": "M",
      "scope": "partial",
      "note": "complex_interval_main_theorem machine-checked: для прямоугольных комплексных интервалов (пары вещественных) операции §1.8 и для конечного DAG-выражения точка бруса переходит в оценку: f(ξ) ∈ f̂(x); круглая арифметика ICcirc и деление вне claim"
    },
    {
      "id": "1.9.2",
      "kind": "proposition",
      "chapter": 1,
      "title": "Метрика dist на IR и KR",
      "claim": "kernel.interval_metric_axioms.v1",
      "status": "M",
      "scope": "full",
      "note": "dist_eq_max_directional machine-checked (предложение 1.9.2): dist = max двух направленных расстояний, каждое — наименьшее t ≥ 0 с a ⊆ b + t[−1,1]; топология и полнота вне claim"
    },
    {
      "id": "1.9.3",
      "kind": "proposition",
      "chapter": 1,
      "title": "Свойства dist: неотрицательность, симметрия, треугольник",
      "claim": "kernel.interval_metric_properties.v1",
      "status": "M",
      "scope": "full",
      "note": "machine-checked: аксиомы метрики endpoint-расстояния (kernel.interval_metric_axioms.v1), свойства (1.95)–(1.98), (1.100) и KR-формула (1.99) dist(a·b,a·c) ≤ |a|·dist(b·c) (kernel.interval_metric_properties.v1); субдистрибутивность каухерова произведения для всех proper-множителей и точная формула a·[−d,d] = [−d|a|, d|a|] (kernel.kaucher_subdistributivity.v1). Топология и полнота вне claim"
    },
    {
      "id": "2.3",
      "kind": "section",
      "chapter": 2,
      "title": "Нормы интервальных векторов и матриц: монотонность по включению",
      "claim": "kernel.interval_norm_monotone.v1",
      "status": "M",
      "scope": "full",
      "note": "sup-норма непустого конечного семейства и её монотонность; row-sum sup-норма интервальной матрицы, согласованность ||Ax||≤||A||||x|| и субмультипликативность ||AB||≤||A||||B||; законы mag(add)≤mag+mag и mag(irMul)≤mag·mag"
    },
    {
      "id": "2.5",
      "kind": "section",
      "chapter": 2,
      "title": "Неособенные матрицы: норменный критерий Неймана",
      "claim": "kernel.neumann_regularity.v1",
      "status": "M",
      "scope": "partial",
      "note": "‖I−CA‖∞<1 ⇒ A инъективна; ρ-критерий и enclosure обратной — вне claim"
    },
    {
      "id": "2.5.3",
      "kind": "theorem",
      "chapter": 2,
      "title": "Критерий Баумана неособенности интервальной матрицы",
      "claim": "kernel.baumann_necessity.v1",
      "status": "M",
      "scope": "full",
      "note": "machine-checked (BaumannRegularityCore, BaumannNecessity): критерий Баумана полностью. Достаточность: если у всех крайних матриц определители одного знака, то det ≠ 0 у любого члена (мультилинейность det и минимум на кубе достигается в вершине). Необходимость: если у двух вершин определители противоположных строгих знаков, то существует особенный член с рациональным параметром в кубе — путь по рёбрам куба, на ребре det аффинен, корень рационален (в отличие от прямого отрезка, где нужен Больцано–Коши)"
    },
    {
      "id": "2.5.6",
      "kind": "theorem",
      "chapter": 2,
      "title": "Признак Бека: ρ(|(mid A)^-1| rad A) < 1",
      "claim": "kernel.beck_nonsingularity.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональное ядро machine-checked (BeckRegularityCore): теорема 2.5.4 целиком (особенный член ⇔ ∃x≠0: |mid A·x| ≤ rad A·|x|, с явной конструкцией D = −diag y·rad A·diag z) и признак Бека: Q = |(mid A)⁻¹|·rad A, положительный инвариантный вектор w (Qw < w, алгебраическая форма ρ(Q) < 1) ⇒ все члены A неособенны; Perron–Frobenius-эквивалентность с ρ вне claim"
    },
    {
      "id": "2.6.1",
      "kind": "proposition",
      "chapter": 2,
      "title": "Критерий сильной неособенности",
      "claim": "kernel.strong_nonsingularity.v1",
      "status": "M",
      "scope": "partial",
      "note": "достаточное условие ‖|(mid A)⁻¹|·rad A‖∞<1 ⇒ каждая точечная mid A+D (|D|≤rad A) обратима; точный ρ-критерий и необходимость — вне claim"
    },
    {
      "id": "2.7",
      "kind": "section",
      "chapter": 2,
      "title": "Обратные интервальные матрицы: норменная оценка обратной",
      "claim": "kernel.neumann_inverse_bound.v1",
      "status": "M",
      "scope": "full",
      "note": "‖I−A‖∞<1 ⇒ A⁻¹ существует и ‖A⁻¹‖∞ ≤ 1/(1−‖I−A‖∞); ρ-критерий закрыт в рациональной форме: ∃k: ‖Eᵏ‖∞<1 ⇒ A⁻¹ существует и ‖A⁻¹‖∞ ≤ ‖Σ_{j<k}Eʲ‖∞/(1−‖Eᵏ‖∞); Schulz-итерация (2.43) сходится: R_{k+1} = R_k², ‖R_k‖ ≤ ‖R_0‖^{2^k}, при ‖R_0‖ < 1 итераты сходятся к обратной; интервальная Schulz-итерация (2.44), binary64/compiled и NP-трудный общий enclosure вне claim"
    },
    {
      "id": "2.8.2",
      "kind": "theorem",
      "chapter": 2,
      "title": "Интервальная M-матрица: критерий через граничные матрицы",
      "claim": "kernel.m_matrix_normalized_criterion.v1",
      "status": "M",
      "scope": "full",
      "note": "нормализованный случай (Z-матрица, A·1>0 ⇒ A⁻¹≥0), общий критерий Фань Цзы (A·u>0, u>0) через диагональное масштабирование и интервальная теорема 2.8.2: A — интервальная M-матрица ⇔ A̲ и Ā — M-матрицы, и A⁻¹ = [Ā⁻¹, A̲⁻¹]"
    },
    {
      "id": "2.9",
      "kind": "section",
      "chapter": 2,
      "title": "Интервальные H-матрицы: компарант и регулярность",
      "claim": "kernel.h_matrix_regular.v1",
      "status": "M",
      "scope": "full",
      "note": "точечная H-матрица: компарант M ⇒ A неособенна, в том числе общий критерий с положительным вектором; интервальный случай: если компарант интервальной матрицы (2.9.4) — M-матрица, все члены H-матрицы и неособенны (2.54); плюс оценка |A⁻¹|≤⟨A⟩⁻¹ и ‖A⁻¹‖≤‖⟨A⟩⁻¹‖; ρ-критерий вне границы"
    },
    {
      "id": "2.9.2",
      "kind": "theorem",
      "chapter": 2,
      "title": "H-матрица: критерий через mid A и спектральный радиус",
      "claim": "kernel.h_matrix_radius_core.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональное ядро machine-checked (HMatrixRadiusCore): mag = |mid| + rad, ⟨A⟩ ≤ ⟨mid A⟩ и ⟨mid A⟩ − rad A ≤ ⟨A⟩ (2.50), M-матричность ⟨mid A⟩ и ⟨mid A⟩ − rad A влечёт H-матричность A; обратно: A H-матрица ⇒ mid A H-матрица и (при отсутствии нуля на диагонали) ⟨mid A⟩⁻¹rad A·w < w для свидетеля w; эквивалентность h_matrix_iff_mid_and_contraction; Perron–Frobenius-эквивалентность с ρ вне claim"
    },
    {
      "id": "2.9.4",
      "kind": "theorem",
      "chapter": 2,
      "title": "Сильная неособенность ⇔ (mid A)^-1 A есть H-матрица",
      "claim": "kernel.strong_h_matrix.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (StrongHMatrixCore): Q = |(mid A)⁻¹|·rad A, компарант нормированной матрицы (mid A)⁻¹A равен I−Q; M-матричность I−Q ⇔ положительный свидетель w: Qw < w; тогда каждая mid A+D (|D|≤rad A) обратима, т.е. сильная неособенность; обратно, сильная неособенность ⇒ I+(mid A)⁻¹D неособенна. Обратное «сильная неособенность ⇒ M-матричность» через 2.6.1 и Перрона–Фробениуса вне claim"
    },
    {
      "id": "3.2.2",
      "kind": "theorem",
      "chapter": 3,
      "title": "Точность естественного расширения при липшицевости по форме",
      "claim": "expression.polynomial_dag_lipschitz.v1",
      "status": "M",
      "scope": "partial",
      "note": "rational_polynomial_dag_lipschitz machine-checked: для polynomial DAG явная граница градиента partialBound и dist(f(x),f(y)) ≤ Σ g_j dist(x_j,y_j) для вложенных брусов; для точки бруса dist(f(x),f(ξ)) ≤ Σ g_j wid(x_j) — первый порядок точности с C = partialBound; финальный переход к ran(f,x) через включение и точность в точке документирован, не перепроверен"
    },
    {
      "id": "3.3.2",
      "kind": "theorem",
      "chapter": 3,
      "title": "Центрированная форма включает образ функции",
      "claim": "kernel.centered_form_enclosure.v1",
      "status": "M",
      "scope": "full",
      "note": "centered_form_contains + centered_form_distance machine-checked: включение ran(f,X) и оценка dist ≤ wid g·|X−c| для K между ran и формой; rational endpoints; mean-value identity для DAG-выражения сертифицируется алгебраически (разделённые разности вложены в Jacobian-оболочку); остаётся только bridge о верности сериализации DAG"
    },
    {
      "id": "3.5.1",
      "kind": "theorem",
      "chapter": 3,
      "title": "Теорема Баумана (бицентрированная форма)",
      "claim": "kernel.baumann_center_core.v1",
      "status": "M",
      "scope": "full",
      "note": "baumann_center_core machine-checked: нижний конец fmv максимален в c*, радиус минимален в mid X, верхний конец минимален в отражённом центре c** = 2mid − c* (1D α/upperAlpha-неравенства с поправкой на f(c) + nD)"
    },
    {
      "id": "3.6.1",
      "kind": "theorem",
      "chapter": 3,
      "title": "Сходимость ширин ведущих брусов GlobOpt",
      "claim": "kernel.globopt_width_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (GlobOptWidthCore): суммы ширин неотрицательны, деление самого широкого компонента уменьшает их вдвое на этот компонент, детский брус ≤ (2n−1)/(2n)·родителя, строгое убывание при ненулевой ширине; из q < 1 и архимедовости ℚ следует, что для любого ε > 0 найдётся k с ϑ_k < ε вдоль цепочки делений самого широкого компонента. Существование предела (Вейерштрасс), комбинаторика рабочего списка GlobOpt и оценивание целевой функции вне claim"
    },
    {
      "id": "3.6.2",
      "kind": "theorem",
      "chapter": 3,
      "title": "Сходимость GlobOpt при wid f(x) → 0",
      "claim": "kernel.globopt_value_convergence.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (GlobOptConvergenceCore): ε-форма теоремы 3.6.2 — если суммы ширин брусов стремятся к нулю (ядро 3.6.1), интервальное расширение непрерывно в нуле по (3.39) и оценки f(Y_k) всегда содержат глобальный минимум f*, то для любого ε > 0 концы всех достаточно поздних оценок лежат в ε от f* (сходимость снизу). Вещественный предел lim f(Y_k) = f* и комбинаторика GlobOpt вне claim"
    },
    {
      "id": "5.2.2",
      "kind": "theorem",
      "chapter": 5,
      "title": "AE-характеризация: A∀x − b∀ ⊆ b∃ − A∃x",
      "claim": "kernel.ae_characterization.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез: ΞAE ∋ x ⇔ A∀x−b∀ ⊆ b∃−A∃x (5.15) с точным диапазоном интервального произведения по точечному x; перечисление AE-множеств, 5.2.3–5.2.5, управляемые множества и сложность — вне claim"
    },
    {
      "id": "5.2.4",
      "kind": "theorem",
      "chapter": 5,
      "title": "Характеризация Рона множеств AE-решений",
      "claim": "kernel.ae_modulus_characterization.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез (5.18): x∈ΞAE ⇔ |(mid A)x−mid b| ≤ (rad A∃−rad A∀)|x| + (rad b∃−rad b∀); перечисление AE-множеств, 5.2.5, управляемые множества и сложность — вне claim"
    },
    {
      "id": "5.2.5",
      "kind": "theorem",
      "chapter": 5,
      "title": "Пересечение AE-множества с ортантами",
      "claim": "kernel.polyhedral_vertex_core.v1",
      "status": "M",
      "scope": "full",
      "note": "machine-checked (AeOrthant, AeOrthantVertex, PolyhedralVertexCore): пересечение ΞAE с ортантом выпукло; активное неравенство характеристического включения на ортанте даёт вершинное уравнение (выбор концов Ac и конец bc); полиэдральное ядро: вершина многогранника ⇔ активные ограничения определяют точку, и из этого извлекаются n линейно независимых активных уравнений. Полиэдральные алгоритмы вне claim"
    },
    {
      "id": "5.4.1",
      "kind": "theorem",
      "chapter": 5,
      "title": "Теорема Лакеева–Носкова (управляемое множество)",
      "claim": "kernel.lakeev_noskov_decomposition.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез (5.31): x∈Ξctl ⟺ ∃ x′,x′′≥0, x=x′−x′′, (x′)ᵀx′′=0, A̲x′−Āx′′≤b̲, Āx′−A̲x′′≥b̄; критерии пустоты, NP-трудность, ортанты и binary64 — вне claim"
    },
    {
      "id": "5.4.2",
      "kind": "theorem",
      "chapter": 5,
      "title": "Характеризация управляемого множества решений",
      "claim": "kernel.controllable_midpoint_member.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез: при b_i≠0, −1<max χ(a_ij)≤χ(b_i) решение средней системы (mid A)x=mid b лежит в Ξctl (b⊆A·x); также предложение 5.4.1 (mid p=mid q≠0, χ(p)≤χ(q) ⇒ p⊇q); NP-трудность, (5.31) и критерии по ортантам — вне claim"
    },
    {
      "id": "5.8.1",
      "kind": "proposition",
      "chapter": 5,
      "title": "Явная начальная оценка при η = ‖I − ΛA‖ < 1",
      "claim": "kernel.neumann_initial_estimate.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез (5.43): Ax=b и ‖I−ΛA‖∞<1 ⇒ ‖x‖∞ ≤ ‖Λb‖∞/(1−η); включая интервальное включение Ξuni (5.8.2, interval_initial_estimate); Krawczyk-уточнение и выбор нормы — отдельные методы вне claim"
    },
    {
      "id": "6.2.1",
      "kind": "theorem",
      "chapter": 6,
      "title": "Теорема И.А. Шарой о строении допускового множества",
      "claim": "kernel.tolerance_row_vertex_description.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез (6.12): x∈Ξtol ⇔ все вершинные строки vert A_i: удовлетворяют b̲_i≤ax≤b̄_i; включая счётчик неравенств ≤ m·2^n (vertex_row_system_count); (6.10) — предложение 6.2.1, а полиэдральность/ограниченность/Рон (6.13) — другие результаты и остаются вне claim"
    },
    {
      "id": "6.2.2",
      "kind": "theorem",
      "chapter": 6,
      "title": "Теорема Рона о допусковом множестве решений",
      "claim": "kernel.tolerance_rohn_representation.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез (6.13): x∈Ξtol ⇔ x=x′−x′′, x′,x′′≥0, Ax′−Ax′′⊆b; также тождества Ax=[(mid A)x−(rad A)|x|, (mid A)x+(rad A)|x|] и форма Оеттли–Прагера |mid A·x−mid b|≤rad b−(rad A)|x|; доступ к Ξtol как проекции конечной линейной системы зафиксирован, замыкание проекции (FM), ограниченность §6.3 и LP-перечисление решений — вне утверждения теоремы"
    },
    {
      "id": "6.4.1",
      "kind": "theorem",
      "chapter": 6,
      "title": "Критерий грубой разрешимости задачи о допусках",
      "claim": "kernel.tolerance_inconsistency_criterion.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез: proper A, b; 0∉b_k и χ(a_kj)<χ(b_k) ⇒ Ξtol=∅ (теорема 6.4.1); также χ суммы ≤ max χ (1.43), монотонность χ по включению (1.46), инвариантность χ при умножении на точку (1.42) и контрпримеры: условие (i) существенно, монотонность χ без zero-free неверна; обратное направление неверно (книга: невыполнение условий не влечёт разрешимость), D(A,b)/T(A,b)/коррекция — не часть теоремы"
    },
    {
      "id": "6.5.1",
      "kind": "theorem",
      "chapter": 6,
      "title": "Распознающий функционал Tol",
      "claim": "kernel.tolerance_recognizing_functional.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез: proper интервальная A, x∈ℚⁿ; Tol(x)≥0 ⇔ Ax⊆b (теорема 6.5.1) и вогнутость Tol (предложение 6.5.1); вещественные x, непрерывность/липшицевость, полиэдральность, максимум, interior — вне claim"
    },
    {
      "id": "6.7.1",
      "kind": "theorem",
      "chapter": 6,
      "title": "Формула размеров бруса решения",
      "claim": "kernel.tolerance_box_radius.v1",
      "status": "M",
      "scope": "full",
      "note": "рациональный срез (6.31): y∈Ξtol ⇒ r≥0 и брус y+re ⊆ Ξtol, где r = min по строкам и вершинным строкам (rad b_i−|mid b_i−a y|)/Σ|a_j|; весовой вектор w, методы Ноймайера/Шайдурова (табл. 6.2–6.3), оптимальный центр и численная оптимизация r — вне claim"
    },
    {
      "id": "6.8.1",
      "kind": "proposition",
      "chapter": 6,
      "title": "Корректность переборного алгоритма (таблица 6.5)",
      "claim": "kernel.gray_enumeration.v1",
      "status": "M",
      "scope": "full",
      "note": "полное предложение 6.8.1 machine-checked: каждая вершина ровно один раз, соседние смежны, включая книжную форму с произвольной начальной вершиной (gray_enumeration_from); рекуррентные суммы (6.38)–(6.39), численная реализация и накопление ошибок относятся к замечанию после предложения и вне claim"
    },
    {
      "id": "7.1.1",
      "kind": "theorem",
      "chapter": 7,
      "title": "Характеризация Бека",
      "claim": "kernel.beck_characterization.v1",
      "status": "M",
      "scope": "full",
      "note": "beck_characterization machine-checked: x∈Ξ ⟺ A·x∩b≠∅ ⟺ 0∈A·x−b для rational x и proper интервалов; перечисление множества решений, критерии ограниченности и NP-трудность распознавания вне claim"
    },
    {
      "id": "7.2.1",
      "kind": "theorem",
      "chapter": 7,
      "title": "Теорема Алефельда: применимость интервального Гаусса",
      "claim": "kernel.aleveld_schur_core.v1",
      "status": "M",
      "scope": "full",
      "note": "Alefeld-Schur core machine-checked: пивот M-матрицы положителен, Schur-дополнение M-матрицы снова M-матрица (свидетель — хвост положительного вектора), пивот H-матрицы отделён от нуля; интервальное сравнение ⟨Ш(A)⟩ ≥ Ш(⟨A⟩) (7.2.1(i)), сохранение H-матричности (7.2.1(iii)), рекурсивный интервальный метод Гаусса iga и оценка |IGA(A,b)| ≤ ⟨A⟩⁻¹|b| (теорема 7.2.1) индукцией по размерности"
    },
    {
      "id": "7.2.2",
      "kind": "theorem",
      "chapter": 7,
      "title": "Теорема Барта–Нудинга–Бека",
      "claim": "kernel.hull_nonpositive_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "Sign-ядро и оболочка для b ≥ 0 / b ≤ 0 закрыты claim-ами kernel.m_matrix_solution_sign.v1, kernel.nonnegative_hull_core.v1 и kernel.hull_nonpositive_core.v1; случай 0 ∈ b (оболочка [A_l⁻¹b_l, A_l⁻¹b_u] и её достижимость) добавлен в kernel.hull_nonpositive_core.v1. В kernel.aleveld_schur_core.v1 machine-checked: 1×1 оптимальность IGA, нижняя граница Schur-дополнения, сохранение знака правой части, базовый случай индукции и общий случай 0 ∈ b для IGA(A,b) = □Ξ(A,b) индукцией по размерности. Остаются знакоопределённые случаи b ≥ 0 / b ≤ 0 для самого IGA(A,b)"
    },
    {
      "id": "7.3.1",
      "kind": "theorem",
      "chapter": 7,
      "title": "Предел интервального метода Гаусса–Зейделя",
      "claim": "kernel.gauss_seidel_limit_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (GaussSeidelLimitCore): если предел X* итераций Гаусса–Зейделя удовлетворяет предельным соотношениям X*_i ⊆ (b_i − ∑_{j≠i} a_ij X*_j)/a_ii при ненулевой диагонали, то ⟨A⟩·|X*| ≤ |b| (7.22); а если ⟨A⟩ — M-матрица, то |X*| ≤ ⟨A⟩⁻¹·|b| (7.23). Существование предела (вещественная полнота, предложение 2.4.2) и сам оператор Гаусса–Зейделя вне claim"
    },
    {
      "id": "7.4.1",
      "kind": "theorem",
      "chapter": 7,
      "title": "Теорема Майера–Варнке",
      "claim": "kernel.mayer_warnke_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "Mayer-Warnke core machine-checked: формальное решение C x* + d = x* ⇒ точечное отображение x ↦ C′x + d′ переводит x* в себя (C′ ∈ C, d′ ∈ d); левый обратный к I − C′ ⇒ единственность решения; свидетель в брусе ⇒ все решения точечной системы в x*; существование через Брауэра и обратная половина (ii) вне границы"
    },
    {
      "id": "7.6.1",
      "kind": "theorem",
      "chapter": 7,
      "title": "Сходимость стационарной итерации x(k+1) = Cx(k) + d",
      "claim": "solver.core.affine_iteration_nsteps.v1",
      "status": "M",
      "scope": "partial",
      "note": "доказано включение n шагов; сходимость к пределу — нет"
    },
    {
      "id": "7.6.2",
      "kind": "theorem",
      "chapter": 7,
      "title": "Оценка качества предела при η < 1",
      "claim": "kernel.krawczyk_metric_contraction.v1",
      "status": "M",
      "scope": "partial",
      "note": "krawczyk_metric_contraction machine-checked: Dist(Cx,Cy) ≤ |C| Dist(x,y) поэлементно и ‖Dist‖ ≤ ‖|C|‖ ‖Dist(x,y)‖ для Krawczyk-отображения x ↦ d + Cx; плюс апостериорная оценка (7.49) ‖e‖ ≤ η/(1−η)‖step‖ при e ≤ |C|e + |C|step и η < 1; существование предела и двусторонняя оценка (1+η)/(1−η) относительно огибающей Ξ вне границы"
    },
    {
      "id": "7.7.1",
      "kind": "theorem",
      "chapter": 7,
      "title": "Оценка Хансена–Блика–Рона",
      "claim": "kernel.hbr_parameters_core.v1",
      "status": "M",
      "scope": "full",
      "note": "hbr_parameters machine-checked: для M-матричного компаранта H с неотрицательным правым обратным Hinv: 1 ≤ H_ii·Hinv_ii, α_i = H_ii − 1/Hinv_ii ≥ 0, β_i = u_i/Hinv_ii − |b_i| ≥ 0, зазор знаменателя H_ii − α_i = 1/Hinv_ii > 0; предложения 7.7.1 (формула Шура для компоненты) и 7.7.2 (главная подматрица M-матрицы) machine-checked; включение Ξ ⊆ x (hbr_enclosure) machine-checked: для proper интервальной A с M-матричным ⟨A⟩, Hinv = ⟨A⟩⁻¹, A′ ∈ A, b′ ∈ b и решения A′x = b′ каждая компонента x_i лежит в (7.52); оптимальность при диагональной середине вне границы"
    },
    {
      "id": "8.2.1",
      "kind": "theorem",
      "chapter": 8,
      "title": "Существование и единственность нуля (метод Ньютона)",
      "claim": "kernel.newton_zero_uniqueness.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (NewtonUniquenessCore): если множество решений S·z = b всех членов slope-матрицы ограничено брусом, то каждый член с решением неособен (книжный шаг «N существует ⇒ S неособенна», через ненулевое ядро особенного члена); единственность нуля из регулярности всех членов и slope-соотношения S′·(x−y) = 0. Существование решения (Брауэр), теорема о среднем и дифференцируемость F вне claim"
    },
    {
      "id": "8.3.2",
      "kind": "proposition",
      "chapter": 8,
      "title": "K(X, x̃) ⊆ X влечёт существование решения",
      "claim": "kernel.krawczyk_existence_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked (KrawczykExistenceCore): рациональное ядро 8.3.2. row_membership: точка в интервальной строке и векторе лежит в строковом произведении; newton_step_mem_box: K(X, x̃) ⊆ X ⇒ шаг Ньютона Φ(x) = x − ΛF(x) лежит в X для x ∈ X (slope-тождество F(x) − F(x̃) = S′(x − x̃), S′ ∈ S); Separating и fixed_point_yields_zero: неподвижная точка Φ при отделяющей Λ ⇒ F(x*) = 0. Существование неподвижной точки (Брауэр), теорема о среднем и вещественная полнота вне claim"
    },
    {
      "id": "8.3.3",
      "kind": "proposition",
      "chapter": 8,
      "title": "K(X, x̃) ⊆ int X влечёт единственность",
      "claim": "kernel.krawczyk_strong_regularity.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked: krawczyk_zero_unique (KrawczykUniquenessCore) — единственность нуля из rad K < rad X и Collatz-сжатия |I − ΛS| (без ρ); strong_regularity (KrawczykStrongRegularity) — сильная неособенность S: из строгого Collatz-неравенства на матрице ширины |I − ΛS| каждый член S′ ∈ S неособен (член фиксированной точки z = (I − ΛS′)z, взвешенный Collatz-аргумент). Существование решения в X (Брауэр) и ρ-критерий вне claim"
    },
    {
      "id": "8.4.1",
      "kind": "theorem",
      "chapter": 8,
      "title": "Модификации многомерного метода Ньютона",
      "claim": "kernel.hansen_sengupta_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (HansenSenguptaCore): оператор Хансена–Сенгупты H = x̃ + E, E ⊇ решений S′z = b, b = −F(x̃); (i) нуль с slope-членом лежит в H; (ii) если X ∩ H = ∅, решений в X нет; (iii) в однородном случае ограниченность ядровых решений влечёт регулярность всех членов (сильная неособенность через 8.2.1). Гаусс–Зейдель с делением Кэхэна, существование решения (Брауэр) и единственность из 8.2.1 вне границы"
    },
    {
      "id": "9.3.1",
      "kind": "theorem",
      "chapter": 9,
      "title": "Теорема Рона об экстремальных решениях",
      "claim": "kernel.rohn_extremal_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "rohn_extremal_core machine-checked: решение sign-системы (9.7) при sy ∈ {±1} и sx·x = |x| даёт равенство Оеттли и точку Ξuni; единственность решения (9.6) и равенство выпуклых оболочек не покрыты"
    },
    {
      "id": "9.4.1",
      "kind": "theorem",
      "chapter": 9,
      "title": "Сходимость метода дробления решений",
      "claim": "kernel.subdivision_solution_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked (SubdivisionSolutionCore): рациональное ядро 9.4.1. SolutionIn: точечное решение с членствами x ∈ V, S′ ∈ S, b′ ∈ b и S′x = b′; zero_mem_of_solution: решение кладёт 0 в интервальный остаток A·V − b каждой строки (тест исключения); not_solution_of_excluded: строка без нуля исключает все решения из V; solution_in_child: решение родителя лежит в одном из двух детей деления; solution_in_surviving_child: если левый ребёнок исключён, решение родителя лежит в правом. Сходимость ведущих оценок к min{xν | x ∈ Ξ} (полунепрерывность Ω, компактность, равномерная непрерывность, полнота ℝ) вне claim"
    },
    {
      "id": "10.1.1",
      "kind": "theorem",
      "chapter": 10,
      "title": "Формальная характеризация множества AE-решений",
      "claim": "kernel.formal_newton_inclusion_core.v1",
      "status": "M",
      "scope": "full",
      "note": "machine-checked (FormalNewtonInclusionCore): (10.1.1) для proper A∀, A∃, b∀, b∃ и точки x AE-включение 5.2.2 ⇔ x ⊆ (I ⊖ Ac)x + bc в полной арифметике Каухера (⊖ = a + opp b); вспомогательные леммы о единичной строке и разности строковых произведений. Общая кванторная семантика для improper-данных, решатель характеристической системы и существование формального решения вне claim"
    },
    {
      "id": "10.1.3",
      "kind": "theorem",
      "chapter": 10,
      "title": "Формальное решение через Ac и bc",
      "claim": "kernel.formal_newton_fixed_point.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked (FormalNewtonFixedPoint): рациональное ядро 10.1.3. Dist-метрика на интервальных векторах; invariant_iterates: монотонная F и seed ⊆ F seed ⇒ seed ⊆ F^k seed (индукция (10.7)–(10.9), без ρ); архимедова предельная лемма; invariant_subset_fixed_point: q-сжимающая (0 ≤ q < 1) монотонная F с неподвижной точкой x* ⇒ seed ⊆ x*; newtonMap = (I ⊖ Ac)x + bc; ae_point_subset_formal_solution: для proper A∀, A∃, b∀, b∃ и AE-точки x̃ (5.2.2, через 10.1.1) x̃ ⊆ x*; x* proper. Существование и единственность x* (10.1.2, Шрёдер, ρ(|I ⊖ Ac|) < 1) и вывод сжатия из ρ (Perron–Frobenius) остаются внешними"
    },
    {
      "id": "10.2.1",
      "kind": "theorem",
      "chapter": 10,
      "title": "Оптимальность внешнего оценивания AE-множеств",
      "claim": "formal_ae.inner_maximality.v1",
      "status": "M",
      "scope": "partial",
      "note": "maximal_iff_criterion machine-checked (scoped): критерий 11.4.2 в семантике характеристического включения; кванторная семантика вне 5.2.2 и LP/FE-решатели — вне claim"
    },
    {
      "id": "10.2.3",
      "kind": "theorem",
      "chapter": 10,
      "title": "Неотрицательная матрица и ρ(|I − A|) < 1",
      "claim": "kernel.nonnegative_hull_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked (NonnegativeHullCore): оптимальность внешней оценки Ξuni для неотрицательной A. Предложение 10.2.2: для неотрицательных множителей каухерово произведение покомпонентно (lower·lower, upper·upper); то же для матрично-векторного произведения. inverse_antitone: A ≤ B и неотрицательные обратные ⇒ B⁻¹ ≤ A⁻¹ (из A⁻¹ − B⁻¹ = A⁻¹(B − A)B⁻¹). PointSolution; hull_outer: при неотрицательном b каждая точка Ξuni лежит в [A_u⁻¹b_l, A_l⁻¹b_u]; hull_attained: оба конца достигаются вершинными данными (A_u, b_l) и (A_l, b_u). Отождествление оболочки с формальным решением x = (I ⊖ A)x + b (существование и единственность через ρ(|I ⊖ A|) < 1, теорема Шрёдера) и b смешанного знака вне claim"
    },
    {
      "id": "11.2.1",
      "kind": "theorem",
      "chapter": 11,
      "title": "Формальное решение ⊆ объединённое множество решений",
      "claim": "kernel.formal_united_core.v1",
      "status": "M",
      "scope": "full",
      "note": "machine-checked (FormalUnitedCore): (11.5) x ∈ Ξuni(A,b) ⇔ (dual A)·x ⊆ b для proper A, b и точек; формальное решение (dual A)x* = b ⇒ x* ⊆ Ξuni (теорема 11.2.1). Существование и вычисление формального решения и improper-исходные данные вне claim"
    },
    {
      "id": "11.2.2",
      "kind": "theorem",
      "chapter": 11,
      "title": "AE: внутренняя оценка через характеристическую систему",
      "claim": "kernel.formal_ae_inner_estimate.v1",
      "status": "M",
      "scope": "full",
      "note": "formal_solution_ae_inclusion/formal_solution_ae_predicate machine-checked: характеристическое включение ⟹ AE-включение 5.2.2 и кванторный предикат для правильных исходных данных; rational endpoints, binary64/compiled и solver-уровень вне claim"
    },
    {
      "id": "11.3.2",
      "kind": "theorem",
      "chapter": 11,
      "title": "Допусковое: формальное решение",
      "claim": "kernel.formal_tolerance_nonlinear.v1",
      "status": "M",
      "scope": "partial",
      "note": "machine-checked: линейный случай (kernel.tolerance_formal_inner.v1) и общая логическая структура (ToleranceFormalNonlinear): для монотонного по включению F из формального решения F(a, x*) = b следует, что любой подбрус x* есть допусковый член (Ξtol(F, a, b) = {x | ∀a ∈ a: F(a, x) ∈ b}), и каждая точка x* — допусковое решение; линейный случай выведен как инстанс. Монотонность конкретного нелинейного F и binary64/compiled вне claim"
    },
    {
      "id": "11.4.2",
      "kind": "theorem",
      "chapter": 11,
      "title": "Теорема И.А. Шарой о максимальности внутренней оценки",
      "claim": "formal_ae.inner_maximality.v1",
      "status": "M",
      "scope": "partial",
      "note": "maximal_iff_criterion machine-checked (scoped): (i)–(iv) ⇔ максимальность; binary64/compiled и полная кванторная семантика вне claim"
    },
    {
      "id": "11.5.2",
      "kind": "theorem",
      "chapter": 11,
      "title": "Сжатие и раздутие интервальных параметров",
      "claim": "kernel.parameter_correction_general.v1",
      "status": "M",
      "scope": "full",
      "note": "machine-checked (ParameterCorrectionGeneral): теорема 11.5.2 в полной каухеровой арифметике. Если брус x есть AE-член для (Ac, bc) (то есть Ac·x ⊆ bc по строкам), а Ãc ⊆ Ac и bc ⊆ b̃c, то Ãc·x ⊆ b̃c. Доказательство: монотонность каухерова произведения по левому аргументу (безусловная) + включение правой части. Правильность интервалов не требуется; связи с Ξ(Ac, bc) через теорему 5.2.3 (kernel.ae_kaucher_characteristic.v1)"
    },
    {
      "id": "11.6.1",
      "kind": "theorem",
      "chapter": 11,
      "title": "Неотрицательная матрица: монотонность решений",
      "claim": "kernel.nonnegative_solution_box.v1",
      "status": "M",
      "scope": "full",
      "note": "nonnegative_box_member machine-checked: для A ≥ 0 и y,z ∈ Ξuni с y ≤ w ≤ z весь брус [y,z] лежит в Ξuni — утверждение теоремы 11.6.1 покрыто целиком для произвольных m×n; алгоритм NonNeg (табл. 11.1) и оптимальность внутренней оценки — не-claim'ы (excluded_claims), а не часть утверждения теоремы"
    },
    {
      "id": "11.7.1",
      "kind": "theorem",
      "chapter": 11,
      "title": "Центровой подход к внутреннему оцениванию",
      "claim": "kernel.centered_inner_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (CenteredInnerCore): witness-форма (11.43) — для явной точечной A* ∈ A и ρ ≥ 0 с ρ·∑|A*_ij| ≤ rad b_i − |mid b_i − (A* y)_i| куб y + ρe целиком лежит в Ξuni(A, b) (точечный случай 11.7.1 + объединение по членам). Максимум по A, вещественный радиус (11.39), квазивогнутость 11.7.2 и взвешенное масштабирование вне claim"
    },
    {
      "id": "12.2.2",
      "kind": "theorem",
      "chapter": 12,
      "title": "Эквивалентности для точечной матрицы Q",
      "claim": "kernel.absolute_regularity.v1",
      "status": "M",
      "scope": "full",
      "note": "absolute_regularity_equiv machine-checked: KR-инъективность ⟺ sign-block ⟺ неособенность Q и |Q| для rational point matrix; плюс det Qe = det Q · det |Q| и изоморфизм погружения sti(l,u) = (−l,u) (инволютивная биекция, сопрягает endpoint-действие с sign-block)"
    },
    {
      "id": "12.3.1",
      "kind": "theorem",
      "chapter": 12,
      "title": "Субдифференциал выпуклой функции",
      "claim": null,
      "status": "A",
      "scope": "none",
      "note": "вне proof-границы"
    },
    {
      "id": "12.4.1",
      "kind": "theorem",
      "chapter": 12,
      "title": "Теорема В.С. Зюзина о существовании формального решения",
      "claim": "kernel.zyuzin_formal_contraction.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (ZyuzinFormalCore): minMag-оценка обратной диагонали mag(inv c)·minMag c = 1; из диагонального преобладания row sums матрицы сжатия Q = |inv D|·|E| < 1; аффинное отображение x ↦ Kx + offset с row sums |K| < 1 имеет не более одной неподвижной точки (принцип максимума) ⇒ единственность неподвижной точки итерации Зюзина. Существование (теорема Шрёдера о неподвижной точке) и мультипликативная каухерова алгебра вне claim"
    },
    {
      "id": "12.4.2",
      "kind": "theorem",
      "chapter": 12,
      "title": "Достаточно узкая матрица C",
      "claim": "kernel.narrow_formal_solution.v1",
      "status": "M",
      "scope": "partial",
      "note": "narrow_field_inequality machine-checked: для proper C, Q = mid C, левых обратных Qinv к Q и QabsInv к |Q| и 2‖rad C‖(‖Qinv‖+‖QabsInv‖) < 1 строгое неравенство (12.57) ‖C x − Q x‖ < ‖Q x‖ для любого ненулевого x; существование формального решения через степень отображения (Пуанкаре–Боль, Брауэр) вне границы"
    },
    {
      "id": "12.5.1",
      "kind": "theorem",
      "chapter": 12,
      "title": "Субдифференциальный метод Ньютона",
      "claim": "kernel.subdiff_cone_core.v1",
      "status": "M",
      "scope": "partial",
      "note": "рациональное ядро machine-checked (SubdiffConeCore): правильная проекция и построчная однородность (12.35) (pro C по строке = C или dual C); конус из неотрицательных комбинаций образующих с положительным двойственным свидетелем заострён (y и −y в конусе ⇒ y = 0), порядок из конуса антисимметричен; на середине S0 свидетель S0ᵀs даёт маргин 1 для всех образующих S0⁻¹(s_j e_j). Индуцированная 2n×2n матрица, нейманово расширение маргина, сходимость SubDiff-итерации вне claim"
    },
    {
      "id": "12.7.1",
      "kind": "theorem",
      "chapter": 12,
      "title": "Стационарные одношаговые расщепления",
      "claim": "kernel.stationary_splitting_contraction.v1",
      "status": "M",
      "scope": "full",
      "note": "Алгебраическое ядро TrnSplit machine-checked: s из (12.81) неотрицательно, s < 1 при диагональном преобладании, Q = (I − DL)⁻¹DR сжимает в max-норме; KRn-сходимость аффинной итерации в метрике Dist machine-checked (сжимаемость, единственность неподвижной точки, геометрический спад r^k, ε–N), включая взвешенный критерий mag(Γ)v < v с положительным v (алгебраическая форма ρ(Q) < 1); Perron–Frobenius эквивалентность ρ(Q) < 1, существование формального решения и точная неймановская оценка вне границы"
    }
  ]
}
```

## 5. Как читать baseline

- 65 позиций, из них **M** — 24 (1 full + 23 partial), **C** — 11, **W** — 27,
  **A** — 3.
- BCI ≈ 0.3185. Это честный старт: почти вся solver-теория книги —
  witness-only или контракты с гипотезами.
- Цель плана (`BOOK_COVERAGE_PLAN.md`) — BCI ≥ 0.55 при том же N.

## 6. Правило изменения

- `theorems` — единственный источник истины; `BOOK_COVERAGE_MAP.md`
  генерируется из него.
- `status` и `scope` обязаны совпадать с кодом; `tools/book_coverage.py
  --check` падает при расхождении.
- Добавление/удаление позиции — отдельным коммитом с обоснованием.
- Документ сам по себе ничего не доказывает и не меняет статусы.

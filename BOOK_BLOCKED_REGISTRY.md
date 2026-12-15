# BOOK_BLOCKED_REGISTRY — реестр заблокированных позиций

Дата: 2026-12-15.
Статус: **измерительный документ**. Не доказательство, не governance-переход.
Не меняет manifest, claims, non-claims, stage/status, freeze-tag, CI и гейты.

Назначение (P3/G5 из `BOOK_VALUE_PLAN.md`): для каждой позиции индекса, не
закрытой как `M full`, явно зафиксировать «позиция → причина → какое
решение нужно». Причина кодируется словарём `decisions`; подробное
описание позиции остаётся в `BOOK_THEOREM_INDEX.md`. Согласованность
реестра с индексом проверяется тестом `test/test_book_blocked_registry.py`.

Текущее состояние индекса: 65 позиций, `M full` — 4, остальные 61 в реестре.
BCI: 0.38.

```json
{
  "registry_version": "1.0.0",
  "note": "Причина блокировки каждой позиции: код из decisions плюс подробная заметка позиции в BOOK_THEOREM_INDEX.md; unblocking описывает, какое решение или слой снимет блокировку.",
  "decisions": {
    "D_ALGEBRA": "Оставшаяся часть чисто алгебраическая: добавить её в Lean-ядро новым срезом.",
    "D_BINARY64": "binary64/IEEE-754 и compiled-исполнение вне claim-границы: нужно отдельное решение о verified-float слое.",
    "D_SPECTRAL": "Спектральный радиус/Perron–Frobenius вне границы: снять соответствующий non-claim отдельным решением.",
    "D_FIXED_POINT": "Теоремы Брауэра/Шрёдера/Банаха о неподвижной точке вне границы: формализовать их или принять как явные гипотезы.",
    "D_REAL": "Полнота/непрерывность/компактность ℝ вне рационального ядра: построить вещественное пополнение.",
    "D_CONVEX": "Нужен слой выпуклой геометрии, ранга и вершин многогранников.",
    "D_LP": "Нужен verified LP/FE-решатель (симплекс, Фурье–Моцкин).",
    "D_SUBDIFF": "Субдифференциальный анализ вне proof-границы: оставить как есть или открыть отдельную границу.",
    "D_TRANSCENDENTAL": "Трансцендентные функции и направленное округление: расширить арифметическое ядро.",
    "D_CONTRACT": "Остаётся внешняя гипотеза контракта: доказать её или явно зафиксировать как предположение.",
    "D_IMPLEMENTATION": "Есть реализация/тесты без книжного claim: решить, нужен ли claim, и оформить его.",
    "D_BOOK_GAP": "Книжное доказательство неполно или ссылается на внешние источники: восстановить его и формализовать."
  },
  "entries": [
    {
      "id": "1.2.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Добавить изотонность остальных операций (сложение, вычитание, деление) к уже доказанному умножению."
    },
    {
      "id": "1.4.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA",
        "D_TRANSCENDENTAL"
      ],
      "unblocking": "Расширить DAG-ядро на деление и степени, затем на произвольные рациональные функции."
    },
    {
      "id": "1.7.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA",
        "D_BINARY64"
      ],
      "unblocking": "Добавить формулы деления KR; binary64/compiled остаются вне границы."
    },
    {
      "id": "1.8.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить claim для complex_interval_arithmetic.py или закрыть позицию как честную W."
    },
    {
      "id": "1.9.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Добавить топологические свойства метрики после вещественного пополнения."
    },
    {
      "id": "1.9.3",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Добавить KR-формулу расстояния и топологические свойства после вещественного пополнения."
    },
    {
      "id": "2.3",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Доказать субмультипликативность и согласованность норм."
    },
    {
      "id": "2.5",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_SPECTRAL"
      ],
      "unblocking": "Снять ρ-критерий отдельным решением; enclosure обратной — отдельный срез."
    },
    {
      "id": "2.5.3",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_SPECTRAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить критерий Баумана как claim после решения по спектральному радиусу."
    },
    {
      "id": "2.5.6",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_SPECTRAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить признак Бека как claim после решения по спектральному радиусу."
    },
    {
      "id": "2.6.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_SPECTRAL"
      ],
      "unblocking": "Доказать точный ρ-критерий и необходимость после решения по спектральному радиусу."
    },
    {
      "id": "2.7",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA",
        "D_SPECTRAL"
      ],
      "unblocking": "Добавить интервальный enclosure обратной матрицы; ρ-критерий остаётся за границей."
    },
    {
      "id": "2.8.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Добавить общий случай через диагональное масштабирование и интервальный критерий по граничным матрицам."
    },
    {
      "id": "2.9",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Добавить интервальный случай и оценку ‖A⁻¹‖ ≤ ⟨A⟩⁻¹."
    },
    {
      "id": "2.9.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_SPECTRAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить claim после решения по спектральному радиусу."
    },
    {
      "id": "2.9.4",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_SPECTRAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Доказать эквивалентность сильной неособенности и H-матрицы после решения по ρ."
    },
    {
      "id": "3.2.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_ALGEBRA",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Формализовать оценку dist ≤ C‖wid x‖ при липшицевости по форме."
    },
    {
      "id": "3.3.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONTRACT"
      ],
      "unblocking": "Снять гипотезу mean-value identity для конкретного выражения, связав DAG-контракт с новым ядром центрированной формы."
    },
    {
      "id": "3.5.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Добавить минимизацию радиуса в mid X и минимизацию верхнего конца к уже доказанному максимуму нижнего конца."
    },
    {
      "id": "3.6.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_REAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Формализовать сходимость ширин после вещественного пополнения; сейчас есть эвристики и тесты."
    },
    {
      "id": "3.6.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_REAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Формализовать сходимость GlobOpt при wid f(x) → 0."
    },
    {
      "id": "5.2.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Перейти от рационального среза к вещественным x после вещественного пополнения; перечисление AE-множеств остаётся отдельно."
    },
    {
      "id": "5.2.4",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Перейти к вещественным x; перечисление AE-множеств остаётся отдельно."
    },
    {
      "id": "5.2.5",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONVEX"
      ],
      "unblocking": "Формализовать характеризацию вершин (вершинные уравнения или x_i = 0) и полиэдральные алгоритмы."
    },
    {
      "id": "5.4.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONVEX",
        "D_LP"
      ],
      "unblocking": "Добавить критерии пустоты и ортантный анализ управляемого множества."
    },
    {
      "id": "5.4.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONVEX"
      ],
      "unblocking": "Добавить критерии по ортантам и полную характеризацию 5.4.2."
    },
    {
      "id": "6.2.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_LP"
      ],
      "unblocking": "Добавить полиэдральность, ограниченность и LP-перечисление решений к представлению (6.13)."
    },
    {
      "id": "6.4.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Доказать обратное направление критерия и коррекцию T(A,b), D(A,b)."
    },
    {
      "id": "6.5.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Перейти к вещественным x и добавить непрерывность/липшицевость, полиэдральность и максимум после вещественного пополнения."
    },
    {
      "id": "6.7.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_LP"
      ],
      "unblocking": "Добавить весовой вектор и численную оптимизацию радиуса; методы Ноймайера/Шайдурова требуют LP."
    },
    {
      "id": "7.1.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONVEX",
        "D_LP"
      ],
      "unblocking": "Перечисление множества решений и критерии ограниченности требуют полиэдрального слоя и LP."
    },
    {
      "id": "7.2.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить теорему Алефельда как claim."
    },
    {
      "id": "7.2.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить теорему Барта–Нудинга–Бека как claim."
    },
    {
      "id": "7.3.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_REAL",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Формализовать предел итерации Гаусса–Зейделя после вещественного пополнения."
    },
    {
      "id": "7.4.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить теорему Майера–Варнке как claim."
    },
    {
      "id": "7.6.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Доказать сходимость к пределу, а не только включение n шагов."
    },
    {
      "id": "7.6.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_ALGEBRA",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить оценку качества предела при η < 1 как claim."
    },
    {
      "id": "7.7.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить оценку Хансена–Блика–Рона как claim."
    },
    {
      "id": "8.2.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_FIXED_POINT",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Формализовать существование и единственность нуля Ньютона с явной гипотезой о неподвижной точке."
    },
    {
      "id": "8.3.2",
      "status": "C",
      "scope": "partial",
      "blocked_by": [
        "D_FIXED_POINT"
      ],
      "unblocking": "Доказать существование решения (Брауэр) или оставить гипотезу явно; сейчас это applicability-контракт."
    },
    {
      "id": "8.3.3",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_FIXED_POINT",
        "D_SPECTRAL"
      ],
      "unblocking": "Доказать сильную неособенность через ρ(|I−ΛS|) < 1 после решения по спектральному радиусу; существование — через Брауэра."
    },
    {
      "id": "8.4.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_FIXED_POINT",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить модификации метода Ньютона как claim с явной гипотезой о неподвижной точке."
    },
    {
      "id": "9.3.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONVEX",
        "D_BOOK_GAP"
      ],
      "unblocking": "Доказать единственность решения sign-системы (9.6) и равенство выпуклых оболочек; книжное доказательство не приведено (ссылки на [51], [18], [43])."
    },
    {
      "id": "9.4.1",
      "status": "C",
      "scope": "partial",
      "blocked_by": [
        "D_REAL",
        "D_CONTRACT"
      ],
      "unblocking": "Сходимость PSS требует полноты ℝ, полунепрерывности Ω и компактности; внешняя гипотеза остаётся."
    },
    {
      "id": "10.1.1",
      "status": "C",
      "scope": "partial",
      "blocked_by": [
        "D_CONTRACT"
      ],
      "unblocking": "Проверить, снимает ли новый мост 5.2.3/11.2.2 кванторную гипотезу этого контракта, и обновить claim."
    },
    {
      "id": "10.1.3",
      "status": "C",
      "scope": "partial",
      "blocked_by": [
        "D_CONTRACT"
      ],
      "unblocking": "Доказать существование формального решения в общем случае или явно ограничить контракт."
    },
    {
      "id": "10.2.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_CONTRACT",
        "D_LP"
      ],
      "unblocking": "Снять кванторную гипотезу и подключить verified LP/FE."
    },
    {
      "id": "10.2.3",
      "status": "A",
      "scope": "none",
      "blocked_by": [
        "D_SPECTRAL"
      ],
      "unblocking": "Доказать утверждение о ρ(|I−A|) < 1 отдельным решением по спектральному радиусу."
    },
    {
      "id": "11.2.1",
      "status": "C",
      "scope": "partial",
      "blocked_by": [
        "D_CONTRACT"
      ],
      "unblocking": "Доказать inclusion-семантику контракта (11.2.1) или переформулировать его как applicability."
    },
    {
      "id": "11.2.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_BINARY64"
      ],
      "unblocking": "Расширить claim на binary64/compiled и solver-уровень."
    },
    {
      "id": "11.3.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_REAL"
      ],
      "unblocking": "Формализовать нелинейное утверждение 11.3.2 для F(a,x) после вещественного пополнения."
    },
    {
      "id": "11.4.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_BINARY64"
      ],
      "unblocking": "Расширить claim на binary64/compiled; полная кванторная семантика — отдельно."
    },
    {
      "id": "11.5.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить claim для сжатия/раздутия интервальных параметров."
    },
    {
      "id": "11.6.1",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Формализовать алгоритм NonNeg (табл. 11.1) и оптимальность внутренней оценки."
    },
    {
      "id": "11.7.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_CONVEX",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить центровой подход как claim после появления нужного геометрического слоя."
    },
    {
      "id": "12.2.2",
      "status": "M",
      "scope": "partial",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Добавить детерминантное тождество det Qe = det Q · det |Q| и полный изоморфизм погружения."
    },
    {
      "id": "12.3.1",
      "status": "A",
      "scope": "none",
      "blocked_by": [
        "D_SUBDIFF"
      ],
      "unblocking": "Оставить вне proof-границы (зафиксировано) или открыть субдифференциальную границу."
    },
    {
      "id": "12.4.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_FIXED_POINT",
        "D_REAL"
      ],
      "unblocking": "Формализовать существование формального решения (Зюзин) с вещественной полнотой."
    },
    {
      "id": "12.4.2",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_ALGEBRA"
      ],
      "unblocking": "Доказать, что достаточно узкая C даёт формальное решение; алгебраическая часть достижима."
    },
    {
      "id": "12.5.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_SUBDIFF"
      ],
      "unblocking": "Оставить вне proof-границы или формализовать субдифференциальный метод Ньютона."
    },
    {
      "id": "12.7.1",
      "status": "W",
      "scope": "none",
      "blocked_by": [
        "D_ALGEBRA",
        "D_IMPLEMENTATION"
      ],
      "unblocking": "Оформить стационарные одношаговые расщепления как claim."
    }
  ]
}
```

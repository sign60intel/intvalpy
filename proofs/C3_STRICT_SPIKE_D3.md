# C3-strict spike (D3): Mathlib coverage for argument reduction

Дата: 2026-12-06.
Тип: research spike по `GAP_LEVEL3_PLAN.md` (риск D3 перед WP-4-расширением).
Только чтение Mathlib + настоящий репозиторий; Lean-код не писался,
manifest/registry/checker’ы не тронуты, коммитов proof-кода нет.

## 1. Вопрос spike

Есть ли в pinned Mathlib все аналитические оценки для:
(a) argument reduction sin/cos с произвольного рационального `x`;
(b) enclosure exp/log вне unit-ball;
(c) рациональных границ π для reduction-констант?
Если чего-то нет — срабатывает риск D3 (нужен отдельный research перед
proof slice’ами).

## 2. Покрытие (проверено grep по `.lake/packages/mathlib`, pinned rev)

### sin/cos reduction — ПОКРЫТО

```text
Trigonometric/Basic.lean:233  sin_periodic (Function.Periodic sin (2*π))
:269-:281  sin_add/sub_nat/int_mul_two_pi (снятие целых периодов)
:292       sin_add_int_mul_pi (снятие полупериодов со знаком (-1)^n)
:253/:336  sin_pi_sub / cos_pi_sub (симметрия относительно π/2)
sin_neg / cos_neg, sin_pi / cos_pi (= 0 / -1)
:577-:602  strictMonoOn_sin / monotoneOn_sin / sin_le_sin_of_le_of_le_pi_div_two
           (монотонность на [-π/2, π/2])
Complex/Trigonometric.lean:713-:725  abs_sin_le_one / abs_cos_le_one /
           sin_le_one / neg_one_le_sin
```

Цепочка reduction: `x → r ∈ [-π, π]` (целые периоды) → симметрия →
`[-π/2, π/2]` (монотонный кусок) либо грубая рамка `[-1, 1]`.
Для enclosure на приведённом `|r| ≤ π` вне unit-ball нужен либо
поквартальный монотонный разбор, либо обобщённый alternating-tail
(голова ряда отбрасывается, хвост антитонен) — обе дороги открыты
леммами выше.

### π bounds — ПОКРЫТЫ С ЗАПАСОМ

```text
Analysis/Real/Pi/Bounds.lean:151-:206
  pi_gt_three / pi_lt_four, pi_gt_d2 / pi_lt_d2 (3.14/3.15),
  pi_gt_d4 / pi_lt_d4, pi_gt_d6 / pi_lt_d6, pi_gt_d20 / pi_lt_d20
```

Рациональные константы для reduction — вплоть до 20 знаков.

### exp вне unit-ball — ПОКРЫТО (многошагово)

```text
exp_add (Complex/Exponential.lean + Normed/Algebra/Exponential.lean)
exp_le_exp / exp_lt_exp / exp_strictMono / exp_monotone
  (Complex/Exponential.lean:326-:343)
taylor_mean_remainder_lagrange (Analysis/Calculus/Taylor.lean:330)
```

Схема: `exp(x) = exp(q)·exp(r)` через `exp_add` + монотонность для грубой
рамки на отрезке (нужна sup-оценка для Lagrange-остатка — bootstrapping
из монотонности, 2–3 леммы). Циркулярности нет: грубая рамка идёт из
монотонности, точная — из остатка.

### log вне (0, 2] — ПОКРЫТО (мелочь проверить в slice)

```text
log_mul (Log/Basic.lean:132)
```

Схема: масштабирование аргумента степенями 2 (`log_rpow` — точное имя
проверить в slice) для сведения к `[1, 2)`, где работает artanh-ряд.
Одна именная проверка, не риск.

## 3. Verdict spike

```text
D3 RISK: NOT TRIGGERED (покрытие достаточно, новых аналитических оценок
в Mathlib доказывать не нужно)
```

Ничего из needed-списка не отсутствует. Открытых имён для phase-2:
`log_rpow` (точное имя), поквартальные монотонности cos на `[0, π]`
(ожидаются рядом с `monotoneOn_sin`, проверить в slice).

## 4. Рекомендуемый первый slice (phase 2)

Теорема reduction sin/cos к `[-π, π]` чистой периодичностью, без оценок:
гипотезы — рациональные `x`, целое `n`, `r = x - n·(2π)` с рациональной
аппроксимацией π сверху/снизу (d20-константы); заключение —
`Real.sin x = ±Real.sin r` со знаком из чётности `n`.
Всё рационально проверяемо Python-checker’ом (целая арифметика + дроби).
Дальше: симметрия → монотонный кусок → enclosure (по накатанной
outward-rounding схеме slices 35–39).
Оценка объёма всего C3-strict направления: ~6–10 slices.

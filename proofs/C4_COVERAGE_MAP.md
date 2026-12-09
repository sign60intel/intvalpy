# C4 coverage map — strict slices 1–55 (certificate-shape level)

Дата: 2026-12-09. Baseline: `9c09ca2` (slice 55, CI 3/3).
Статус: измерение, не клейм. GATE-3 strict остаётся `BLOCKER`.

## Оси

- **Режим сертификата**: SAME (один `exponent` + shift/F-witness),
  CROSS (E1, E2, F-witness), AUTO (E1, E2, F derived из контейнеров).
  Режимы НЕ взаимозаменяемы: у каждого своя форма wire-сертификата
  и свой claim. Cross-допуск E1=E2 не закрывает SAME-ячейки.
- **Операция**: add / sub / mul / div (+ zero-difference отдельно).
- **Знаки**: pos/pos, neg/neg, mixed LnegRpos, mixed-reversed LposRneg.
- Для mixed sub результат знак-детерминирован (по одной ячейке
  на ориентацию); для mixed add — две ячейки (pos / nonpos).

## SAME (слайсы 1–9, 29–35)

| op  | neg/neg              | mixed LnegRpos      | mixed rev            | pos/pos                  |
|-----|----------------------|---------------------|----------------------|--------------------------|
| add | 1 ✓                  | pos 7 / nonpos 8 ✓  | pos 33 / nonpos 34 ✓ | **G1** (mirror 1)        |
| sub | nonpos 2 / pos 3 ✓   | pos 9 / neg 11 ✓    | (см. mixed LnegRpos)  | nonpos 35 ✓ / pos **G2** (mirror 3) |
| mul | 4 ✓                  | neg 29 ✓            | neg 30 ✓             | **G3** (mirror 4)        |
| div | 5 ✓                  | neg 31 ✓            | neg 32 ✓             | **G4** (mirror 5)        |
| zero| neg-neg 6 ✓          | —                   | —                    | **G7a** (mirror 6)       |

Примечания: same mixed sub — ориентации покрыты штучно (9 = LposRneg
pos-результат, 11 = LnegRpos neg-результат; результаты
знак-детерминированы). Zero: точный ноль везде отвергнут
(`scaled_nonneg`), кроме сл. 6; mixed zero-sums — **G7b** (нужен дизайн
формы сертификата — решение владельца).

## CROSS, witnessed F (слайсы 10–14, 19–28, 36–40)

| op  | pos/pos              | neg/neg             | mixed LnegRpos      | mixed rev     |
|-----|----------------------|---------------------|---------------------|---------------|
| add | 10 ✓                 | 36 ✓                | pos 19 / nonpos 27 ✓| pos 26 / nonpos 28 ✓ |
| sub | pos 12 / neg 37 ✓    | neg 38 ✓ / pos **G5** (mirror свежего 53) | neg 20 ✓ | pos 25 ✓ |
| mul | 13 ✓                 | 39 ✓                | neg 21 ✓            | neg 23 ✓      |
| div | 14 ✓                 | 40 ✓                | neg 22 ✓            | neg 24 ✓      |

## AUTO, derived F (слайсы 15–18, 41–55)

| op  | pos/pos              | neg/neg             | mixed Lneg          | mixed rev     |
|-----|----------------------|---------------------|---------------------|---------------|
| add | 15 ✓                 | 51 ✓                | pos 41 / nonpos 42 ✓| pos 43 / nonpos 44 ✓ |
| sub | pos 16 ✓ / neg **G6** (mirror 37) | neg 52 / pos 53 ✓ | neg 45 ✓ | pos 46 ✓ |
| mul | 17 ✓                 | 54 ✓                | neg 47 ✓            | neg 48 ✓      |
| div | 18 ✓                 | 55 ✓                | neg 49 ✓            | neg 50 ✓      |

## Итог остатка (strict-slice уровень)

- **G1–G4**: same-binade positive add / sub-pos / mul / div (зеркала 1/3/4/5).
  Самый дешёвый кластер: прямые зеркала существующих блоков, Lean-ядро —
  accepted positive-normal core (как сл. 10–14, только same-форма).
- **G5**: cross witnessed neg-neg sub pos-результат (зеркало свежего 53;
  witnessed-зеркала у 53 нет — собирать Lean как fresh-композицию сл. 12,
  по образцу самого 53).
- **G6**: auto pos-pos sub neg-результат (зеркало 37, схема derived-F).
- **G7a**: same pos-pos zero-difference (зеркало 6).
- **G7b**: mixed zero-sums — открытая проектная точка (форма сертификата
  не выбрана; возможно осознанное исключение — решение владельца).

## Вне остатка (зафиксировано, не трогаем)

- Automatic policy выбора F, связь с реальным `double` (C5 OPEN),
  IEEE/fenv/compiled — открытые non-claims, не ячейки матрицы.
- Level 3/4 closure — только решением владельца.

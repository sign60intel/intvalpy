# ADR: модель граничных состояний `IR`/`KR` для WP-1

Дата: 2026-11-28

Статус: revised after independent review; принимается отдельным коммитом до
написания proof-кода.

Основание: `GAP_LEVEL3_PLAN.md` WP-1; отчёты `proofs/GAP_AUDIT01–03_REPORT.md`;
сводка `proofs/GAP_AUDIT_FINAL.md`; `LEVEL3_PLAN.md §6.1`;
`LEVEL3_FORMAL_KERNEL_ADR.md §§1–6`.

Ревью: независимый fresh-context ревьюер, вердикт `ADR_NEEDS_REVISION`;
исправлены оба P0 и все P1 до перехода к Lean-коду.

---

## 1. Контекст и уточнение текущего состояния

Гап-аудиты записали `C1: OPEN` формулировкой «в Lean нет `empty`/`NaI`/decorations».
Это слишком узко. Фактически уже существуют:

- `proofs/kernel/DecoratedMulBoundary.lean:22–92`: `Decoration`
  (`ILL/TRV/DEF/DAC/COM`), `decorationRank`, `decorationLe`, `decorationMin`,
  `DecoratedInterval (finite | empty | nai)`, `hasIll`, `decMul`, theorem
  `decorated_mul_boundary_policy`;
- `proofs/kernel/DecoratedAddBoundary.lean:20–50`: `decAdd` и theorem
  `decorated_add_boundary_policy`;
- обе записи уже в `theorem_registry.json` и `theorem_manifest.json`;
- Python-слой `intvalpy/kernel/decorations.py` — IEEE-1788-подобная decorated
  обёртка с binary64-концами и stream-local exception flags.

Реальный gap C1 — не «отсутствие состояний», а отсутствие **единой явной модели
и политики**, покрывающей все операции и корректно различающей `IR` и `KR` для
`inv`, деления и zero divisors. Python decorated-слой не является доказательной
моделью и в неё не входит.

## 2. Решение

### 2.1 Representatives

Формальная модель остаётся конечной рациональной:

```text
Interval          = { lower : ℚ, upper : ℚ }       -- уже существует
Decoration        = ILL | TRV | DEF | DAC | COM    -- уже существует
DecoratedInterval = finite Interval Decoration | empty | nai
```

`empty` и `nai` — отдельные конструкторы, не представимые парой rational
endpoints и не равные друг другу. Новые производные функции модели:

```text
stateDecoration (.finite _ d) = d
stateDecoration .empty        = TRV
stateDecoration .nai          = ILL

irProject (.finite i _) = pro i       -- classical proper projection
irProject .empty        = .empty
irProject .nai          = .nai
```

`hasIll : DecoratedInterval → Bool` уже существует; требуется лемма
`hasIll s = true ↔ stateDecoration s = ILL`. Никаких новых полей в
`DecoratedInterval` не добавляется, чтобы не ломать существующие slice-ы.

### 2.2 Приоритет граничных правил

Для каждой операции, возвращающей `DecoratedInterval`, условия проверяются
строго в этом порядке:

| Приоритет | Условие | Результат |
|---|---|---|
| 1 | любой операнд `.nai` | `.nai` |
| 2 | любой `.finite _ ILL` | `.nai` |
| 3 | любой `.empty` | `.empty` |
| 4 | операция деления, знаменатель содержит ноль | `Option.none` |
| 5 | остальные `finite` | точный рациональный результат + `decorationMin` |

`decorationMin` берёт минимальный ранг и не может быть сильнее слабейшего входа.
Правило 4 относится только к делению; поэтому формулировка «два finite без ILL
всегда дают результат» в предыдущей редакции ADR была неверной.

### 2.3 `IR` против `KR`

- `irProject` = `pro` для finite state (уже определён в `Basic.lean`).
- `inv` в `KR` (`Basic.lean:135–137`) = `[1/lower, 1/upper]` при `avoidsZero`.
- `reciprocal` (`Basic.lean:125–127`) = `inv ∘ dual` = `[1/upper, 1/lower]`;
  используется в `krDiv` (`Basic.lean:145–146`).
- Для `avoidsZero x` верен **слабый закон**
  `pro (inv x h) = pro (reciprocal x)`.
- Сильный закон `pro (inv x h) = reciprocal x` требует дополнительно
  `IsProper x`. Без него он ложен, например для improper `x = [2,1]`.
- Для вырожденного proper `[a,a]` inverse остаётся proper `[1/a,1/a]`;
  строго improper результат получается только при `lower < upper`.
- «Классический» результат деления требует proper/zero-free числителя;
  improper zero-free знаменатели покрыты отдельным slice
  `kernel.zero_free_improper_division.v1`.

### 2.4 Деление и zero divisors

`reciprocal` и `krDiv` в `Basic.lean` тотальны, а в `ℚ` принято `1/0 = 0`.
Поэтому guard обязан стоять **до** вызова этих функций:

```text
containsZero x := (pro x).lower ≤ 0 ∧ 0 ≤ (pro x).upper
```

Предикат различает touching-zero и crossing-zero через `pro`, не требуя
 improperly-специфичных правил на этом этапе.

Для zero-containing знаменателя модель возвращает `Option.none`: это мета-уровень
«данная модель не специфицирует результат», а не `empty`, не `NaI` и не
утверждение «`0/0 = 0`». На уровень Python decorated division это **не**
распространяется: `decorations.py` возвращает TRV/NaI с exception flag, и
`none` не является его спецификацией. Это различие переносится в WP-5.

WP-2 получает явный контракт: если для zero-containing знаменателя появится
математический результат, он вводится отдельным ADR и отдельным slice; WP-1
его не предрешает.

### 2.5 Покрытие операций

Покрывается этой моделью (DECISION для WP-1):

- граничные состояния и `stateDecoration`/`irProject`;
- `+` и `×` — уже доказаны в `Decorated*Boundary.lean`;
- zero-free `/` как `Option`-закон на уровне модели, без bound claim;
  регистрируемый claim зарезервирован §5 для WP-2;
- слабый и сильный inverse-законы из §2.3.

Явно исключено до WP-2/WP-4:

- decorated `-`, `neg`, `inv`, `dual`, `opp`, `pro` как операции над states,
  powers, `sqrt/exp/log/sin/cos`;
- полная классификация Kaucher zero divisors и true division by `[0,0]`;
- exception flags, NaN/Infinity, binary64, `fenv`, libm, Cython conformance.

### 2.6 Явно вне модели

- exception flags IEEE 1788 (`underflow`, `overflow`, `division_by_zero`,
  `invalid`) — только в Python decorated-слое;
- `NaN`/`Infinity` как floating-point значения, binary64, `fenv`, libm,
  Cython conformance;
- outward rounding и элементарные функции (Stage 3/4);
- любое claim конформности реальному compiled ядру (Stage 5).

## 3. Проверяемые инварианты

Пусть `s, t : DecoratedInterval`, `l r : Interval`, `dl dr : Decoration`.

1. `DecoratedInterval.empty ≠ DecoratedInterval.nai`.
2. `stateDecoration .empty = TRV` и `stateDecoration .nai = ILL`.
3. `hasIll s = true ↔ stateDecoration s = ILL`.
4. `decorationMin dl dr = dl ∨ decorationMin dl dr = dr`, и ранг минимума
   не превосходит ранга каждого входа.
5. Для `left = .finite l dl`, `right = .finite r dr`,
   `avoidsZero r`, `dl ≠ ILL`, `dr ≠ ILL`:
   `decDivOptional left right = some (.finite (krDiv l r) (decorationMin dl dr))`.
6. `.nai` absorbing; `.empty` absorbing при отсутствии `.nai`/`ILL`;
   `.finite _ ILL` даёт `.nai`.
7. Для `containsZero r` и отсутствия `.nai`/`ILL`/`.empty` в операндах:
   `decDivOptional left right = none`.
8. Для `avoidsZero x`: `pro (inv x h) = pro (reciprocal x)`; при
   дополнительном `IsProper x`: `pro (inv x h) = reciprocal x`.

## 4. Следствия для следующих пакетов

- WP-2 использует эту модель как базу; каждый algebraic slice явно указывает
  покрываемые состояния и исключения.
- WP-3 добавляет outward rounding поверх этой модели, не меняя boundary state machine.
- WP-4 добавляет decorated elementary functions через тот же `decorationMin`.
- WP-5 связывает модель с compiled реализацией, не отождествляя Python
  decorated-слой с доказательной моделью.

## 5. Идентификаторы proof-среза модели

WP-1 **не добавляет bound claim** в trusted base: модель — это definitions
и законы, а не новый checker. Поэтому в WP-1 не меняются `allowed_bound_claims`,
registry `theorems`, `excluded_claims` и `ORACLE_NON_CLAIMS`.

Первый операционный decorated-division slice появится в WP-2 с отдельным ID
(зарезервировано, сейчас не регистрируется):

```text
bound_claim: kernel.decorated_zero_free_division_boundary.v1
theorem:     decorated_zero_free_division_boundary
covered:     finite zero-free right; nai/empty/ILL propagation
excluded:    zero_containing_denominator_division, division_by_zero_enclosure,
             IEEE_754_rounding, Cython_extension_conformance,
             full_binary64_conformance, compiled_fenv_conformance,
             verified_compiled_kernel, transcendental_operations
```

Новый ID не содержит `verified`; `external_hypotheses` пустые.

## 6. Ограничения ADR

Документ не меняет manifest, freeze-tag, toolchain pin, `ORACLE_NON_CLAIMS`
и существующие `excluded_claims`. После принятия ADR модель реализуется
отдельным узким Lean-срезом со своим fresh-context аудитом; каждый последующий
algebraic core остаётся отдельным коммитом.

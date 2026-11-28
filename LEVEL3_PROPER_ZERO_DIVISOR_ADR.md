# ADR: граница деления на proper zero divisor для WP-2

Дата: 2026-11-28

Статус: revised after independent review; принимается отдельным коммитом до
написания proof-кода.

Основание: `GAP_LEVEL3_PLAN.md` WP-2 шаг 1; `LEVEL3_BOUNDARY_MODEL_ADR.md`;
`proofs/kernel/BoundaryStateModel.lean`; `proofs/GAP_AUDIT_FINAL.md`.

Ревью: независимый fresh-context ревьюер, вердикт `ADR_NEEDS_REVISION`; P1 по
ветке `[0,0]`, кодировке `Option.none`, scopes non-claim и полноте
`excluded_claims` устранены до proof-кода.

---

## 1. Почему нужен отдельный ADR

WP-1 зафиксировал, что знаменатель, содержащий ноль, даёт `Option.none`: это
мета-уровень «модель не специфицирует результат», а не `empty` и не `NaI`.
WP-2 требует корректного граничного результата `empty`/`NaI` для части cases.
Любое новое математическое правило для zero-containing знаменателя должно быть
зафиксировано отдельно, чтобы не превратить `none` в произвольный endpoint pair
и не заявлять unbounded-результат, которого в конечной рациональной модели нет.

WP-1 slice **не изменяется**: `decDivOptional` из
`proofs/kernel/BoundaryStateModel.lean` и theorem
`dec_div_zero_containing_law` остаются в силе. Новый закон живёт в отдельном
Lean-файле, отдельной функции и отдельном claim.

## 2. Решение

### 2.1 Область среза

Покрываются только **proper** операнды с конечными рациональными концами:

```text
left  : IsProper left
right : IsProper right
```

Оба decoration не равны `ILL`. Числитель и знаменатель могут как содержать
ноль, так и избегать его: каждый из трёх законов задаёт своё дополнительное
условие на `containsZero`. `empty`/`NaI`/`ILL` приоритеты остаются такими же,
как в WP-1. improper-операнды исключены: их set-семантика не совпадает с `pro`,
на которой построен `containsZero`.

### 2.2 Функция

Вводится новая функция в отдельном Lean-файле:

```text
decDivProperZeroBoundary left right : Option DecoratedInterval
isPointZero right := right.lower = 0 ∧ right.upper = 0
```

Для `finite`/`finite` с не-ILL decorations:

| Условие | Результат |
|---|---|
| любой `.nai` | `some .nai` |
| любой `.finite _ ILL` | `some .nai` |
| любой `.empty` | `some .empty` |
| `containsZero right`, `containsZero left` | `some .nai` |
| `containsZero right`, `¬ containsZero left`, `isPointZero right` | `some .nai` |
| `containsZero right`, `¬ containsZero left`, `¬ isPointZero right` | `none` |
| `¬ containsZero right` | точный `krDiv` + `decorationMin`, как в WP-1 |

Отдельная ветка `right = [0,0]` добавлена по IEEE 1788 и по поведению
compiled-ядра: деление на нулевую точку — invalid operation, то есть `NaI`, а
не unbounded-результат. `none` остаётся только для невырожденного zero divisor
при zero-free числителе.

`none` по-прежнему означает «не специфицировано этой моделью». Он не является
интервальным результатом, не равен `empty` и не утверждает `0/0 = 0`.

### 2.3 Теорема

Одна узкая theorem с тремя законами:

```text
proper_zero_divisor_boundary_laws
```

1. Для proper операндов, оба содержат ноль, decorations не `ILL`: результат
   `some .nai`.
2. Для proper zero-free числителя и proper знаменателя `[0,0]`, decorations не
   `ILL`: результат `some .nai`.
3. Для proper zero-free числителя и proper невырожденного zero-containing
   знаменателя, decorations не `ILL`: результат `none`.

### 2.4 Почему именно так

- Случай «числитель содержит ноль, знаменатель содержит ноль» — invalid
  operation IEEE 1788; в конечной модели ему соответствует явное состояние
  `NaI` с decoration `ILL`, а не пара концов.
- `[0,0]`-знаменатель при zero-free числителе тоже invalid operation, поэтому
  он даёт `NaI`, а не `none`.
- Если числитель avoids zero, а знаменатель содержит ноль и не является точкой,
  результат generally unbounded; конечная рациональная модель не имеет `±∞`,
  поэтому честно возвращает `none`.
- Ограничение proper-операндами снимает неоднозначность Kaucher improper
  intervals: их set-семантика не совпадает с `pro`. Improper zero divisors
  остаются в WP-2 шаге 2.

### 2.5 Явно вне среза

- improper zero divisors, полная iff-классификация Kaucher zero divisors;
- `inv` для zero-containing интервалов — отдельный slice;
- алгебраический результат true division by `[0,0]` (здесь только `NaI`-граница);
- `infinity`/`NaN` binary64, IEEE-754 flags, `fenv`, libm, Cython, compiled
  conformance;
- exception flags в decorated-слое Python;
- элементарные функции и Stage 3/4/5 claims.

## 3. Идентификаторы

```text
bound_claim: kernel.proper_zero_divisor_boundary.v1
theorem:     proper_zero_divisor_boundary_laws
proof_file:  kernel/ProperZeroDivisorBoundary.lean
checker:     ip.check_proper_zero_divisor_boundary_proof
```

ID не содержит `verified`; `external_hypotheses` пустые. Claim остаётся внутри
`stage6`/`declared`; freeze-tag, toolchain pin и `ORACLE_NON_CLAIMS` не меняются.
WP-1 зарезервированный ID `kernel.decorated_zero_free_division_boundary.v1`
остаётся неиспользованным.

## 4. Ожидаемые excluded_claims

Замена `division_support` на `full_division_support` применяется **только к
`excluded_claims` нового claim**; все существующие registry/spec записи
сохраняют `division_support`.

Базовый набор нового claim:

```text
verified_compiled_kernel
IEEE_754_rounding
Cython_extension_conformance
verified_libm_conformance
compiled_fenv_conformance
compiled_binary64_conformance
transcendental_operations
integer_power_support
machine_checked_mean_value_theorem
compiled_kernel_verification
full_division_support
division_by_zero_enclosure
zero_containing_denominator_division
nonzero_numerator_zero_divisor_division
unbounded_zero_divisor_results
improper_zero_divisor_division
point_value_enclosure
dag_evaluation_enclosure
solution_set_enclosure
optimal_or_sharp_enclosure
global_range_optimality
```

`zero_containing_denominator_division` здесь означает отсутствие полной
алгебраической поддержки деления на zero-containing знаменатель; узкая
`NaI`/`none`-граница этим не противоречит.

## 5. Схема Python checker

Inputs:

```text
left, right, result : decorated states
```

`result` кодирует `Option`:

- `{"kind": "none"}` → `('none',)`;
- `{"kind": "empty", "decoration": "TRV"}` → `('empty',)`;
- `{"kind": "nai", "decoration": "ILL"}` → `('nai',)`;
- `{"kind": "finite", "endpoints": [...], "decoration": "..."}` → finite state.

Malformed/missing `result` отклоняется и не смешивается с `none`.

`checked_facts`:

```text
left_state_decoded
right_state_decoded
result_state_decoded
left_proper_holds
right_proper_holds
decorations_not_ill_holds
zero_over_zero_law_holds
point_zero_law_holds
nondegenerate_zero_divisor_law_holds
result_matches_recomputed
proper_zero_divisor_boundary_holds
```

`left_proper_holds`/`right_proper_holds` — импликации («если операнд finite,
то он proper»); `*_law_holds` — импликации от условия закона к ожидаемому
состоянию результата. Все facts истинны для честного witness и становятся
ложными при подмене результата, что позволяет требовать `True` для каждого
`checked_facts` по тому же шаблону, что и в других rational cores.

Negative tests обязаны покрывать: improper operands, подмену `none` на
`empty`/malformed, подмена endpoints в `NaI`-ветке, `[0,0]` с zero-free
числителем, невырожденный zero divisor с zero-free числителем, чужой claim,
stale hash и false contract flags.

## 6. Критерии приёмки

- Lean-файл компилируется и входит в `IntvalpyKernel`;
- Python checker пересчитывает состояние и все три закона;
- registry/toolchain/manifest/docs согласованы;
- fresh-context аудит подтверждает: `NaI` не смешивается с `empty`, `0/0` не
  получает endpoint result, unbounded-случай не заявлен, improper operands
  исключены, `[0,0]` не отнесён к `none`.

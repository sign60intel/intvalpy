# ADR: WP-2 шаг 2 — true division by `[0,0]` и полная iff-классификация Kaucher zero divisors

Дата: 2026-11-28

Статус: accepted after independent review; ревью завершено до написания
proof-кода.

Основание: `GAP_LEVEL3_PLAN.md` WP-2 шаг 2; `LEVEL3_PLAN.md §6.1`;
`NARROWED_LIST.md:109–114`; `LEVEL3_PROPER_ZERO_DIVISOR_ADR.md §2.5`;
`LEVEL3_PROPER_ZERO_INVERSE_ADR.md §2.5`; `proofs/kernel/Basic.lean`;
`proofs/kernel/ZeroDivisorLaws.lean`; `proofs/kernel/ImproperZeroDivisors.lean`;
`proofs/kernel/ImproperCrossingTouchingDivisors.lean`; `proofs/GAP_AUDIT_FINAL.md`.

---

## 1. Почему нужны два отдельных slice

WP-2 шаг 2 содержит два разных результата:

1. алгебраический результат total `krDiv` при знаменателе `[0,0]`;
2. полная iff-классификация пар с `krMul = zeroInterval`.

Ограничение плана — «одна theorem + один claim + один checker + POST-документ +
focused tests» на committer slice. Поэтому ADR фиксирует оба результата, но они
реализуются и коммитятся отдельно:

| Slice | Claim | Theorem |
|---|---|---|
| 2a | `kernel.true_zero_interval_division.v1` | `true_zero_interval_division_laws` |
| 2b | `kernel.kaucher_zero_divisor_iff.v1` | `kaucher_zero_divisor_iff` |

ADR не меняет уже принятые ADR и proof-срезы деления/`inv`; зарезервированный
WP-1 ID `kernel.decorated_zero_free_division_boundary.v1` остаётся неиспользованным.

## 2. Slice 2a — true algebraic division by `[0,0]`

### 2.1 Статус модели

В `Basic.lean` `krDiv left right := krMul left (reciprocal right)`, а
`reciprocal [0,0] = [1/0, 1/0] = [0,0]` в принятой rational model (ℚ с
принятая total-division convention `1/0 = 0`). Это **algebraic
total-operation fact**, а не
decorated interval result и не IEEE-1788 `/0`.

### 2.2 Теорема

```lean
theorem true_zero_interval_division_laws (operand : Interval) :
    krDiv operand zeroInterval = zeroInterval ∧
    krDiv zeroInterval operand = zeroInterval
```

Покрываемые законы:

- деление любого finite rational `Interval` на `[0,0]` даёт `[0,0]`;
- деление `[0,0]` на любое finite rational `Interval` даёт `[0,0]`.

Оба закона — о total `krDiv`, а не о guarded `decDivOptional`,
`decDivProperZeroBoundary` или decorated `inv`; WP-1/WP-2 boundary-политики не
переопределяются.

### 2.3 Python checker

Claim `kernel.true_zero_interval_division.v1`; checker
`ip.check_true_zero_interval_division_proof`. Inputs: `operand`, `result`.
Checker пересчитывает обе ориентации `krDiv` по рациональной формуле из
`Basic.lean` и требует точного `[0,0]`.

`checked_facts`:

```text
operand_decoded
result_decoded
operand_rational_holds
result_is_zero_interval
division_by_zero_law_holds
zero_divided_law_holds
result_matches_recomputed
true_zero_interval_division_holds
```

Malformed, non-rational и missing fields отклоняются parser’ом и не смешиваются
с валидным `[0,0]`. `excluded_claims` сохраняют базовый набор полностью и
добавляют только новые non-claims этого slice.

## 3. Slice 2b — полная iff-классификация Kaucher zero divisors

### 3.1 Что именно доказывается

Существующие slice’ы давали только witness classes:
`zero_product_implies_zero_factor` для proper пар,
`improper_crossing_zero_divisor` и
`improper_crossing_touching_zero_divisor` для двух семейств improper пар.
Полная классификация здесь даётся в виде точного iff для **всех** конечных
рациональных пар в модели `Basic.lean`:

```lean
theorem kaucher_zero_divisor_iff (left right : Interval) :
    krMul left right = zeroInterval ↔
      max (posPart left.lower * posPart right.lower)
          (negPart left.upper * negPart right.upper) =
        max (posPart left.upper * negPart right.lower)
            (negPart left.lower * posPart right.upper) ∧
      max (posPart left.upper * posPart right.upper)
          (negPart left.lower * negPart right.lower) =
        max (posPart left.lower * negPart right.upper)
            (negPart left.upper * posPart right.lower)
```

Нетривиальное zero-divisor условие — это та же самая characterization с
дополнительным `left ≠ zeroInterval ∧ right ≠ zeroInterval`; он проверяется
checker как facts, а не отдельной theorem в этом slice. Это сохраняет правило
«одна theorem на slice».

Это **полный iff** по всей модели, а не перечисление sign-pattern’ов и не
ещё один witness class. Одновременно ADR честно ограничивает формулировку: не
заявляется отдельная “semantic sign taxonomy”; классификация дана в точных
posPart/negPart/max endpoint-условиях, совпадающих с Python trusted base.

### 3.2 Почему endpoint-iff достаточно для C2

- Теорема покрывает proper и improper, positive/negative/crossing/touching
  операнды без дополнительных ограничений на `IsProper`.
- Она не зависит от binary64, `.mid`, decorations, exception flags или IEEE
  flavors.
- Она не ослабляет предыдущие witness-теоремы: они остаются в trusted base и
  не изменяются.
- Python checker может независимо пересчитать обе стороны iff и результат `krMul`,
  обеспечивая связь claim ↔ Lean theorem ↔ checker.

### 3.3 Python checker

Claim `kernel.kaucher_zero_divisor_iff.v1`; checker
`ip.check_kaucher_zero_divisor_iff_proof`.

Inputs:

```text
left, right, product : rational endpoint pairs
```

`checked_facts`:

```text
left_decoded
right_decoded
product_decoded
lower_endpoint_equation_holds
upper_endpoint_equation_holds
endpoint_classification_holds
product_matches_recomputed
kaucher_zero_divisor_iff_holds
left_nonzero
right_nonzero
```

Checker отклоняет malformed/non-rational pairs, подмену product, ложные
contract flags, stale hash и чужой claim. Он не читает `is_certified` и
declared conformance flags.

## 4. Идентификаторы и границы

```text
claims:
  kernel.true_zero_interval_division.v1
  kernel.kaucher_zero_divisor_iff.v1

theorems:
  true_zero_interval_division_laws
  kaucher_zero_divisor_iff

proof files:
  kernel/TrueZeroIntervalDivision.lean
  kernel/KaucherZeroDivisorIff.lean

checkers:
  ip.check_true_zero_interval_division_proof
  ip.check_kaucher_zero_divisor_iff_proof
```

ID не содержат `verified`; `external_hypotheses` пустые; manifest остаётся
`stage6`/`declared`. Freeze-tag, toolchain pin и `ORACLE_NON_CLAIMS` не
изменяются; `allowed_bound_claims` растёт ровно на два новых claim (по одному
на slice).

## 5. Общие excluded_claims

Базовый набор `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` сохраняется полностью,
включая `division_support`. Для каждого нового claim добавляются только его
собственные non-claims:

### 2a

```text
full_division_support
division_by_zero_enclosure
decorated_zero_division
IEEE_754_division_conformance
IEEE_1788_division_conformance
NaN_infinity_enclosure
point_value_enclosure
dag_evaluation_enclosure
solution_set_enclosure
optimal_or_sharp_enclosure
global_range_optimality
```

### 2b

```text
full_division_support
full_inverse_support
semantic_sign_taxonomy
unbounded_zero_divisor_results
point_value_enclosure
dag_evaluation_enclosure
solution_set_enclosure
optimal_or_sharp_enclosure
global_range_optimality
```

## 5.1 Negative tests по slice

### 2a

- malformed `operand`/`result`: не dict, неизвестный `kind`, нерациональные
  endpoints, пропущенные поля, лишние поля;
- result с ненулевым endpoint pair;
- false contract flags и missing checked fact;
- stale hash, чужой claim, несовпадение checker version;
- попытка подменить proof inputs через `is_certified`/declared flags.

### 2b

- malformed/non-rational `left`/`right`/`product`, missing fields;
- product не совпадает с пересчитанным `krMul`;
- нарушение.lower или upper endpoint equation;
- false `left_nonzero`/`right_nonzero` и ложные contract facts;
- stale hash, чужой claim, несовпадение checker version;
- проверка, что improper witness из предыдущих slice принимается той же
  iff-характеризацией без специального case.

## 6. Критерии приёмки каждого slice

- отдельный Lean-файл входит в `IntvalpyKernel`;
- `lake build IntvalpyKernel` успешно, без `sorry/admit/unsafe/axiom`;
- axioms — `propext`, `Classical.choice`, `Quot.sound`;
- proof SHA совпадает с manifest;
- Python checker / spec / exports / trusted base / registry / toolchain /
  generated docs / POST-doc / focused tests согласованы;
- manifest/docs `--check`, focused tests, полный suite из `/tmp/opencode`,
  `git diff --check`;
- fresh-context аудит каждого slice до коммита;
- локальный коммит на `master`, без push.

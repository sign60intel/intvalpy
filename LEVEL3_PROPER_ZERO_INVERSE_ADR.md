# ADR: граница обратного элемента для proper zero divisor для WP-2

Дата: 2026-11-28

Статус: accepted after independent review; ревью завершено до написания
proof-кода, acceptance зафиксировано отдельным коммитом.

Основание: `GAP_LEVEL3_PLAN.md` WP-2 шаг 1 (`/` **и** `inv`);
`LEVEL3_BOUNDARY_MODEL_ADR.md §§2.3–2.5`; `LEVEL3_PROPER_ZERO_DIVISOR_ADR.md`;
`proofs/kernel/BoundaryStateModel.lean`; `proofs/kernel/Basic.lean`;
`proofs/GAP_AUDIT_FINAL.md`.

---

## 1. Почему нужен отдельный ADR

WP-2 шаг 1 требует не только деления `/`, но и обратного элемента `inv` для
zero-containing знаменателей. В `Basic.lean:135–137` `inv` определён только при
гипотезе `avoidsZero`; для zero-containing интервала он вообще не применим.
WP-1 доказал слабый и сильный inverse-законы только для `avoidsZero`
(`BoundaryStateModel.lean:172,194`) и явно исключил decorated `inv` из своей
модели до WP-2 (`LEVEL3_BOUNDARY_MODEL_ADR.md:133`).

Поэтому граница `inv` фиксируется отдельным ADR и отдельным slice; уже
закоммиченный slice деления `kernel.proper_zero_divisor_boundary.v1` не
переопределяется. Зарезервированный WP-1 ID
`kernel.decorated_zero_free_division_boundary.v1` остаётся неиспользованным.

## 2. Решение

### 2.1 Область среза

Покрываются только **proper** операнды с конечными рациональными концами и
не-`ILL` decoration:

```text
operand : IsProper operand
decoration ≠ ILL
```

Операнд может как содержать ноль, так и избегать его: каждый из трёх законов
задаёт своё условие через `containsZero`. improper-операнды, `empty`, `nai`
и `ILL` в checker не принимаются.

### 2.2 Функция

Вводится новая функция в отдельном Lean-файле:

```lean
decInvProperZeroBoundary : DecoratedInterval → Option DecoratedInterval
```

`isPointZero` — уже существующий Bool-предикат из
`kernel/ProperZeroDivisorBoundary.lean:22`; новый файл импортирует его, а не
определяет заново, чтобы не расходиться с slice деления.

Поведение для `finite operand decoration` с `decoration ≠ ILL`:

| Условие | Результат |
|---|---|
| `isPointZero operand = true` | `some .nai` |
| `containsZero operand = true`, `isPointZero operand = false` | `none` |
| `containsZero operand = false` | `some (.finite (inv operand h) decoration)` |

`h : avoidsZero operand` выводится из `containsZero operand = false` теоремой
`containsZero_eq_false_iff_avoidsZero` (`BoundaryStateModel.lean:60`), поэтому
`inv` никогда не вызывается на zero-containing паре и `1/0 = 0` в ℚ
недостижимо. **Только в zero-free ветке** decoration сохраняется, а минимум
decoration не применяется (унарная операция). В point-zero ветке результат —
`.nai` с decoration `ILL`; в unbounded-ветке decoration результата нет.

`none` — мета-уровень «модель не специфицирует результат»: не `empty`, не
интервал и не утверждение о значении `1/0`.

### 2.3 Почему именно так

- `[0,0]`: здесь **модельное соглашение** finite rational Kaucher — `NaI`.
  Это не утверждение о IEEE 1788: в set-based flavor `1/[0,0] = empty`, а NaI
  означает «не интервал»; flavors расходятся. Compiled-ядро при `0 ∈ pro`
  бросает `ValueError` (`interval_arithmetics.pyx:466–467`), а
  `_reciprocal_bounds` даёт `(NAN, NAN)` только для `[0,0]`
  (`interval_arithmetics.pyx:197–200`). Соответствие IEEE flavor или compiled
  поведению **не заявляется** и добавлено в `excluded_claims` как
  `IEEE_1788_inverse_conformance`.
- Невырожденный zero-containing proper интервал: результат unbounded, а в
  конечной рациональной модели нет `±∞`; честно возвращается `none`.
- Zero-free proper интервал: `inv` определён, результат точен; decoration
  сохраняется. Этот закон **доказывается этим же slice**, чтобы не заявлять
  coverage, которого нет в Lean.
- improper-операнды исключены: их set-семантика не совпадает с `pro`, на
  которой построен `containsZero`, а сильный inverse-закон без `IsProper`
  ложен (`[2,1]`).

### 2.4 Теорема

Одна узкая theorem с тремя законами:

```text
proper_zero_inverse_boundary_laws
```

1. `isPointZero operand = true` → результат `some .nai`.
2. `containsZero operand = true`, `isPointZero operand = false` → `none`.
3. `containsZero operand = false` → `some (.finite (inv operand h) decoration)`.

Правила `nai`/`empty`/`ILL` для этой функции остаются определением, но **не**
входят в bound claim и не проверяются Python checker; POST-документ обязан
сказать это явно.

### 2.5 Явно вне среза

- full iff-классификация Kaucher zero divisors и true division by `[0,0]`
  как алгебраический результат (WP-2 шаг 2);
- improper zero divisors, unbounded/`±∞`-результаты, точки с NaN;
- exception flags Python decorated-слоя (`decorations.py`) и поведение
  `inv` в compiled-ядре (оно бросает `ValueError` при `0 ∈ pro`);
- IEEE-1788 flavor conformance (set/cset inverse), binary64, IEEE-754 rounding,
  `fenv`, libm, Cython и compiled conformance;
- powers, transcendental-операции и Stage 3/4/5 claims.

## 3. Идентификаторы

```text
bound_claim: kernel.proper_zero_inverse_boundary.v1
theorem:     proper_zero_inverse_boundary_laws
proof_file:  kernel/ProperZeroInverseBoundary.lean
checker:     ip.check_proper_zero_inverse_boundary_proof
```

ID не содержит `verified`; `external_hypotheses` пустые. Claim остаётся внутри
`stage6`/`declared`; freeze-tag, toolchain pin и `ORACLE_NON_CLAIMS` не меняются.

## 4. Ожидаемые excluded_claims

Базовый набор `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` сохраняется **полностью**,
включая `division_support`; добавление `full_division_support` не снимает базовый
non-claim. Все существующие записи registry/spec сохраняют свои наборы.
Дополнительно для нового claim:

```text
full_division_support
full_inverse_support
inverse_by_zero_enclosure
zero_containing_inverse
nondegenerate_zero_divisor_inverse
unbounded_inverse_results
improper_zero_divisor_inverse
IEEE_1788_inverse_conformance
point_value_enclosure
dag_evaluation_enclosure
solution_set_enclosure
optimal_or_sharp_enclosure
global_range_optimality
```

## 5. Схема Python checker

Inputs:

```text
operand, result : decorated states
```

`result` — `Option DecoratedInterval`:

- `{"kind": "none"}` → `('none',)` (строгий sentinel: никаких лишних полей);
- `{"kind": "nai", "decoration": "ILL"}` → `('nai',)`;
- `{"kind": "finite", "endpoints": [...], "decoration": "..."}` → finite state.

Malformed/missing `result` отклоняется и не смешивается с `none`;
`empty`/`nai`/`ILL` в `operand` отклоняются как вне scope, и это проверяется
явным fact’ом, а не только парсером.

**Формула пересчёта.** Для zero-free operand checker обязан вычислять
`(1 / lower, 1 / upper)`, как `inv` в `Basic.lean:135–137`. Запрещено
использовать `_rational_reciprocal` (`proof_carrying.py:9769–9775`), который
даёт `(1 / upper, 1 / lower)` и соответствует `reciprocal`, а не `inv`.
Decoration в этой ветке сохраняется.

`checked_facts` (все — импликации/отрицания, которые истинны для честного
witness и становятся ложными при подмене, по образцу
`LEVEL3_PROPER_ZERO_DIVISOR_ADR.md:199–203`):

```text
operand_state_decoded
result_state_decoded
operand_proper_holds          -- finite → proper
decoration_not_ill_holds      -- ¬ ILL
point_zero_law_holds          -- isPointZero → nai
zero_divisor_law_holds        -- containsZero ∧ ¬ isPointZero → none
zero_free_law_holds           -- ¬ containsZero → finite (1/lower,1/upper)
result_matches_recomputed
proper_zero_inverse_boundary_holds
```

Negative tests обязаны покрывать: improper operand (в том числе zero-free
`['2','1']`), `[0,0]` → `none` и → `empty`, невырожденный zero divisor →
endpoints и → `nai`, zero-free → подменённые endpoints (в частности
подстановка `reciprocal` вместо `inv`) и decoration, malformed `none`,
подмену `none` на `empty`, `empty`/`nai`/`ILL` operand, чужой claim, stale hash
и false contract flags.

## 5.1 Governance-чеклист slice’а

- `_PROPER_ZERO_INVERSE_SPEC` в `proof_carrying.py` и его `excluded_claims`;
- `__all__` и exports в `intvalpy/kernel/__init__.py`;
- `_TRUSTED_BASE_CHECKERS` в `proof_carrying.py`;
- `allowed_bound_claims` в `proofs/toolchain.json`;
- registry theorem, manifest (`stage6`/`declared`, proof hash), docs section,
  POST-документ с явной границей coverage;
- focused-тесты + доказательство отсутствия `sorry/admit`.

## 6. Критерии приёмки

- Lean-файл компилируется и входит в `IntvalpyKernel`;
- Python checker пересчитывает все три закона и строгий `Option`-sentinel;
- registry/toolchain/manifest/docs согласованы;
- fresh-context аудит подтверждает: `NaI` не смешивается с `empty`, `[0,0]`
  не даёт endpoint result, unbounded-случай не заявлен, improper operands
  исключены, WP-1 inverse-законы не изменены.

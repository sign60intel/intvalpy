# ADR: WP-3 — побитовая модель binary64 и первый rational-decoding slice

Дата: 2026-11-29

Статус: accepted after independent review; proof-код может начинаться только после отдельного коммита этого ADR.

Основание: `GAP_LEVEL3_PLAN.md` WP-3, §6 (D1, D2); `LEVEL3_PLAN.md` §§Stage 3, 5;
`proofs/GAP_AUDIT_FINAL.md` C3/C4; `GAP_AUDIT_SCHEME.md`; `PACKAGE_BASIS.md`;
`proofs/kernel/OutwardRounding.lean`, `proofs/kernel/OutwardArithmetic.lean`,
`proofs/kernel/RoundingContext.lean`, `proofs/kernel/Stage5Mirror.lean`,
`proofs/kernel/Stage5Reference.lean`; `intvalpy/kernel/proof_carrying.py`;
`CURRENT_DESC.md` (решения D1 и D2).

---

## 1. Решения пользователя

- **D1:** push в родительский репозиторий не выполняется до окончания
  реализации Level 3. Все WP-3 артефакты коммитятся локально на `master`.
  После окончания реализации Level 3 требуется отдельное явное подтверждение
  пользователя перед push; текущее решение не даёт автоматического разрешения.
- **D2:** выбрана собственная **побитовая модель binary64** в Lean: sign,
  biased exponent, mantissa. Модель должна быть executable. Описание интерфейса
  с реальным `double` и LLVM/Cython появляется в WP-3 только как non-claim;
  фактическая связь и conformance являются предметом отдельного решения в WP-5.

Рациональная fixed-step модель из `OutwardRounding.lean` сохраняется как прежний
Stage 3 spec slice и не заменяется молча. Она остаётся рациональной квантовой
сеткой, а не моделью IEEE-754 double.

## 2. Почему ADR нужен до proof-кода

Текущий C4 открыт: в Lean нет binary64-модели; есть только рациональная сетка
`unit/steps/limit`, симметричный `clamp` и Int64-зеркало Stage 5. `IEEE_754_rounding`
остаётся в `excluded_claims`. ADR фиксирует представление, границы и имена
новых ID до того, как будет написан первый proof-срез.

## 3. Модель

### 3.1 Битовый контейнер

Новая модель должна использовать только конечные натуральные поля с явными границами:

```text
Binary64Bits:
  sign     : Bool
  exponent : Nat, 0 ≤ exponent < 2048
  mantissa : Nat, 0 ≤ mantissa < 2^52
```

Для slice 3a базовый контейнер и функции задаются так:

```lean
structure Binary64Bits where
  sign     : Bool
  exponent : Nat
  mantissa : Nat

def encodePositiveNormal
    (exponent mantissa : Nat)
    (exponent_ge_one : 1 ≤ exponent)
    (exponent_le_2046 : exponent ≤ 2046)
    (mantissa_lt : mantissa < 2^52) : Binary64Bits

def decodePositiveNormal (bits : Binary64Bits) : ℚ
```

`decodePositiveNormal` определена как точная рациональная формула из §3.3
даже для произвольного контейнера, но slice 3a и его theorem используют только
аргументы с proof-полями выше. Нотация `decode(0, e, m)` в §3.3 означает
`decodePositiveNormal` на контейнере с `sign = false` и данными `e`, `m`.

Модель не использует Lean `Float` как объект доказательства. `Fin 2048` и
`Fin (2^52)` допустимы как альтернативная реализация полей, но не меняют
внешний контракт.

### 3.2 Классы битовых паттернов

- `exponent = 0`: zero/subnormal, в первый slice не входит;
- `1 ≤ exponent ≤ 2046`: normal finite;
- `exponent = 2047`: infinity/NaN, в модель первого slice не входит и остаётся
  явным non-claim.

Первый slice описывает только **положительные normal finite** паттерны:
`sign = false`, `1 ≤ exponent ≤ 2046`.

### 3.3 Точное рациональное значение

Для normal finite паттерна:

```text
decode(0, e, m) = (2^52 + m) * 2^((e : ℤ) - 1075)
```

где `(e : ℤ) - 1075` — целый показатель, а всё вычисление проводится в `ℚ`.
Диапазон `e ∈ [1, 2046]` даёт показатели `[-1074, 971]`. Никакой binary64
арифметики и никаких округлений в ℚ на этом шаге нет: `decode` — точное
отображение битов в рациональное число.

`encodePositiveNormal` строит канонический битовый контейнер из `(e, m)`;
он не предназначен для перевода произвольного ℚ-числа в binary64. Обратное
превращение `ℚ → bits` будет отдельным slice про outward rounding.

### 3.4 Зарезервированные классы и политика

Эта политика фиксируется до proof-кода:

- `exponent = 0` — zero/subnormal. В 3a не декодируется и не моделируется;
  будущий slice между zero и subnormal различается явно и получает отдельный
  claim. `underflow` и subnormal не остаются неявной частью 3a.
- `1 ≤ exponent ≤ 2046` — normal finite. Именно этот класс покрыт 3a, с
  ограничением `sign = false`.
- `exponent = 2047` — infinity/NaN. В 3a не декодируется. Любой claim про
  `NaN_infinity_enclosure` или finite/infinite conformance остаётся вне границ
  3a и требует отдельного slice и отдельного non-claim/contract-решения.
- `overflow` и `underflow` не моделируются как насыщение `clamp` из прежней
  рациональной сетки. Для 3a нет утверждений о значениях вне диапазона; существующие
  `out_of_range_enclosure` и `out_of_range_overflow_enclosure` не снимаются.
- Процессный `fenv`, rounding mode и exception flags не входят в модель 3a.
  Checker работает только с `Nat`, `Bool` и `Fraction`, поэтому его решение
  не зависит от процессного rounding state. Будущий slice 3e может описать
  интерфейс контекста, но не заявляет проверенного C `fenv`.
- Реальная связь битов с конкретным double, LLVM или Cython не является частью
  WP-3-доказательств; она остаётся non-claim до прямо разрешённого WP-5 slice.

## 4. Slice 3a — decode/encode положительных normal finite значений

### 4.1 Теорема

```lean
theorem binary64_positive_normal_decode_encode
    (exponent mantissa : Nat)
    (exponent_ge_one : 1 ≤ exponent)
    (exponent_le_2046 : exponent ≤ 2046)
    (mantissa_lt : mantissa < 2^52) :
  decodePositiveNormal
      (encodePositiveNormal exponent mantissa
        exponent_ge_one exponent_le_2046 mantissa_lt) =
    (2^52 + mantissa) * (2 : ℚ) ^ ((exponent : ℤ) - 1075)
```

Теорема покрывает только round-trip `bits → ℚ` для канонических positive normal
паттернов. Она не доказывает, что произвольное ℚ-число представимо в binary64,
и не доказывает `round_down`/`round_up`.

### 4.2 Claim и checker

Соответствие идентификаторов:

| Роль | Значение |
|---|---|
| claim ID и theorem ID в registry/manifest | `kernel.binary64_positive_normal_decode.v1` |
| Lean declaration | `binary64_positive_normal_decode_encode` |
| proof file | `kernel/Binary64PositiveNormal.lean` |
| checker | `ip.check_binary64_positive_normal_decode_proof` |

Wire-формат `inputs` checker’а:

```text
sign     : Bool (только false)
exponent : int  (точное целое, 1 ≤ exponent ≤ 2046)
mantissa : int  (точное целое, 0 ≤ mantissa < 2^52)
value    : {numerator: int, denominator: int>0}  // точная Fraction
```

Float, строки, вещественные числа и любые нецелые битовые поля отклоняются
парсером. `value` не может быть объявлен как binary64 float.

`checked_facts` и их семантика:

```text
bits_decoded                         — sign/exponent/mantissa успешно разобраны как точные целые поля;
sign_positive_holds                  — sign = false;
exponent_normal_holds                — 1 ≤ exponent ≤ 2046;
mantissa_field_holds                 — 0 ≤ mantissa < 2^52;
value_rational_holds                 — value имеет вид numerator/denominator с denominator > 0;
value_matches_recomputed             — объявленное value совпадает с decode(bits) в Fraction;
decode_encode_holds                  — decodePositiveNormal(encodePositiveNormal(e,m,...)) совпадает с пересчитанным value;
binary64_positive_normal_decode_holds — конъюнкция всех фактов и выполнение claim.
```

Checker независимо пересчитывает все перечисленные bool-факты из битовых полей,
требует, чтобы каждое объявленное значение совпало с пересчитанным, и
дополнительно строго требует `True` для `bits_decoded`, `value_rational_holds`,
`value_matches_recomputed`, `decode_encode_holds` и
`binary64_positive_normal_decode_holds` как integrity-фактов. Он не читает
`is_certified`, declared conformance flags и не принимает внешних гипотез.

### 4.3 Negative tests

- sign `true`, exponent `0` или `2047`, mantissa `≥ 2^52`;
- нецелые или нерациональные поля, пропущенные поля, лишние float-поля;
- подмена `value`, ложные или пропущенные checked facts;
- stale hash, чужой claim, чужой checker version;
- попытка объявить IEEE/compiled/outward/overflow conformance через
  дополнительные флаги.

## 5. Отложенные slice WP-3

ADR фиксирует порядок, но не реализует эти slice в этом коммите:

| Slice | Содержание | Claim-префикс |
|---|---|---|
| 3b | `round_down`/`round_up` как outward для positive normal ℚ-значений внутри безопасного диапазона | `kernel.binary64_normal_outward_rounding.v1` |
| 3c | outward `+ - × /` на binary64 bit patterns | `kernel.binary64_outward_arithmetic.v1` |
| 3d1 | zero/subnormal паттерны `exponent=0` | отдельный claim и theorem |
| 3d2 | overflow/underflow и политики вне диапазона | отдельный claim и theorem |
| 3d3 | infinity/NaN или явное подтверждённое исключение | отдельный claim и theorem |
| 3e | `fenv`-независимость checker’а и описание интерфейса с LLVM/Cython | отдельный claim/build slice |

Каждый slice — одна theorem + один claim + один checker + POST-документ +
focused tests + fresh-context аудит. Снятие `IEEE_754_rounding` из
`excluded_claims` производится только в том slice, где outward-rounding
действительно доказан, и только для объявленной области. Во всех slice WP-3
интерфейс с LLVM/Cython является описанием и non-claim; реальная связь с double
и любая compiled conformance остаются за пределом WP-3 и требуют отдельного
решения в WP-5.

## 6. Границы 3a

Slice 3a **не заявляет**:

- outward rounding, IEEE-754 conformance или full binary64 conformance;
- binary64 арифметику `+ - × /`;
- overflow, underflow, subnormal, NaN, Infinity;
- процессный `fenv`, exception flags, C/Cython/LLVM conformance;
- снятие прежних Stage 3 non-claims;
- уровень `verified` или Level 3 declaration.

Существующие claim/theorem ID `kernel.directed_rounding_bounds.v1`,
`kernel.outward_operation_endpoints.v1`, `kernel.rounding_context_restoration.v1`,
`kernel.stage5_reference_rounding.v1` не изменяются. Зарезервированные имена
из `RoundingFormat`, `roundDown`, `roundUp`, `Mode`, `State`, `outwardInterval`
не переиспользуются для новой модели без явного префикса `binary64`.

## 7. Governance

```text
new claim:  kernel.binary64_positive_normal_decode.v1
new theorem ID: kernel.binary64_positive_normal_decode.v1
proof file: kernel/Binary64PositiveNormal.lean
```

ID не содержит `verified`; `external_hypotheses` пусто; manifest остаётся
`stage6`/`declared`; freeze-tag, toolchain pin и `ORACLE_NON_CLAIMS` не
изменяются; `allowed_bound_claims` растёт ровно на один claim в slice 3a.

Базовый набор `_RATIONAL_ALGEBRAIC_CORE_NON_CLAIMS` сохраняется полностью,
включая `IEEE_754_rounding`, `compiled_binary64_conformance` и
`compiled_fenv_conformance`. Для slice 3a добавляются только его собственные
non-claims:

```text
full_binary64_conformance
binary64_arithmetic
binary64_outward_rounding
fraction_to_binary64_conversion
overflow_underflow_subnormal
NaN_infinity_enclosure
fenv_state
observed_endpoints_produced_by_the_declared_binary
compiler_flags_conformance
observed_float_inputs
```

Известный дрейф формулировки external hypothesis
`rational_enclosures_for_sqrt_exp_log_sin_and_cos_are_sound` между
`LEVEL3_PLAN.md`/`GAP_AUDIT_SCHEME.md` и `proof_carrying.py` в этом ADR не
исправляется и не используется как основание для нового claim.

## 8. Критерии приёмки slice 3a

- отдельный Lean-файл входит в `IntvalpyKernel`;
- `lake build IntvalpyKernel` успешно, без `sorry/admit/unsafe/axiom`;
- axioms — `propext`, `Classical.choice`, `Quot.sound`;
- proof SHA совпадает с manifest;
- Python checker / spec / exports / trusted base / registry / toolchain /
  generated docs / POST-doc / focused tests согласованы;
- manifest/docs `--check`, focused tests, полный suite из `/tmp/opencode`,
  `git diff --check`;
- fresh-context аудит до коммита;
- локальный коммит на `master`, без push согласно D1.

## 9. Результат независимого ревью

Первое fresh-context ревью дало `ADR_NEEDS_REVISION`: P0=0, P1=1, P2=7.

- P1: политика для NaN/Infinity, subnormal, overflow/underflow и `fenv` была
  отложена без фиксации, хотя D2 требует определить её до proof-кода.
- P2: опечатка в названии модели; неполная формулировка D1; отсутствие
  wire-формата `value` и семантики `checked_facts`; отсутствие явных сигнатур и
  таблицы соответствия ID; противоречие в отложенном slice 3d; неявная связь
  с double.

Все находки исправлены в §§1, 3.1, 3.4, 4.2 и 5. Повторное независимое ревью
дало `ADR_ACCEPTED`, P0/P1/P2 нет. Ревью не изменяло файлы; proof-код до этого
момента не писался.

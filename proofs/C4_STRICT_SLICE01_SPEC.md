# C4-strict slice 1 — negative-normal addition outward enclosure (spec)

Дата: 2026-12-08.
Baseline: `652294f` (slice 9 зелёный на 3 ОС).
Первый proof slice строгого пути C4: outward enclosure для точной суммы
двух negative normal binary64-паттернов в одном бинаде через симметрию
знака.

## 1. Что уже есть (измерено, не предполагается)

- WP-3 slices 3c1–3c4: outward `+ − × /` только для positive normal
  (`sign = false`), в одном бинаде.
- Slice 3b (`binary64_positive_normal_outward_rounding`): floor/ceil
  контейнеры для точного рационального значения, без гипотез о знаке.
- Slice 3d1/3d2/3d3/3e: positive zero/subnormal, finite-range boundary,
  infinity/NaN exclusion, fenv independence.
- `decodePositiveNormal` игнорирует поле `sign` (модуль).

**Не доказано**: machine-checked outward для операндов с `sign = true`
(ни для одной из четырёх операций), mixed-sign арифметика, связь с
реальным `double`/LLVM/Cython.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64NegativeNormalAddition.lean`:

```text
def decodeSigned (bits : Bits) : ℚ :=
  (if bits.sign then -1 else 1) * decodePositiveNormal bits
```

```text
theorem binary64_negative_normal_addition_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, left.sign = right.sign = true,
    left.exponent = right.exponent = E, mantissas < 2^52
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left + decodeSigned right
  ∧ decodeSigned left + decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — sign-флипнутые positive контейнеры (`negAdditionDownBits`
= positive up со `sign := true` и наоборот: отрицание меняет порядок).
Доказательство: `decodeSigned_of_sign_true` сводит подписанные декоды к
негированным модулям; `negAdditionDown/Up_decode` — к негированным
positive контейнерам; ядро — прямой вызов accepted slice 3b
(`binary64_positive_normal_outward_rounding`) на сумме модулей (как в
3c1, без недоказуемых `sign = false` гипотез — позитивная теорема 3c1
для переиспользования не подходит, т.к. требует `sign = false`);
финал — `linarith`. Без `sorry`/`admit`/`axiom`/`unsafe`.

По ходу slice: первая версия вызывала теорему 3c1 — отвергнуто, т.к.
её гипотезы `sign = false` невыполнимы на negative входах; вторая
версия шла через `rfl`-леммы о контейнерах — упрощено до прямого вызова
3b + `eup`/`edn` равенств.

### Python

- `BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM =
  'kernel.binary64_negative_normal_addition.v1'`.
- `_BINARY64_NEGATIVE_NORMAL_ADDITION_SPEC` (`external_hypotheses = ()`,
  19 checked facts: sign-флаги + зеркало 3c1 с перевёрнутыми
  контейнерами).
- `binary64_negative_normal_addition_facts`: точный `Fraction`-пересчёт
  модулей, подписанных декодов (`-magnitude`), суммы, scaled average,
  swapped контейнеров (`down = (E+1, ceil)`, `up = (E+1, floor)`),
  обоих неравенств.
- `check_binary64_negative_normal_addition_proof` (декораторы
  `@_binary64_normalized_checker` / `@_binary64_normalized_facts`,
  wire hardening как в 3c1) + запись в `_TRUSTED_BASE_CHECKERS`.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 104
  (`excluded_claims` = список 3c1 + `binary64_negative_subtraction`,
  `binary64_negative_multiplication`, `binary64_negative_division`,
  `mixed_sign_binary64_arithmetic`; порядок синхронизирован со spec).
- `proofs/toolchain.json`: +1 allowed claim, 98 → 99.
- `proofs/lakefile.toml`: root `kernel.Binary64NegativeNormalAddition`.
- manifest (97 proof files, 104 теоремы) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_negative_normal_addition_core.py` (19 тестов):
экспорт, spec (включая 4 новых non-claim токена), trusted-base,
4 ветви CASES (зеркало 3c1 со `sign=True`), swap-контейнеры
(`down=ceil`), negative-факты, отрицательные (split, endpoints,
exponent, patterns incl. `sign=False` reject, output bits incl.
unswapped reject, wire hardening, envelope, hash), документационный
контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Для strict-прохода
  нужны также negative sub/mul/div, mixed-sign, cross-binade и —
  главное — связь модели с реальным `double`/LLVM/Cython (WP-5, C5
  strict `OPEN` по дизайну).
- НЕ снимает non-claims (31 excluded, включая `IEEE_754_rounding`,
  `full_binary64_outward_rounding`, `real_double_link`,
  `compiled_binary64_conformance`); `global_argument_reduction`
  остаётся excluded.
- НЕ трогает 3c1–3c4/3d/3e, `_TRUSTED_BASE_BOUNDARY`, stage/status
  manifest, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict slice 2 (кандидат): negative-normal subtraction outward
(знак разности зависит от порядка модулей — нетривиальный sign-case
разбор) либо negative-normal multiplication (знак `+`, модули
перемножаются). Level 3/4 не объявляется без отдельного решения
владельца.

# SUITE_THESAURUS — русскоязычный глоссарий терминов сюиты

Дата: 2026-12-10.
Статус: справочный документ. Не доказательство и не governance-решение.
Идентификаторы claim/non-claim в коде, registry, manifest и docs остаются
английскими; перевод здесь — только пояснительный.

## 1. Ключевой термин

**non-claim** — «не-утверждение» (также «незаявляемое утверждение»):
утверждение, которое сюита сознательно **не** заявляет и оставляет вне
доказанного объёма. Это не «опровергнутое» утверждение, а фиксация границы:
«здесь мы ничего не доказываем и не обещаем».

Связанные термины:

| Английский | Русский |
|---|---|
| claim | утверждение (заявляемое) |
| non-claim | не-утверждение |
| excluded claim | исключённое утверждение |
| external hypothesis | внешняя гипотеза |
| trusted base | доверенная база |
| trusted boundary | доверенная граница |
| certificate | сертификат |
| checker | проверяющий (checker) |
| machine-checked | машинно-проверенный |
| scoped / strict | в заявленном объёме / строгий |
| outward rounding | округление наружу |
| enclosure | включение (интервальное) |
| refinement | уточнение (refinement) |
| attestation | аттестация (runtime-наблюдение) |

## 2. Глобальные non-claims (10)

| Идентификатор | По-русски |
|---|---|
| `machine_checked_transcendental_theorems` | machine-checked теоремы о трансцендентных функциях в полном объёме |
| `verified_compiled_kernel` | верифицированное скомпилированное ядро |
| `solver_decides_its_own_acceptance` | solver сам принимает решение о приёме сертификата |
| `full_binary64_conformance` | полное соответствие binary64 |
| `compiled_fenv_conformance` | соответствие скомпилированного `fenv` (floating-point environment) |
| `machine_checked_series_remainders` | machine-checked оценки остатков рядов в общем виде |
| `verified_libm_conformance` | верифицированное соответствие libm |
| `global_argument_reduction` | глобальная редукция аргумента (libm-style) |
| `stage5_extracted_kernel_implementation` | реализация extracted-ядра Stage 5 как таковая |
| `extracted_c_binary_conformance` | соответствие извлечённого C-бинаря |

## 3. ORACLE_NON_CLAIMS (5)

| Идентификатор | По-русски |
|---|---|
| `cython_conformance` | соответствие Cython-реализации |
| `compiled_binary64_conformance` | соответствие скомпилированного binary64 |
| `verified_kernel_implementation` | верифицированная реализация ядра |
| `full_binary64_coverage` | полное покрытие binary64 |
| `out_of_range_enclosure` | включение для значений вне диапазона |

## 4. Часто встречающиеся per-suite токены

| Идентификатор | По-русски |
|---|---|
| `IEEE_754_rounding` | округление по IEEE-754 |
| `Cython_extension_conformance` | соответствие Cython-расширения |
| `transcendental_operations` | трансцендентные операции в общем виде |
| `out_of_range_overflow_enclosure` | включение при выходе за диапазон / переполнении |
| `real_double_link` | связь с реальным `double` |
| `rounding_mode_conformance` | соответствие режимов округления |
| `overflow_underflow_subnormal` | переполнение, антипереполнение, субнормали |
| `NaN_infinity_enclosure` | включение NaN/бесконечности |
| `fenv_state` | состояние `fenv` |
| `observed_endpoints_produced_by_the_declared_binary` | наблюдаемые концы, произведённые заявленным бинарём |
| `compiler_flags_conformance` | соответствие флагов компилятора |
| `observed_float_inputs` | наблюдаемые float-входы |
| `signed_zero_semantics` | семантика знакового нуля (`−0`) |
| `binary64_positive_result_difference` | положительная разность в binary64 |
| `binary64_negative_result_difference` | отрицательная разность в binary64 |
| `binary64_zero_difference` | точная нулевая разность в binary64 |
| `binary64_zero_sum` | точная нулевая сумма в binary64 (покрыта сл. 63) |
| `stage5_extracted_kernel_implementation` | реализация extracted-ядра Stage 5 |
| `extracted_c_binary_conformance` | соответствие извлечённого C-бинаря |
| `verified_compiled_kernel` | верифицированное скомпилированное ядро |

## 5. Правила использования

- В коде, registry, manifest, generated docs и identifier'ах — только
  английские идентификаторы.
- Русский перевод — для SPEC/AUDIT, обзоров и коммуникации.
- Нельзя заменять идентификатор переводом в wire-полях, claim ID или
  `excluded_claims`: это сломает контракты checker'ов.
- Список non-claims не расширяется и не снимается переводом; снятие —
  только отдельным ADR/owner-решением.

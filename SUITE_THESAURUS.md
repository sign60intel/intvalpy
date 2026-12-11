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

## 2. Глобальные non-claims (11)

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
| `book_theorems_are_not_machine_checked` | корпус теорем книги не формализован (кроме позиций `M` в `BOOK_THEOREM_INDEX.md`) |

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

## 6. Governance-слой («governance-настройка»)

**Governance-слой** — это совокупность явных решений, записей и инвариантов
вокруг proof-кода, которые фиксируют: что именно заявлено, кем разрешено,
на какой границе и при каких доказательствах. Это не доказательство и не
код; это «дисциплина границы».

Зачем он нужен:

- proof-код отвечает на вопрос «верно ли это в модели»;
- governance отвечает на вопросы «что мы этим заявляем», «кто это разрешил»,
  «что осталось non-claim», «на каком SHA это подтверждено»;
- без него легко незаметно расширить scope (снять non-claim, объявить
  closure, поменять stage/status) и потерять доверие ко всей сюите.

Типичные артефакты governance-слоя:

| Артефакт | Роль |
|---|---|
| ADR (`LEVEL3_*_ADR.md`) | фиксирует решение до proof-кода: scope, trust boundary, non-goals |
| SPEC / AUDIT (`*_SPEC.md`, `*_AUDIT.md`) | что делает slice и его узкая проверка |
| `theorem_manifest.json` | `stage` / `status`, состав теорем и файлов |
| `toolchain.json` | pinned toolchain, allowed claims, аксиомы |
| freeze-tag | замороженная граница, на которую ссылаются evidence |
| `excluded_claims` / non-claims | явный список того, что не заявляется |
| completion records (D6–D10) | волевые решения владельца и их последствия |
| gate records (GATE-3/4/5) | статус прохождения критериев |
| `SUITE_RESPONSIBILITY_MAP.md` | кто за что отвечает |
| `SUITE_PATHS.md` | рекомендуемая последовательность работ |

Правила governance-слоя:

1. Любое изменение scope (новый claim, снятие non-claim, новый trust layer,
   closure, смена stage/status) — только отдельным ADR/решением владельца.
2. Решение фиксируется в отдельном документе и коммите, а не «молча» в коде.
3. Evidence привязывается к конкретному SHA и CI run.
4. Scoped и strict статусы ведутся раздельно; scoped не превращается в strict
   автоматически.
5. Governance-документ сам по себе ничего не доказывает и не разрешает —
   он только фиксирует уже принятое решение.
6. Изменение `_TRUSTED_BASE_BOUNDARY`, spec-функций или claim-метаданных
   требует регенерации `doc/src/proof_specs.rst` и проверки покрытия **тем же
   коммитом**: `python doc/generate_proof_specs.py` +
   `python tools/book_coverage.py --write-map` (если менялся индекс) +
   `python tools/book_coverage.py --check`. Иначе CI падает на stale-документе
   (урок `3d29f50`/`2e9b3ec`).

Примеры governance-решений в этой сюите: D5 (F-05), D6 (`stage6` /
`scoped_only`), D7/D8 (C6/F-04), D9 (новая frozen boundary), D10 (strict C5
closure — **отозван**), а также scoped Level 3 wording decision.

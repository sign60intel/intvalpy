# WP-5 — completion review (Stage 5 compiled conformance, scoped)

Дата: 2026-12-06.
Тип: сводный технический review WP-5 (Stage 5 compiled conformance, вариант C —
extracted kernel с Python binding, ADR `3746759`). Это НЕ независимый review
и НЕ Level 3 declaration. Каждый slice имеет собственный narrow audit
(`AUDIT64`–`AUDIT67`) с verdict `AUDIT_CLEAN` (P0/P1/P2 = 0).

## 1. Pinned snapshot

```text
baseline WP-5 (D4 ADR) : 3746759 (Accept WP-5 D4 extracted-kernel ADR)
HEAD                   : 0ecc25e (WP-4 slice 40)
manifest stage         : stage6 / scoped_only (без изменений за WP-5)
theorems               : 94 (82 на закрытии wire-serialization slice + 12 WP-4 directed-rounding)
proof files            : 87
allowed claims         : 89
live checkers/claims   : 112 / 112 (включая 5 stage5 checker'ов)
full suite             : Ran 3517 tests — OK (skipped=4)
stage5 focused         : 160 tests — OK (skipped=4, native attestation без библиотеки)
manifest --check       : current (exit 0)
docs --check           : current (exit 0)
Windows                : native Stage 5 attestation только Ubuntu (tests.yml)
verified_compiled_kernel : остаётся в excluded_claims (до WP-9)
```

## 2. Состав WP-5 (что сделано)

Вариант C (ADR `3746759`): исполняемый артефакт — C, эмитированный из
core-only модуля `proofs/kernel/Stage5Mirror.lean`, скомпилированный в
`libstage5_reference.so` скриптом `proofs/build_stage5_reference.sh` и
загружаемый только через ctypes-биндинг `intvalpy/kernel/stage5_reference.py`
при наличии построенного артефакта. Формальная связь — refinement-слой
`proofs/kernel/Stage5Reference.lean`, связывающий экспортируемые `Int64`
entry points с доказанным integer mirror и Stage 3 outward-rounding
спецификацией.

| Slice | Содержание | Коммит |
|---|---|---|
| D4 ADR | выбор варианта C (extracted kernel + Python binding) | 3746759 |
| extracted endpoint order (+P2 gaps) | machine-checked связь mirror ↔ Stage 3 roundDown/roundUp | 0d00a60, 0035401 |
| attested native witness ADR | native attestation как runtime-наблюдение | da93547 |
| exported endpoint order | экспортируемые Int64 wrappers + native attestation (Ubuntu) | b54562a |
| Cython regression-bridge ADR | runtime-checked boundary invariant вместо broad hypothesis | f566d25 |
| bridge role | конечная role-классификация: bridge/reference claims ≠ conformance proof | 9027519 |
| wire serialization (+ADR) | конечный finite multiset lemma + checker binding exact wire + digest | 6bfe586, 88b0f28 |
| CI gating | native Stage 5 rebuild только в Ubuntu tests job | 6053fcf |

## 3. Verdict по exit-критериям WP-5

Из `GAP_LEVEL3_PLAN.md §WP-5`:

1. **"Решение D4"** — ДА. Вариант C принят (ADR `3746759`); варианты A/B
   отклонены с обоснованием.
2. **"Зафиксировать compiler version и флаги, запрещающие reassociation"** —
   ДА. `proofs/build_stage5_reference.sh` пинит cc (clang 22.1.8), binutils,
   gcc-14 runtime и флаги `-fno-fast-math -ffp-contract=off
   -fno-associative-math` с явным запретом reassociation-флагов;
   `test_stage5_ci_contract` проверяет pinned compiler image / build script /
   library path в `tests.yml`. Integer-only extraction делает reassociation
   неприменимой — это scope-факт, не proof о real `double`.
3. **"Снять hypothesis
   `cython_conformance_is_a_regression_bridge_not_a_kernel_proof`"** — ДА.
   ADR `f566d25` заменил broad hypothesis на runtime-checked boundary
   invariant; гипотеза отсутствует в `external_hypotheses` (проверено
   `test_stage5_integration` и живым `trusted_base_boundary_facts`).
4. **"Доказать или явно сузить
   `proof_inputs_faithfully_serialize_the_mathematical_objects`"** — ДА.
   Wire-serialization slice (`6bfe586`, ADR `88b0f28`): конечный multiset lemma
   + checker binding exact built-in wire + canonical digest; гипотеза снята из
   `external_hypotheses`.
5. **Exit (C5): machine-checked связь между формальной спецификацией и
   реально исполняемым compiled ядром** — ДА в scoped sense.
   `Stage5Reference.lean` доказывает refinement mirror ↔ Stage 3;
   exported wrappers доказаны; native attestation (Ubuntu) подтверждает
   соответствие загруженной библиотеки. `verified_compiled_kernel` остаётся в
   `excluded_claims` до WP-9 (явное решение); IEEE-754 / `fenv` / libm /
   Cython / overflow / NaN / arbitrary-precision non-claims сохранены.

## 4. Границы (что НЕ заявляется)

- `verified_compiled_kernel` — остаётся excluded до WP-9 (явное решение).
- `stage5_extracted_kernel_implementation`, `extracted_c_binary_conformance` —
  остаются excluded.
- Нет proof о real `double`, hardware `fenv`, libm, Cython conformance, LLVM,
  overflow/underflow, NaN/Infinity, general arbitrary-precision.
- GATE-3 strict остаётся `BLOCKER` (C3/C4 strict открыты).
- GATE-4 не пройден; Level 3 не объявлен.
- Native attestation только на Ubuntu (`tests.yml`); proof job (3 ОС) строит
  только role/order/wire-контракты и пропускает native-attestation ветки
  (4 skipped).

## 5. Verdict

```text
WP-5 exit: SCOPED_SATISFIED (C5 scoped)
strict C5: OPEN
verified_compiled_kernel: remains excluded (until WP-9 explicit decision)
```

WP-5 закрыт в scoped sense. Дальше: WP-6 (снятие external hypotheses, GS-07)
или F-04/C6 (GATE-5) по выбору владельца. Level 3 не объявляется.

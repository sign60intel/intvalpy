# SUITE_RESPONSIBILITY_MAP — карта ответственности сюит

Дата: 2026-12-10.
Статус: измерительный документ. Не доказательство, не governance-переход,
не меняет manifest, claims, non-claims, stage/status или freeze-tag.
GATE-3/GATE-4/GATE-5 strict остаются непройденными; Level 3/4 не объявляются
без отдельного решения владельца.

## 1. Зачем этот документ

В проекте много параллельных «сюит»: C1–C10, WP-3/WP-4/WP-5/WP-6, C3-strict,
C4-strict, Stage 5, Level 4. У каждой — свой вопрос и своя граница. Этот
документ фиксирует, **какая сюита что доказывает, что она наследует как
non-claim и к какому гейту относится**, чтобы избежать двух ошибок:

- требовать от C4/C3-slice proof о реальном compiled-коде;
- объявлять strict C5 закрытым на основании scoped- или pinned-артефакта.

## 2. Оси ответственности

```text
модель (C1–C4)          : что математически верно в рациональной модели
conformance (C5)        : совпадает ли модель с реально исполняемым кодом
boundary (C9)           : какие гипотезы/пути вне доверенной границы
evidence (C6/F-04)      : есть ли remote 3-ОС proof logs на pinned SHA
completion (C7/C8/C10)  : manifest/docs, аксиомы, зафиксированная граница
```

Сюита может отвечать только на свой вопрос. Связь с compiled-кодом —
ответственность **C5**, а не C3/C4.

## 3. Карта сюит

| Сюита | Вопрос | Что доказывает | Явные non-claims | Гейт |
|---|---|---|---|---|
| C1 / C2 | корректна ли rational-модель? | `IR`/`KR`, empty/NaI/decorations, рациональная арифметика и inclusion laws | compiled conformance, real `double` | GATE-1/2 |
| WP-3 / C3-core | корректно ли outward rounding? | directed/outward bounds, `RoundingFormat`, positive-normal binary64 core | IEEE/fenv/compiled | GATE-3 |
| WP-4 rational witness (5) | есть ли рациональные bracket'ы? | `sqrt/exp/log/cos/sin`: `lo ≤ f(x) ≤ hi` на ограниченных доменах | compiled/libm/fenv, global reduction | GATE-4 |
| WP-4 directed rounding (5) | согласован ли bracket с rounding? | `roundDown ≤ f(x) ≤ roundUp` для тех же доменов | то же | GATE-4 |
| C3-strict slices 1–15 | полный elementary outward? | sin/cos period/symmetry/primary/full/tight, exp/log full/tight, sqrt full/tight | IEEE/fenv/libm, global reduction | GATE-4 |
| C4-strict slices 1–63 | покрыта ли binary64-матрица? | certificate-shape матрица G1–G7b: same/cross/auto × add/sub/mul/div/zero | real `double`, compiled/fenv, automatic policy F | GATE-3 |
| Stage 5 / C5 | совпадает ли модель с кодом? | extracted integer kernel: mirror ↔ spec, exported endpoints, pinned build + native attestation | real `double`, fenv, libm, Cython, LLVM, overflow/NaN, non-Linux | GATE-5 |
| C9 / WP-6 | где граница доверия? | снятые/суженные external hypotheses, два scope-токена | полнота transcendental, compiled conformance | GATE-5 |
| C6 / F-04 | есть ли remote evidence? | 3-ОС proof job на pinned SHA | содержание сверх проверенных контрактов | GATE-5 |
| WP-L4-* | solver library + pipeline? | solver corpus, instantiation, forms, pipeline, evidence, audit | Level 3 strict, universal LP/FE/maximality | Level 4 |

## 4. Кто отвечает за связь с compiled-кодом

Только **C5**. Внутри C5 есть два уровня:

```text
C5 scoped  : SCOPED_SATISFIED (WP-5)
             extracted integer kernel + refinement + native attestation (Ubuntu)
C5 strict  : OPEN
             needs real double / IEEE-754 / hardware fenv / libm /
             Cython / LLVM / overflow / NaN / non-Linux native builds
```

Даже strict-слайс `kernel.stage5_pinned_native_conformance.v1` (`ce8cdad`)
закрывает только pinned Linux x86_64 extracted integer kernel. D10 (closure)
отозван; статус strict C5 — `OPEN`.

## 5. Наследование non-claims

Каждая сюита объявляет non-claims в своём spec/registry; глобальная граница
(`_TRUSTED_BASE_BOUNDARY`) перечисляет 11 токенов, включая:

```text
machine_checked_transcendental_theorems
verified_compiled_kernel
full_binary64_conformance
compiled_fenv_conformance
machine_checked_series_remainders
verified_libm_conformance
global_argument_reduction
stage5_extracted_kernel_implementation
extracted_c_binary_conformance
solver_decides_its_own_acceptance
book_theorems_are_not_machine_checked
```

Правило: сюита не снимает чужой non-claim. Снятие — только отдельным
ADR/owner-решением и только там, где есть proof (пример: slice 40 снял
`machine_checked_series_remainders` у 8 теорем).

## 6. Гейты

```text
GATE-3 strict : C3 + C4 strict  → BLOCKER
GATE-4        : полный C3       → NOT PASSED
GATE-5 strict : C5 + C9 + C6 + F-04 → NOT PASSED (C5/C9 OPEN)
```

GATE-5 strict **не** становится PASSED от scoped C5 или от pinned-слайса,
пока strict C9 не закрыт и пока broad compiled conformance остаётся
non-claim.

## 7. Частые смешения

1. **«C4-slice должен доказать compiled-код»** — нет. C4 отвечает за
   certificate-shape матрицу в модели; compiled — C5.
2. **«Scoped C5 = strict C5»** — нет. Scoped — extracted integer kernel на
   Ubuntu; strict — broad compiled/double/fenv/libm/Cython/LLVM.
3. **«Native attestation = proof компилятора»** — нет. Attestation
   подтверждает загруженный pinned артефакт; семантика codegen/clang остаётся
   доверенной или требует C-verifier.
4. **«Level 4 corpus = Level 3 strict»** — нет. Level 4 solver corpus
   использует Level 3 как базу, но не закрывает strict C5/C9.
5. **«Refinement к Lean-зеркалу = refinement к сгенерированному C»** — нет.
   Между ними codegen и clang; для C-level refinement нужен отдельный
   VST/Frama-C/CompCert слой.

## 8. Текущий снимок (2026-12-10)

```text
HEAD                   : a93d7cc
manifest stage/status  : stage6 / scoped_only
theorems               : 173
proof files            : 166
toolchain claims       : 168
live checkers/claims   : 191 / 191
proof modules          : 144
full suite             : 5134 OK (skipped=4)
C5 scoped              : SCOPED_SATISFIED
C5 strict              : OPEN
C9 strict              : OPEN
GATE-3 strict          : BLOCKER
GATE-4                 : NOT PASSED
GATE-5 strict          : NOT PASSED
Level 3                : DECLARED_SCOPED (strict NOT CLAIMED)
Level 4                : NOT DECLARED
```

## 9. Правило изменения

Любое изменение scope сюиты (новый claim, снятие non-claim, новый trust
layer) требует отдельного ADR/SPEC + narrow audit + owner decision и
обновления этой карты тем же коммитом. Настоящий документ сам по себе
ничего не разрешает и не объявляет.

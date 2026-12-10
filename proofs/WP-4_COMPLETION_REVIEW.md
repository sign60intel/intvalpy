# WP-4 — completion review (Stage 4 elementary functions, scoped)

Дата: 2026-12-10.
Тип: сводный технический review WP-4 (элементарные функции, C3).
Это НЕ независимый review, НЕ completion audit Level 3/4 и НЕ объявление
Level 3/4. Каждый slice имеет собственный narrow audit (`AUDIT_CLEAN`).

## 1. Pinned snapshot

```text
HEAD                   : 0df48e6 (C3-strict slice 15, CI 3/3)
manifest stage/status  : stage6 / scoped_only (без изменений)
theorems               : 172
proof files            : 165
allowed bound claims   : 167
live checkers/claims   : 190 / 190
full suite             : Ran 5111 tests — OK (skipped=4)
freeze-tag             : stage6-scoped-only-freeze (не двигается)
verified IDs           : 0
Level 3                : DECLARED_SCOPED (strict NOT CLAIMED)
Level 4                : NOT DECLARED
```

## 2. Состав WP-4

### 2.1 Rational witness enclosures (5 slice, AUDIT59–63)

`sqrt`, `exp`, `log` (artanh tail), `cos`, `sin`: рациональные
witness-ограничения `lo ≤ f(x) ≤ hi` на ограниченных доменах, с
Mathlib-оценками и exact `Fraction`-проверкой.

### 2.2 Directed rounding (5 slice, WP-L4-1 35–39)

`exp`, `log`, `cos`, `sin`, `sqrt`: композиция rational witness с
bounded `roundDown`/`roundUp` (`roundDown ≤ f(x) ≤ roundUp`).

### 2.3 Governance (slice 40)

`machine_checked_series_remainders` снят из 8 exp/log/cos/sin теорем
(rational witness + outward rounding), где proof опирается на
Mathlib-оценки; для `sqrt` и системного уровня токен сохранён.

### 2.4 C3-strict slices 1–15 (WP-4-расширение)

- sin/cos: period reduction, symmetry reduction, primary enclosure,
  full outward, tight monotone ring, tight full, q-independent monotone
  ring, q-independent tight full.
- exp: full-range outward, tight full-range.
- log: full-range outward, tight full-range.
- sqrt: full-range outward, tight bracket, tight full-range.

### 2.5 Governance (slice 16)

`proofs/C3_ELEMENTARY_COMPLETENESS.md` — измерительная карта покрытия
элементарных функций, доменов, форм и сохранённых non-claims.

## 3. Verdict по exit-критериям WP-4

Из `GAP_LEVEL3_PLAN.md` WP-4 (GS-05):

1. `sqrt` перешёл от слабой границы `0 ≤ sqrt x ≤ max 1 x` к
   machine-checked outward enclosure с остатком — ДА.
2. `exp`, `log` — machine-checked ряд с явным remainder bound и
   argument reduction — ДА в scoped sense (unit ball / `[1,2]` и
   full-range через точное удвоение/дыадическую редукцию).
3. `sin`, `cos` — argument reduction и remainder bounds с
   machine-checked оценкой — ДА в scoped sense.
4. Каждая функция — отдельный slice со своим аудитом — ДА.
5. Результат связан с outward-моделью WP-3 — ДА.
6. Exit (C3): `machine_checked_transcendental_theorems` и
   `machine_checked_series_remainders` перестают быть excluded там, где
   есть proof; external hypothesis удалена или явно сужена — ЧАСТИЧНО.
   `machine_checked_series_remainders` снят в 8 теоремах (slice 40);
   `machine_checked_transcendental_theorems` остаётся на системном
   уровне (покрытие ограничено конкретными функциями/доменами/формами).
   Broad hypothesis
   `rational_enclosures_for_exp_log_sin_and_cos_are_sound` сужена до
   `other_transcendental_paths_are_outside_machine_checked_kernel_scope`
   в `_TRUSTED_BASE_BOUNDARY` (WP-6 exit record).

## 4. Границы (что НЕ заявляется)

- `machine_checked_transcendental_theorems` — остаётся excluded на
  системном уровне.
- `transcendental_operations`, `global_argument_reduction`,
  `IEEE_754_rounding`, `full_binary64_outward_rounding`,
  `rounding_mode_conformance`, `fenv_state`, `real_double_link`,
  `verified_compiled_kernel`, `verified_libm_conformance`,
  `Cython_extension_conformance` — остаются в `excluded_claims`.
- Нет общего libm-style argument reduction, compiled/IEEE-754/libm/fenv
  conformance, overflow/underflow, subnormal, NaN/Infinity, real `double`,
  LLVM/Cython.
- GATE-3 strict остаётся `BLOCKER`; GATE-4 не пройден; Level 3/4 не
  объявлены.

## 5. Verdict

```text
WP-4: SCOPED_SATISFIED (C3 scoped)
strict C3: PARTIAL
machine_checked_transcendental_theorems: preserved at system level
machine_checked_series_remainders: removed where proof exists (8 theorems)
global_argument_reduction: preserved
GATE-3 strict: BLOCKER
GATE-4: NOT PASSED
Level 3: DECLARED_SCOPED (strict NOT CLAIMED)
Level 4: NOT DECLARED
```

WP-4 закрыт в scoped sense. Дальше: strict C5/C9 (WP-5/WP-6 strict),
GATE-5 strict, strict completion audit и owner-решение. Удаление или
сужение системного `machine_checked_transcendental_theorems` — только
явным owner-решением.
EOF
echo done
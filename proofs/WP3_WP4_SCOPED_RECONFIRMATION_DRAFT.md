# WP-3 + WP-4 — scoped re-confirmation (DRAFT)

Дата: 2026-12-08.
Тип: scoped re-подтверждение по явному решению владельца.
Статус: `ACCEPTED (EXPLICIT_USER_DECISION)` (2026-12-08).
Baseline: `5c8be6a` (slice 8, Tests + Proof 3-ОС зелёные).

## 1. Scope re-подтверждения

Только scoped-прочтение двух пакетов, без изменения границы:

- WP-3 scoped protocol (`proofs/GATE3_REPORT.md:100-117`): исполнимая
  побитовая binary64-модель на `Nat`/`Bool`/`Fraction` + machine-checked
  outward-ограничения для объявленных positive normal/subnormal
  паттернов и локальных арифметических срезов. `IEEE_754_rounding`,
  `full_binary64_outward_rounding`, `rounding_mode_conformance`,
  `fenv_state`, `real_double_link`, compiled conformance остаются в
  `excluded_claims`.
- WP-4 slices C3-strict 1–8 (элементарные функции):
  1. `SinCosPeriodReduction` — снятие целых периодов;
  2. `SinCosSymmetryReduction` — симметрия к первичному интервалу;
  3. `SinCosPrimaryEnclosure` — in-ball series + грубая рамка `±1`;
  4. `SinCosFullOutwardEnclosure` — full outward (coarse outer);
  5. `SinCosMonotoneRing` — tight ring `1 ≤ |s| ≤ piHalfLo`;
  6. `SinCosTightFullOutwardEnclosure` — tight full (`q = twoPiLo`);
  7. `ExpFullOutwardEnclosure` — точное удвоение `exp x = (exp y)^(2^k)`;
  8. `LogFullOutwardEnclosure` — точная dyadic-редукция
     `log x = log y + k·log 2` со sign-selected концами.

Каждый slice: Lean-теорема без `sorry/admit/axiom/unsafe`, Python
claim/spec/facts/checker с точным `Fraction`-пересчётом, registry +
toolchain + manifest + docs, тестовый модуль, spec/audit,
`AUDIT_CLEAN` / `LEAN_VERDICT_PENDING_CI` → затем 3-ОС зелень.

## 2. Evidence на baseline `5c8be6a`

```text
manifest --check              : current (exit 0)
docs --check                  : current (exit 0)
git diff --check              : exit 0
axiom-объявления (^axiom/^unsafe) : нет
sorry/admit                   : нет
stage/status                  : stage6 / scoped_only (без изменений)
theorems / proof files        : 102 / 95
allowed bound claims          : 97
live checkers / claims        : 120 / 120
ORACLE_NON_CLAIMS             : 5 (без изменений)
external_hypotheses != []     : 0 теорем
trusted axioms                : Classical.choice, propext, quot.sound
PROOF_MODULES                 : 73 (== workflow proof.yml)
Tests 47721148327             : completed / success
Proof 47721148131             : completed / success (ubuntu + windows + macos)
полный unittest (wheel)       : Ran 3674 tests — OK (skipped=4, Stage 5 native)
freeze-tag                    : stage6-scoped-only-freeze (не двигается)
verified IDs added            : 0
```

## 3. Что re-подтверждение НЕ делает

- Не снимает strict `GATE-3 BLOCKER`, `GATE-4`/`GATE-5 NOT PASSED.
- Не превращает scoped C3/C4/C5/C9 в strict `CLOSED`.
- Не закрывает C4 strict (`real_double_link`, compiled conformance —
  WP-5, `OPEN` по дизайну) и C5 strict.
- Не меняет manifest, claims/non-claims, `library_sha256`, ADR,
  attested Stage 5 artifact; не добавляет `verified`.
- Не является completion audit и не объявляет strict Level 3 / Level 4.

## 4. Решение владельца

```text
decision : ACCEPTED (EXPLICIT_USER_DECISION) (2026-12-08)
scope    : SCOPED ONLY, граница 5c8be6a; strict статусы без изменений
```

Scoped WP-3 + WP-4 re-подтверждены на границе `5c8be6a`; strict статусы
без изменений.

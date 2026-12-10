# SUITE_PATHS — рекомендуемые пути развития сюит

Дата: 2026-12-10.
Статус: рекомендательный документ. Не доказательство, не governance-решение,
не меняет manifest, claims, non-claims, stage/status, freeze-tag или гейты.
Любое действие по этому плану требует отдельного ADR/SPEC + narrow audit +
owner decision.

Снимок на момент написания: `00f7e5e`, 173 теоремы, 166 proof files,
168 toolchain claims, 191/191 live checkers, 144 proof-модуля,
full suite 5134 OK (skipped=4); strict C5 `OPEN`, strict C9 `OPEN`,
GATE-3 strict `BLOCKER`, GATE-4 `NOT PASSED`, GATE-5 strict `NOT PASSED`;
Level 3 `DECLARED_SCOPED (strict NOT CLAIMED)`, Level 4 `NOT DECLARED`.

## 1. Главный принцип

Есть два способа «закрыть» пункт:

1. **Доказать** — новый slice + claim + checker + audit.
2. **Явно исключить** — owner-решение + ADR + non-claim + запись в
   `SUITE_RESPONSIBILITY_MAP.md`.

Для strict Level 3 это критично: real `double`, аппаратный `fenv`, libm,
Cython, LLVM — это не «ещё один slice», а многолетняя верификация
компилятора/рантайма. Их разумно закрыть исключением, а не гнаться за proof.
Иначе strict Level 3 недостижим в принципе.

## 2. Приоритет 1 — сейчас, дёшево, снимает неопределённость

### 2.1. Решение по C5 broad scope (owner decision)

Выбрать одно:

- **A. Deliberate exclusion** — broad compiled conformance (real `double`,
  `fenv`, libm, Cython, LLVM, overflow/NaN, non-Linux) официально вне scope
  strict Level 3; strict C5 = pinned native conformance (как в ADR), closure
  объявляется только отдельным решением.
- **B. C-source refinement** — добавить узкий слой (Frama-C WP или VST) для
  integer kernel и закрыть «spec → C» для него.

Рекомендация: **A**. B не закрывает broad C5 и добавляет Frama-C/VST в
trusted base; B имеет смысл только если нужен именно C-level proof.

### 2.2. C9 strict — решение по двум scope-токенам

`legacy_non_stage5_proof_inputs_are_outside_stage5_kernel_decision_path` и
`other_transcendental_paths_are_outside_machine_checked_kernel_scope` —
это объявления границы, а не доказуемые гипотезы. Их «закрытие» = явное
подтверждение, что они остаются навсегда, с записью в ADR. Самый быстрый
путь снять strict C9.

### 2.3. Governance `machine_checked_transcendental_theorems`

После C3-strict 1–15 покрытие elementary functions фактически есть, но
системный non-claim остался. Нужно либо сузить его (оставить для
непокрытых путей), либо подтвердить как есть. Чистая governance-запись,
без proof-кода.

### 2.4. Синхронизировать D10-состояние

D10 отозван. Зафиксировать в `WP-9_STRICT_COMPLETION_AUDIT.md` и
`SCOPED_COMPLETION_RECORD.md`, что strict C5 вернулся в `OPEN`, чтобы
документы не противоречили друг другу.

## 3. Приоритет 2 — инженерно выполнимо, требует slices

### 3.1. C5 strict pinned scope — довести evidence

Сейчас есть claim `kernel.stage5_pinned_native_conformance.v1` и ADR.
Нужно:

- зафиксировать per-platform политику (Linux-only или добавить
  Windows/macOS pins);
- прогнать native attestation как отдельный evidence-run и приложить run URL;
- только потом — owner-решение о closure pinned scope (не broad).

### 3.2. C4 strict — что реально осталось

Матрица G1–G7b закрыта на certificate-shape уровне. Остаток strict C4 —
`real_double_link` и `full_binary64_conformance`. Это тот же broad compiled
слой, что и C5. Если принимается 2.1A, C4 strict фиксируется как «модель
закрыта, связь с double — вне scope», и GATE-3 strict остаётся `BLOCKER`
только по C3.

### 3.3. C3 strict — добить остаток

- `global_argument_reduction` — либо явный non-claim (уже есть), либо
  отдельный slice для libm-style reduction (дорого).
- `machine_checked_series_remainders` — уже снят там, где proof; остальное —
  governance.
- `IEEE_754_rounding` — если принимается 2.1A, остаётся non-claim.

### 3.4. GATE-5 strict

После 2.1/2.2 он станет формально собираемым: C6/F-04 закрыты D8, C5/C9 —
по решениям. Тогда нужен отдельный GATE-5 strict record.

## 4. Приоритет 3 — долгосрочно / вероятно вне scope

- Real `double` + IEEE-754 + hardware `fenv` + libm conformance.
- Cython/LLVM compiler-correctness.
- CompCert/VST интеграция (если выбран путь B).
- Полный arbitrary-precision и overflow/underflow policy.
- Non-Linux native pins.

Эти пункты лучше не обещать, а держать в non-claims с явной формулировкой.

## 5. Level 4 — отдельная ось

По `LEVEL4_PLAN.md` WP-L4-0…6 уже `DONE (scoped)`. Остаток Level 4:

1. **Solver external hypotheses** — 8 контрактов всё ещё держат
   аналитические гипотезы (preconditioning, Krawczyk, Oettli, Rohn,
   subdivision, formal AE). Главный фронт: proof или явное сужение.
2. **Legacy witness-only** — API-решение: оставить с маркировкой или
   перевести на proof-carrying путь.
3. **WP-L4-2 instantiation** — только `proof_pipeline`; остальные 7 семейств
   через builders. Нужно решение, достаточно ли этого.
4. **Level 4 completion audit + owner declaration** — после 1–3.

Level 4 не требует broad compiled conformance, но требует, чтобы strict
GATE-3/GATE-5 были либо закрыты, либо явно переопределены решением владельца.

## 6. Рекомендуемая последовательность

```text
1. Owner decision: C5 broad scope = deliberate exclusion (рекомендуется)
2. C9 strict: подтвердить два scope-токена как постоянную границу
3. Governance: machine_checked_transcendental_theorems + D10 sync
4. C5 pinned scope: evidence-run + решение о closure (узкий scope)
5. GATE-3/GATE-5 strict records на новой границе
6. Level 4: solver hypotheses → legacy API → completion audit → declaration
```

## 7. Что стоит закрыть уже сейчас

- **D10 sync** — документы не должны противоречить друг другу.
- **C9 strict** — самое дешёвое, снимает один из двух блокеров GATE-5.
- **C5 broad scope decision** — без него strict-план будет буксовать.
- **SUITE_RESPONSIBILITY_MAP** — обновлять при каждом решении.

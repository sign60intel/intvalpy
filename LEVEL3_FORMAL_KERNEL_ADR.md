# ADR: путь к machine-checked kernel level

Дата: 2026-11-27  
Статус: accepted as roadmap; Stage 1 toolchain decision provisional; implementation claims remain unchanged.

Этот ADR описывает, при каких условиях `intvalpy` можно перевести с уровня
proof-carrying toolkit на уровень machine-checked kernel. Документ фиксирует
границу между уже implemented machine-checkable certificates и ещё не
существующими machine-checked theorems.

`HEAD` на момент написания: `571d7ae`.

---

## 1. Контекст

Уровень 2 завершён в реализованном объёме:

- `Certificate` хранит `claim`, `proof`, `checker_version`, `inputs_hash`;
- независимые checker’ы не принимают решения solver-а;
- единая точка доверия — `check_certificate_by_trusted_base`;
- trusted base содержит claim-ы solver, enumeration, subdivision, expression,
  pipeline и kernel слоёв;
- proof specs генерируются из кода и проверяются `--check`;
- proof CI workflow локально воспроизводим.

Но trusted base всё ещё честно объявляет:

```text
external_hypotheses:
  - proof_inputs_faithfully_serialize_the_mathematical_objects
  - rational_enclosures_for_sqrt_exp_log_sin_and_cos_are_sound
  - cython_conformance_is_a_regression_bridge_not_a_kernel_proof

excluded_claims:
  - machine_checked_transcendental_theorems
  - verified_compiled_kernel
  - solver_decides_its_own_acceptance
```

Следовательно, текущая система — это **proof-carrying toolkit с machine-checkable
сертификатами**, но не machine-checked kernel.

---

## 2. Решение

Переход к kernel level выполняется поэтапно, через вертикальные slice-ы.
Каждый slice должен иметь:

1. формальную модель на proof assistant;
2. machine-checked theorem statement;
3. machine-checkable theorem manifest с хэшами;
4. Python contract test, связывающий manifest с trusted base;
5. CI job, который компилирует proof-файлы и проверяет manifest;
6. явный список non-claims.

Ни один slice сам по себе не даёт права называть всё ядро verified.
Полный kernel level достигается только после Stage 5.

---

## 3. Уровни и терминология

| Уровень | Название | Текущее состояние |
|---|---|---|
| 0 | Tested toolkit | пройден исторически |
| 1 | Rigorous-oriented toolkit | пройден исторически |
| 2 | Proof-carrying toolkit | **достигнут** |
| 3 slice | Machine-checked theorem slice | не начат |
| 3 | Machine-checked kernel | не достигнут |
| 4 | Machine-checked solver library + pipeline | не достигнут |

Важно различать:

- **machine-checkable** — сертификат можно проверить маленьким независимым
  checker’ом;
- **machine-checked** — theorem прошел ядро proof assistant;
- **verified implementation** — реализация связана с theorem-ом через
  extraction/code generation или proof of conformance.

Только machine-checked theorem не делает Cython-код verified implementation.

---

## 4. Выбор toolchain

### 4.1 Stage 1 decision

Для Stage 1 выбирается **Lean 4 + mathlib** при условии pin версии toolchain.

Обоснование:

- KR multiplication и inclusion monotonicity — order/algebra, где mathlib
  достаточно сильна;
- для первого slice не нужна формализация IEEE-754;
- тактический proofs проще поддерживать, чем вручную писать term-ы;
- proof-файлы маленькие и легко включаются в CI.

Это **provisional decision**: на Stage 3 rounding может потребоваться смена
или дополнение toolchain, например Rocq/Coq + Flocq. Изменение assistant
требует отдельного ADR amendment, чтобы не раздувать trusted base.

### 4.2 Требования к toolchain

- версия Lean/mathlib зафиксирована в конфигурации;
- proof-файлы компилируются одной командой;
- генерируется theorem manifest;
- manifest содержит хэши toolchain и proof-файлов;
- CI падает при любом изменении proof-файла без обновления manifest;
- project-specific axioms запрещены.

Допустимы только стандартные axioms proof assistant, и они должны быть
записаны в manifest.

Сейчас `lean`, `elan`, `coqc`, `rocq` в окружении не установлены.
Установка toolchain — отдельный sanctioned step до создания `proofs/`.

---

## 5. Formal scope Stage 1

### 5.1 Входит

- finite proper intervals over rationals/reals;
- endpoint representation;
- `+`, `-`, `*`, `/`, `inv`, `neg`, `dual`, `opp`, `pro`;
- inclusion order и proper subset в смысле book order (1.59);
- KR multiplication formula;
- zero divisor cases;
- inclusion isotonicity;
- `dual(a * b) = dual(a) * dual(b)`;
- identity laws с явными hypotheses.

### 5.2 Не входит

- `NaN`, `infinity`, unbounded endpoints;
- decorations и exception flags;
- improper intervals на входе;
- IEEE-754 rounding;
- `sqrt`, `exp`, `log`, `sin`, `cos`;
- compiled Cython correctness;
- solver theorem contracts;
- визуализация и optimization слой;
- интеграция в `ELCUTV2` / `CARAMBA`.

Ограничение scope — не компромисс в части честности, а условие, чтобы первый
machine-checked slice был реально завершён.

---

## 6. Теоремы Stage 1

Предлагаемые theorem IDs:

```text
kernel.kr_multiplication_formula.v1
kernel.inclusion_isotone.v1
kernel.dual_mul.v1
kernel.kaucher_zero_divisor.v1
kernel.kaucher_identity_law.v1
```

Эти ID — не claim-имена trusted base. Existing claim names не меняются:

```text
kernel.operation_endpoint.v1
kernel.inclusion_isotone.v1
kernel.kaucher_identity_law.v1
kernel.kaucher_zero_divisor.v1
kernel.kaucher_lattice_law.v1
kernel.outward_rounding_elementary.v1
kernel.cython_conformance_bridge.v1
```

Запрещено добавлять в claim-имена слово `verified`. Статус machine-checking
описывается в theorem manifest, а не в названии claim.

### 6.1 Связь claim ↔ theorem

| Claim | Theorem ID | Что доказывается |
|---|---|---|
| `kernel.operation_endpoint.v1` | `kernel.kr_multiplication_formula.v1` | endpoint-формула KR multiplication |
| `kernel.inclusion_isotone.v1` | `kernel.inclusion_isotone.v1` | монотонность по включению |
| `kernel.kaucher_identity_law.v1` | `kernel.kaucher_identity_law.v1` | identity laws с hypotheses |
| `kernel.kaucher_zero_divisor.v1` | `kernel.kaucher_zero_divisor.v1` | characterization zero divisor |
| — | `kernel.dual_mul.v1` | duality для multiplication |

---

## 7. Theorem manifest

Manifest — машинно проверяемый и при этом удобный для ручного просмотра JSON.
Он не заменяет proof term, а связывает его с Python trusted base.

Минимальная schema:

```json
{
  "manifest_version": "1.0.0",
  "toolchain": {
    "name": "lean",
    "version": "<pinned>",
    "library_version": "<pinned>",
    "toolchain_sha256": "<...>"
  },
  "theorems": [
    {
      "theorem_id": "kernel.kr_multiplication_formula.v1",
      "bound_claim": "kernel.operation_endpoint.v1",
      "formal_statement": "<canonical statement text>",
      "statement_sha256": "<...>",
      "proof_file": "proofs/kernel/kr_multiplication.lean",
      "proof_sha256": "<...>",
      "trusted_axioms": ["<standard axioms>"],
      "external_hypotheses": [],
      "excluded_claims": [
        "verified_compiled_kernel",
        "machine_checked_transcendental_theorems"
      ],
      "source_commit": "<commit>"
    }
  ]
}
```

Правила:

- `external_hypotheses` в отдельном theorem должны быть пустыми. Если hypothesis
  осталась, это не machine-checked theorem в полном смысле.
- `excluded_claims` обязателен и не может быть пустым на Stage 1.
- `bound_claim` должен существовать в `trusted_base_claims()`.
- при каждом изменении proof-файла manifest обязан обновляться;
- script `--check` обязан сравнивать фактические хэши с manifest.

Предлагаемый путь: `proofs/theorem_manifest.json`.

---

## 8. Интеграция с trusted base

Stage 1 не меняет acceptance rule для всех claim-ов. Он добавляет новый слой
доказательной поддержки:

```text
proof-carrying certificate
  -> independent Python checker
  -> trusted_base_claims
  -> theorem_manifest binding
  -> machine-checked formal theorem
```

Только после успешного Stage 1 один external hypothesis может быть заменён:

```text
"kernel endpoint and inclusion laws are machine-checked"
```

Но остаются external:

```text
serialization faithfulness
transcendental outward bounds
Cython conformance
```

`kernel.cython_conformance_bridge.v1` остаётся regression bridge, а не proof
compiled code.

---

## 9. Acceptance criteria Stage 1

Stage 1 считается завершённым, если выполнено всё:

- [ ] toolchain установлен и зафиксирован;
- [ ] создан `proofs/` с минимальным набором theorem-файлов;
- [ ] все theorem-файлы компилируются без ошибок;
- [ ] сгенерирован `proofs/theorem_manifest.json`;
- [ ] `--check` manifest проходит;
- [ ] добавлен Python contract test для:
  - [ ] coincidence theorem ID ↔ claim;
  - [ ] absence project-specific axioms;
  - [ ] rejection tampered proof hash;
  - [ ] rejection tampered statement hash;
  - [ ] rejection unknown `bound_claim`;
  - [ ] rejection nonempty theorem `external_hypotheses`;
- [ ] generated proof specs включают theorem manifest section;
- [ ] `doc/generate_proof_specs.py --check` проходит;
- [ ] proof CI job компилирует proofs и проверяет manifest;
- [ ] локальный replay proof job зелёный;
- [ ] ни один документ не называет ядро verified;
- [ ] `CURRENT_DESC.md` обновлён без коммита.

Не считается завершением: один proofs commit без CI и без manifest test.

---

## 10. Roadmap

### Stage 0 — Formal boundary

Deliverables:

- ADR fixture;
- toolchain pin;
- verified subset definition;
- theorem manifest schema.

Exit: toolchain install sanctioned.

### Stage 1 — KR vertical slice

Scope из §5. Exit criteria из §9.

### Stage 2 — Finite arithmetic kernel

Добавить:

- full `+,-,*,/`;
- `inv`, `neg`, `dual`, `opp`, `pro`;
- zero divisor;
- lattice laws;
- formal link to Python checker.

Exit: machine-checked spec для finite operations.

### Stage 3 — Outward rounding

Добавить:

- IEEE-754 double model;
- `round_down`, `round_up`;
- outward arithmetic;
- bounded treatment of global `fenv`;
- overflow/underflow/subnormal policy.

Exit: theorem-supported outward endpoints.

### Stage 4 — Elementary outward functions

Добавить:

- `sqrt`;
- `exp`, `log`;
- `sin`, `cos`;
- argument reduction;
- verified remainder bounds.

Exit: external hypothesis про rational bounds удалена или явно сужена.

### Stage 5 — Implementation conformance

Выбрать одно:

- formal spec → generated kernel code;
- proved C/Cython conformance;
- extracted kernel with Python binding.

Exit: можно впервые говорить о machine-checked kernel implementation.

### Stage 6 — Solver library + pipeline

Распространить machine-checked theorem contracts на:

- preconditioning;
- Krawczyk uniqueness;
- Oettli membership;
- Rohn/Jansson enumeration;
- subdivision bounds;
- expression forms;
- end-to-end pipeline.

Exit: уровень 4 целевой модели.

---

## 11. Non-claims

До завершения Stage 5 запрещено заявлять:

- `intvalpy` has a verified kernel;
- Cython arithmetic is machine-checked;
- elementary functions are formally verified;
- trusted base has no external hypotheses;
- solver acceptance is machine-checked end-to-end;
- real GitHub Actions proof job ran for these commits;
- independent external review completed.

F-04 и F-05 остаются ограничениями:

- push не выполнялся, реальный remote Actions run локальных коммитов отсутствует;
- fresh-context subagent review не заменяет другую модель или человека.

---

## 12. Risks

| Risk | Mitigation |
|---|---|
| Formal model расходится с Cython behavior | narrow theorem statements, explicit hypotheses, differential tests |
| Serialization gap | manifest binding + negative hash tests; serialization remains external until proved |
| Floating-point global mode | Stage 3 formalizes `fenv` or replaces it with explicit outward primitives |
| libm correctness assumption | Stage 4 proves enclosure algorithms; until then external hypothesis |
| Toolchain churn | pin version; ADR amendment for assistant change |
| CI proof drift | manifest hash check + proof job contract |
| Self-audit bias | fresh-context review and, later, external reviewer |
| Overclaiming | non-claims section and `CURRENT_DESC.md` journal |

---

## 13. Immediate next step

After approval of this ADR:

1. install/pin Lean 4 toolchain;
2. create `proofs/kernel/` skeleton;
3. add `proofs/theorem_manifest.json` generator/checker;
4. formalize KR multiplication and inclusion isotonicity;
5. add contract test and proof CI job step;
6. update generated specs and journal.

No source code should be changed in this step except ADR/journal and the new
proof infrastructure. Push is not performed.

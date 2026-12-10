# D10 — Strict C5 closure (pinned native conformance scope)

Дата: 2026-12-10.
Статус: `WITHDRAWN (OWNER CORRECTION)` (2026-12-10).
Основание: владелец объявил "я ошибся - возвращаем C5". Решение D10
отозвано; strict C5 возвращён в `OPEN`. Slice `ce8cdad` и ADR
`LEVEL3_WP5_STRICT_C5_ADR.md` остаются в истории как scoped-артефакты,
но closure не объявлен.

Это волевое governance-решение, не новый proof и не независимый review.

## 1. Решение

```text
D10                         : WITHDRAWN (OWNER CORRECTION)
strict C5 (pinned scope)    : OPEN (D10 withdrawn)
strict C5 (broad compiled)  : OPEN (remains non-claim)
claim                       : kernel.stage5_pinned_native_conformance.v1
ADR                         : LEVEL3_WP5_STRICT_C5_ADR.md
manifest stage/status       : stage6 / scoped_only (без изменений)
freeze-tag                  : stage6-scoped-only-freeze (не двигается)
verified IDs added          : 0
```

## 2. Зафиксированный scope strict C5

Strict C5 закрыт ровно в том смысле, который определён ADR:

> machine-checked refinement от Stage 3 outward-rounding спецификации к
> реально загруженному и исполняемому extracted integer kernel на pinned
> Linux x86_64 toolchain, наблюдаемому через trusted native attestation.

Доказательная цепочка:

- `proofs/kernel/Stage5Mirror.lean` — integer mirror;
- `proofs/kernel/Stage5Reference.lean` — refinement mirror ↔ Stage 3;
- `proofs/kernel/Stage5PinnedNativeConformance.lean` — композиция
  exported endpoints = mirror;
- `kernel.stage5_pinned_native_conformance.v1` — checker принимает только
  live `Stage5NativeAttestation` с pinned digest/symbols/inputs/endpoints
  и outward enclosure exact rational value.

## 3. Evidence

```text
SHA            : ce8cdadd5df89c32ead13fd966aac35abc9e4c2e
Tests run      : 48523533360  success
Proof run      : 48523533584  success × 3 ОС
                 (ubuntu-latest, windows-latest, macos-latest)
Native attestation : Ubuntu tests.yml job (INTVALPY_STAGE5_NATIVE_BUILD=1)
manifest/docs  : --check current
full suite     : 5134 OK (skipped=4)
```

## 4. Что D10 НЕ делает

- Не закрывает broad compiled conformance: real `double`, IEEE-754 rounding,
  hardware `fenv`, libm, Cython, LLVM, overflow/underflow, NaN/Infinity,
  non-Linux native builds остаются non-claims.
- Не снимает `verified_compiled_kernel` или
  `extracted_c_binary_conformance` из глобальной границы или из других
  теорем; снятие — только для pinned claim.
- Не меняет manifest, registry, toolchain, Lean-код, freeze-tag.
- Не переводит GATE-3 strict из `BLOCKER`.
- Не переводит GATE-5 strict в PASSED: критерий требует также strict C9.
- Не объявляет Level 3 strict или Level 4.
- Не является независимым review (F-05 остаётся CLOSED_BY_D5).

## 5. Обновляемые статусы

```text
C5 scoped                    : SCOPED_SATISFIED (WP-5)
C5 strict (pinned scope)     : OPEN (D10 withdrawn)
C5 strict (broad compiled)   : OPEN (non-claim)
GATE-3 strict                : BLOCKER
GATE-4                       : NOT PASSED
GATE-5 strict                : NOT PASSED (нужен strict C9)
Level 3                      : DECLARED_SCOPED (strict NOT CLAIMED)
Level 4                      : NOT DECLARED
```

## 6. Причина отзыва

Владелец счёл объявление closure ошибочным. Отзыв не меняет доказательные
артефакты и не расширяет non-claims; он только возвращает статус strict C5
в `OPEN`. Повторное closure-решение возможно только отдельным явным
решением владельца.

## 7. Governance-инварианты

- `stage6` / `scoped_only` — без изменений.
- `stage6-scoped-only-freeze` — не двигается.
- `verified`-ID — 0.
- `_TRUSTED_BASE_BOUNDARY` — без изменений (оба токена остаются).
- Level 3/4 closure-документы — не тронуты.

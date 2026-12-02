# WP-L4-6 — Level 4 completion audit

Дата: 2026-12-02.
Финальный SHA: `8b73075` (personal master synced; evidence run 2).
Тип: completion audit по критериям A1–A7 из `LEVEL4_PLAN.md §WP-L4-6`.
Это НЕ объявление Level 4 — оно требует отдельного явного решения владельца.

## A1. Manifest/docs, состав, отсутствие verified

```text
manage_theorem_manifest --check : current (exit 0, локально + CI-гейт)
generate_proof_specs --check    : current (exit 0, локально + CI-гейт)
manifest stage/status           : stage6 / scoped_only
theorems                        : 89 (69 kernel + 15 solver + 5 expression)
proof files                     : 82 (81 + KernelMathlib.lean, slice 32)
theorem ID с verified           : 0 (проверено перебором)
verified-токены в манифесте     : только внутри excluded/non-claim строк
                                  (verified_compiled_kernel,
                                   verified_libm_conformance,
                                   verified_process_fenv_independence)
состав                          : WP-L4-1 corpus + WP-L4-3/4 расширения —
                                  соответствует; pipeline-композиция —
                                  checker-enforced, registry ID нет по дизайну
                                  (зафиксировано в WP_L4_4_COMPLETION_REVIEW)
```

Соответствие плану: ДА.

## A2. Полный unittest + native attestation + fingerprint

```text
Proof job (run 46776259919, SHA 322fc48 — кодовая база финализации):
  ubuntu-latest : GREEN
  macos-latest  : GREEN
  windows-latest: GREEN (кеш-gap обойдён сужением импортов, slices 32–34)
Tests workflow (тот же push): GREEN на всех ОС, включая Ubuntu
  native-пересборку Stage 5 (подтверждено владельцем: «всё зелёно везде»)
локальный полный сьют (installed wheel, чистый cwd):
  Ran 3409 tests — OK (skipped=4; те же Stage 5 native-attestation)
```

Fingerprint (`toolchain.fingerprint.sha256`): отличается от D6-записи —
объяснение полное и проверенное: ровно одна строка `lakefile.toml`
(roots += `kernel.KernelMathlib`, slice 32); `lean-toolchain`,
`toolchain.json`, `lake-manifest.json` не менялись с D6 (проверено git log);
`mathlib_rev` тот же (`6c9a0a07...`). Смена версионных пинов отсутствует;
переаттестация не требуется — зафиксировано здесь как authorized.

Соответствие плану: ДА (с задокументированным объяснением fingerprint).

## A3. Таблица вердиктов Level 4 (scoped/strict раздельно)

| Рубеж | Verdict | Основание |
|---|---|---|
| WP-L4-0 boundary | DONE | inventory committed |
| WP-L4-1 corpus (solver theorems) | SCOPED_DONE | completion review; 6 ядер + перепривязка; strict — вне scope |
| WP-L4-2 instantiation | SCOPED_DONE | completion review; 8 семейств, dispatcher, единая точка; встраивание в вызовы — отдельным решением (не требуется) |
| WP-L4-3 forms | SCOPED_DONE | completion review; whitelist, inclusion→core мост, 4 конфигурации, негативы; division/power — честно per-instance |
| WP-L4-4 pipeline | SCOPED_DONE | completion review; цепочка, 4 связки, foreign-запрет, legacy-excluded; композиция checker-enforced, не Lean |
| WP-L4-5 evidence | DONE | run 1 (2 GREEN + Windows RED cache-gap, заархивирован) + run 2 (3 GREEN) |
| Level 3 strict / Level 4 strict | OPEN (вне scope) | strict conformance остаётся вне заявления (D5/D6) |

## A4. Axiom audit

- `^axiom` / `sorry` в `proofs/kernel/*.lean`: 0 (проверено grep; sorryAx-упоминания — только в docstring-границе Stage5, не пруфы).
- `allowed_standard_axioms` (toolchain.json, без изменений): `Classical.choice`,
  `propext`, `quot.sound`. Новых project-specific аксиом: 0.
- Утверждения теорем не менялись с Level 3 audit (только импорты, slices 32–34);
  зависимости `#print axioms` потому те же, что в
  `COMPLETION_AUDIT_C1_C10_FINAL.md` (SCOPED_PASS). Локальный `#print axioms`
  невозможен (нет toolchain) — покрыто CI-сборкой всех ядер на 3 ОС.

Соответствие плану: ДА (только allowed standard axioms).

## A5. Bridge/conformance boundary

- Единственная точка приёма: `check_certificate_by_trusted_base`
  (все `is_certified` P1-классов — checker-backed properties; H-классы не
  имеют `claim` и не входят в dispatch — tripwire `test_legacy_witness_marking`
  зелёный).
- Tamper-матрица зелёная: claim/inputs/hash/version/toolchain —
  3409 локально + оба CI-workflow (proof + tests) на push финального SHA.
- Новый tripwire slice 32 (`test_kernel_narrow_imports`, зонт не вернётся)
  зелёный; CI-контракт (59→60 модулей, матрица, wheel-подмножество) зелёный.

Соответствие плану: ДА.

## A6. Windows

Windows возвращён в матрицу (slice 31, триггер + разрешение зафиксированы),
SUPERSEDED-deferral дополнен фактом, run 2 — GREEN наравне с остальными.
Молчания нет: run 1 (RED, cache-gap) и run 2 (GREEN) заархивированы как
`WP_L4_5_EVIDENCE_RUN{1,2}.md`. Отдельного отложения не требуется.

Соответствие плану: ДА (возвращён и зелёный).

## A7. Итоговый вердикт

```text
COMPLETION_AUDIT_SCOPED_PASS
```

Все критерии A1–A6 выполнены в scoped sense; strict-рубежи (Level 3 strict,
полная Level 4 strict-семантика) остаются вне заявления по действующим
решениям D5/D6/D7. Объявление Level 4 — НЕ часть настоящего аудита;
требуется отдельное явное решение владельца отдельной формулировкой.
Никакой `verified`-статус настоящим документом не присваивается;
манифест остаётся `stage6` / `scoped_only`.

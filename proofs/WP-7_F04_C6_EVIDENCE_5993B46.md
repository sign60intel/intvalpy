# WP-7 — F-04/C6 remote evidence на pinned HEAD (без изменения статусов)

Дата: 2026-12-06.
Тип: evidence-запись, не audit и не closure-решение. Статусы F-04/C6/GATE-5
не меняются настоящей записью; strict-закрытие требует отдельного явного
решения владельца.

## 1. Привязка к коммиту

```text
commit hash : 5993b46785c7d06aa04309e255d8b7f422fc8251
subject     : WP-6 completion review (scoped C9) with plan sync
branch      : master (personal remote; origin/master не тронут)
Tests run   : 47608605471 (success)
              https://github.com/sign60intel/intvalpy/actions/runs/47608605471
Proof run   : 47608605487 (success)
              https://github.com/sign60intel/intvalpy/actions/runs/47608605487
```

Оба запуска — push-событие на зафиксированном коммите
(`headSha == 5993b46`, `headBranch == master`), не `workflow_dispatch`
без привязки.

## 2. Per-OS результаты Proof job (run 47608605487)

```text
Proof tests on ubuntu-latest  : success
Proof tests on windows-latest  : success
Proof tests on macos-latest    : success
```

Tests run 47608605471: `success` (полный сьют на Ubuntu, создан
2026-12-06T04:31:08Z).

## 3. Что проверяет Proof job (контракт, зелёный в CI)

- `manage_theorem_manifest.py --check` — current;
- pinned Lean toolchain + `lake build IntvalpyKernel`;
- `generate_proof_specs.py --check` — current;
- **65 proof test-модулей**, ровно 1 `unittest`-invocation
  (единственный источник перечня — `PROOF_MODULES` в
  `test/test_proof_ci_workflow_contract.py`; точное равенство с workflow
  проверяет `test_proof_modules_are_explicit`, зелёный в CI);
- native Stage 5 library — только в Ubuntu-only `tests.yml`;
- запрещённые `continue-on-error` / `if:` / `pytest` отсутствуют
  (`test_no_step_can_be_skipped`, зелёный в CI).

Локальный cross-check тех же 65 модулей из чистого cwd на installed wheel:
`Ran 1632 tests — OK (skipped=4)`; полный сьют `Ran 3517 tests — OK
(skipped=4)`. Локальный replay — техническая сверка, не evidence;
evidence — только remote runs выше.

## 4. Negative tests (шаг 4 WP-7, зелёные в CI)

- Подмена модуля / второй invocation / перенос Stage 5 сборки /
  пропуск шагов: `test_proof_ci_workflow_contract.py`
  (`test_proof_modules_are_explicit`,
  `test_there_is_one_unittest_invocation`,
  `test_native_stage5_library_stays_in_the_ubuntu_job`,
  `test_no_step_can_be_skipped`).
- Подмена claim/digest/hash/flags: `test_end_to_end_proof_pipeline.py:165-265`,
  `test_theorem_manifest.py:1020-1061` (`verified` в ID отвергается,
  подменённый manifest отвергается).
- Непустые `external_hypotheses` при machine-checked статусе отвергаются:
  `test_rational_witness_role.py:484`, `test_theorem_manifest.py:1121`.

## 5. Doc-sync, выполненный вместе с записью

- `GAP_LEVEL3_PLAN.md` шаг 3 WP-7: stale «45 proof test-модулей
  (19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5)» заменено на живые
  «65 proof test-модулей» со ссылкой на `PROOF_MODULES` как единственный
  источник (эпохальная разбивка Level-3 эры больше не поддерживается —
  добавлены Level-4 и WP-4 outward-rounding модули).
- `proofs/WP7_PENDING_REMOTE_RUN.md`: историческая часть (датирована
  2026-11-30, счётчики 45/1273) не переписывалась; добавлен датированный
  addendum со ссылкой на настоящую запись.
- `proofs/SCOPED_COMPLETION_RECORD.md` и `proofs/GATE5_SCOPED_RECORD.md`:
  не тронуты (pinned snapshots; supersession фиксируется здесь).

## 6. Verdict

```text
Technical evidence on pinned HEAD 5993b46: COMPLETE (3-OS green, logs above)
F-04 status change: NOT MADE (требует явного решения владельца)
C6 strict status change: NOT MADE (требует явного решения владельца)
GATE-5 strict: NOT PASSED (без изменений)
```

Следующий шаг после явного решения владельца: D-запись о закрытии
(F-04 CLOSED, C6 strict CLOSED, GATE-5 strict update) — отдельным коммитом.

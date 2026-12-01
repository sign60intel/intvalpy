# WP-L4-1 slice 12 — registration of the FM step-soundness core (spec)

Дата: 2026-12-01.
Baseline: `6e043ea` (slice 11). Windows закрыт до финализации Level 4.
Настоящий slice регистрирует УЖЕ ДОКАЗАННУЮ лемму
`fourier_motzkin_elimination_step_sound` (OrthantEliminationCore.lean:40)
как machine-checked core `solver.core.fourier_motzkin_step_sound.v1`
(88-й theorem) и вводит её checker в trusted base (106-й). Lean-код НЕ
меняется. Статус/стейдж/фриз/финпринт не меняются.

## 1. Почему это отдельный slice, а не часть slice 9–11

Лемма доказана давно как supporting-лемма one-step contradiction, но никогда
не была зарегистрирована: в реестре только следствие
(`orthant_elimination_contradiction`), а сама импликация шага — нет.
Регистрация даёт прямой machine-checked ответ на половину external-гипотезы
`fourier_motzkin_elimination_is_sound` Rohn-контракта: одношаговая
soundness теперь проверяется, многошаговая остаётся за границей
(её покрывает trace-ядро как necessity, не как soundness — честно зафиксировано
в excluded).

## 2. Что регистрируется

```text
theorem_id / bound_claim : solver.core.fourier_motzkin_step_sound.v1
theorem_name             : fourier_motzkin_elimination_step_sound
proof_file               : kernel/OrthantEliminationCore.lean (без изменений кода)
trusted_axioms           : Classical.choice, propext, quot.sound
external_hypotheses      : []
```

Excluded — зеркало one-step contradiction БЕЗ contradiction-специфики, плюс
явно названный остаточный зазор (многошаговая soundness):

```text
multi_step_elimination_trace_soundness, complete_orthant_enumeration,
full_subdivision_hull_guarantee, jansson_graph_guarantee,
lp_solver_verification, compiled_kernel_verification
```

Python: `FOURIER_MOTZKIN_STEP_SOUNDNESS_CORE_CLAIM`, spec
(`checked_facts`: pivot_signs/eliminated_row/eliminated_bound/step_flag
recomputed; `conclusion`: elimination_step_preserves_satisfying_points),
`check_fourier_motzkin_step_soundness_core_proof` (envelope + declared fields
+ знаки пивота + точный пересчёт derived row/bound + флаг
`step_soundness_holds is True`), входы в `solver_core_contract_facts`,
`_TRUSTED_BASE_CHECKERS`, `SOLVER_CONTRACT_CORE_CLAIMS`, экспорты.

## 3. Что slice 12 НЕ делает

- НЕ меняет контракты (Rohn-контракт — slice 13).
- НЕ заявляет multi-step soundness, completeness, enumeration, LP,
  preservation, conformance.
- НЕ меняет status (`scoped_only`), stage (`stage6`), freeze-tag, fingerprint,
  `library_sha256`. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Тесты

- Новый модуль `test_solver_fm_step_sound_core.py` (станет 50-м модулем proof
  suite): позитив, детерминизм, негатив (знаки пивота, derived mismatch,
  размерности, нерациональность, индекс, флаг, hash, claim, типы).
- `test_theorem_manifest.py`: `EXPECTED_CLAIMS` +1, stage_six-запись.
- `test_solver_core_contracts.py`: перечисления +1 claim/spec/checker.
- `test_trusted_base.py`: ожидаемый набор +1.
- Контракт CI: +1 модуль (50), тот же порядок-точное-равенство.
- Ожидаемо: manifest/docs `--check` current после перегенерации;
  полный сьют зелёный; счётчики 88 theorem / 106 checker.

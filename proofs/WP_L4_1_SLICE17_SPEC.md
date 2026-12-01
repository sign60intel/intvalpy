# WP-L4-1 slice 17 — rebinding the Jansson contract (spec)

Дата: 2026-12-01.
Baseline: `32e1e7b` (slice 16). Windows закрыт до финализации Level 4.
Настоящий slice привязывает контракт
`solver.theorem.checked_cell_prefix.v1` (Jansson) к Oettli batch-ядру
slice 9–10: все feasible witness-points обработанных ячеек перепроверяются
batch-проверкой невязки. Lean/registry/toolchain/manifest НЕ меняются
(89/81, `stage6`/`scoped_only`, fingerprint прежний).

## 1. Канонический linkage

Базовое Jansson-доказательство несёт `cell_certificates` — по документу на
ячейку, каждый со своим Rohn-доказательством. Feasible-ячейки
(`witness.kind == 'point'`) содержат точку-кандидата; infeasible-ячейки —
trace без точки. Linkage:

- собрать feasible точки из всех ячеек (система — из первой feasible ячейки;
  принадлежность всех ячеек одной системе base уже проверил через system_hash);
- прогнать `oettli_batch_residual_bound` (tolerance `0` — Rohn feasibility
  точная, поля допуска в base нет);
- если feasible точек нет (все ячейки infeasible) — пропуск без ошибок.

Проверяется прямым пересчётом невязки, а не апелляцией к characterization:
circularity нет — checker ничего не предполагает, он вычисляет. Oettli batch
здесь выступает как независимый перекрёстный чек feasible-свидетелей
перечисления (связь семейств Oettli ↔ enumeration).

## 1b. Gating и честность

Linkage проверяется ТОЛЬКО когда base принят (`is_valid and claim_holds`).
Неполное перечисление без holds, базы без feasible точек — пропуск без
ошибок; контракт остаётся валидным (неконклюзивным где положено).
Безусловное требование ломало бы штатные состояния — отвергнуто.

Замечание о characterization: то, что feasible-точка ячейки удовлетворяет
Oettli-невязке, в полной строгости следует из base-фактов плюс
Oettli-характеризация (external). Linkage её НЕ доказывает и НЕ использует
как посылку: он пересчитывает саму невязку и фиксирует результат. Внешняя
гипотеза остаётся внешней; факт — только о пересчитанных значениях.
На согласованных данных проверка проходит (измерено на живых сертификатах);
расхождение означало бы баг данных, и checker вправе его остановить.

## 2. Что меняется

`_SOLVER_THEOREM_SPECS[CELL_ENUMERATION_THEOREM_CLAIM]`:

```text
checked_facts += 'cell_points_batch_linkage_recomputed'   (4 → 5 фактов)
```

Новые REQUIRED inputs контракта (только этот claim):

```text
cell_points_batch_linkage : must be True
```

Builder `jansson_guarantee_theorem_certificate(base_certificate)` —
сигнатура НЕ меняется, linkage-флаг auto-included.

Checker (ветка только этого claim после base-верификации, ТОЛЬКО если base
принят):

1. `cell_points_batch_linkage is True`, иначе ошибка;
2. из base proof: `cell_certificates`; собрать feasible точки;
   нет feasible точек → пропуск без ошибок;
3. система из первой feasible ячейки + все точки +
   `tolerance = 0` → `oettli_batch_residual_bound`; ошибки — в отчёт.

## 3. Что slice 17 НЕ делает

- НЕ меняет `external_hypotheses` (остаются 2) и `excluded_claims`:
  soundness свидетелей и покрытие паттернов остаются external.
- НЕ заявляет полноту перечисления, Jansson stop theorem, LP, preservation,
  conformance. Infeasible-trace ячейки не трогает (их уровень — slice 13).
- НЕ меняет Lean, registry (89), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, `library_sha256`.
- НЕ меняет остальные 7 контрактов. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Совместимость

Старые сертификаты без linkage-входа новый checker отвергает. Все живые вызовы
идут через обновлённый builder (сигнатура та же), тесты строят свежие
сертификаты и адаптируются автоматически.

## 5. Тесты

- `JanssonGuaranteeTheoremContracts`: canonical inputs (flag True); новый факт
  в checked_facts; подмены flag/отсутствие (с пересчётом хеша) → reject;
  complete-перечисление (есть feasible точка) — valid+holds без linkage-ошибок;
  prefix из одних infeasible — пропуск без linkage-ошибок.
- Остальное без изменений; контракт CI — без изменений (52 модуля).
- Ожидаемо: docs `--check` current после перегенерации (состав 89/81 не менялся);
  полный сьют зелёный.

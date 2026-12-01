# WP-L4-1 slice 16 — rebinding the subdivision contract (spec)

Дата: 2026-12-01.
Baseline: `b855d69` (slice 15). Windows закрыт до финализации Level 4.
Настоящий slice привязывает контракт
`solver.theorem.subdivision.pss_pps_bounds_guarantee.v1` к refinement-ядру
slice 14–15. Lean/registry/toolchain/manifest НЕ меняются (89/81,
`stage6`/`scoped_only`, fingerprint прежний).

## 1. Канонический linkage

Базовое PSS/PPS-доказательство несёт `history_bounds` — последовательность
границ, монотонную с допуском (`_rational_subset` с tolerance). Linkage
прогоняет каждую consecutive пару через зарегистрированный helper
`subdivision_refinement_hull_bound` как синглтон-семейства
(`coarse=[H_{k-1}]`, `fine=[H_k]`, `assignment=[0]`) — т.е. перепроверяет
точную вложенность цепочки там, где она есть.

## 1b. Gating и толерантность (принципиально)

Эмпирически: PSS-истории точно вложены, PPS-истории — нет (используют slack
допуска; base spec это разрешает). Поэтому БЕЗУСЛОВНОЕ требование точной
вложенности ломало бы валидные PPS-контракты. Правило:

- base принят (`is_valid and claim_holds`) И все consecutive пары точно
  вложены → linkage проверен (факт верифицирован);
- иначе (база не принята, либо хотя бы одна пара держится только на допуске)
  → linkage ПРОПУЩЕН без ошибок: контракт остаётся валидным
  (tolerance-slack управляется базовым допуском, не этим фактом).

Факт при пропуске записан как "режим linkage пересчитан: неприменимо" —
та же честная схема, что в slice 8/11/13, но гейт здесь зависит от данных
(точная вложенность), а не только от состояния base. Безусловное требование
отвергнуто: измерено, что PPS его нарушает при валидном base.

## 2. Что меняется

`_SOLVER_THEOREM_SPECS[SUBDIVISION_BOUNDS_THEOREM_CLAIM]`:

```text
checked_facts += 'history_nesting_linkage_recomputed'   (5 → 6 фактов)
```

Новые REQUIRED inputs контракта (только этот claim):

```text
history_nesting_linkage : must be True
```

Builder `subdivision_guarantee_theorem_certificate(base_certificate)` —
сигнатура НЕ меняется, linkage-флаг auto-included.

Checker (ветка только этого claim после base-верификации, ТОЛЬКО если base
принят):

1. `history_nesting_linkage is True`, иначе ошибка;
2. из base proof: `history_bounds` — список;
3. для каждой consecutive пары — `subdivision_refinement_hull_bound`
   на синглтонах; ЛЮБАЯ невложенность → пропуск всего linkage без ошибок
   (§1b); все вложены → факт верифицирован.

## 3. Что slice 16 НЕ делает

- НЕ меняет `external_hypotheses` (остаются 2) и `excluded_claims`:
  секвенциальная гарантия методов и reference bounds остаются external.
  Сужено — только точная вложенность истории, где она есть.
- НЕ заявляет оптимальность, глобальность, корректность legacy-реализации,
  preservation, conformance.
- НЕ меняет Lean, registry (89), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, `library_sha256`.
- НЕ меняет остальные 7 контрактов (Jansson — отдельным слайсом).
  НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Совместимость

Старые сертификаты без linkage-входа новый checker отвергает. Все живые вызовы
идут через обновлённый builder (сигнатура та же), тесты строят свежие
сертификаты и адаптируются автоматически.

## 5. Тесты

- `SubdivisionGuaranteeTheoremContracts`: canonical inputs (flag True); новый
  факт в checked_facts; подмены flag/отсутствие (с пересчётом хеша) → reject;
  PSS-кейс (точно вложен) — valid+holds без linkage-ошибок;
  PPS-кейс (slack) — valid+holds без linkage-ошибок (skip-ветка).
- Остальное без изменений; контракт CI — без изменений (52 модуля).
- Ожидаемо: docs `--check` current после перегенерации (состав 89/81 не менялся);
  полный сьют зелёный.

# WP-L4-1 slice 11 — rebinding the Oettli contract (spec)

Дата: 2026-12-01.
Baseline: `8dbdca5` (slice 10). Windows закрыт до финализации Level 4.
Настоящий slice привязывает контракт `solver.theorem.oettli_membership.v1`
к batch-ядру slice 9–10. Lean/registry/toolchain/manifest НЕ меняются
(87/81, `stage6`/`scoped_only`, fingerprint прежний).

## 1. Канонический instance

Базовое existence-доказательство уже содержит всё нужное: центр/радиусы
системы, правую часть, точку-кандидата, нулевой допуск. Batch core slice 9–10
проверяет per-point неравенства для списка; контракт несёт синглтон:

```text
points = [point] (точка из base proof, без изменений)
tolerance = base tolerance (base требует ровно 0 — иначе base невалиден)
kind = любой (см. §1b)
```

Checker перепроверяет синглтон через `oettli_batch_residual_bound` на base
exact данных. Многопoint-батчи из перечисления (checked cells) — будущие
слайсы уровня WP-L4-1-enumeration; настоящий instance — мост "контракт ↔
зарегистрированное ядро".

## 1b. Gating и kind-независимость

Linkage проверяется ТОЛЬКО когда base принят (`is_valid and claim_holds`).
Для valid-but-inconclusive контрактов (неравенство не выполнено — штатный
исход, см. `test_valid_nonmembership_is_not_conclusive`) linkage неприменим:
гипотезы нет, контракт остаётся валидным. Безусловное требование ломало бы
valid/inconclusive — отвергнуто (тот же принцип, что в slice 8).

Kind-гейта НЕТ — и это доказано, а не упущено. Base требует `tolerance == 0`
всегда (иначе base невалиден). Пусть base принят. Тогда для united вида
неравенство то же, что batch-проверка, дословно. Для tolerance/controlled:
`left ≤ rhs_radius ∓ weighted` при `weighted, rhs_radius ≥ 0` влечёт
`left ≤ weighted + rhs_radius` — т.е. united-неравенство выполнено тоже.
Значит, при принятом base синглтон-batch всегда проходит при любом kind,
и отдельный kind-гейт избыточен. Факт от kind не зависит — в имени факта
kind не упоминается.

## 2. Что меняется

`_SOLVER_THEOREM_SPECS[OETTLI_THEOREM_CLAIM]`:

```text
checked_facts += 'batch_residual_linkage_recomputed'   (3 → 4 факта)
```

Новые REQUIRED inputs контракта (только этот claim):

```text
oettli_batch_linkage : must be True
```

Builder `oettli_membership_theorem_certificate(base_certificate)` — сигнатура
НЕ меняется: instance полностью выводим, новых параметров нет.

Checker (ветка только этого claim после base-верификации, ТОЛЬКО если base
принят):

1. `oettli_batch_linkage is True`, иначе ошибка;
2. из base proof: center/radius/rhs/point/tolerance — точно;
3. `oettli_batch_residual_bound(center, radius, rhs_c, rhs_r, [point], tol)` —
   ошибки в отчёт (per-point отчёт при синглтоне — тривиален, но механизм общий).

## 3. Что slice 11 НЕ делает

- НЕ меняет `external_hypotheses` (остаются 2) и `excluded_claims`:
  Oettli-характеризация и сериализация системы остаются external.
- НЕ заявляет достаточность, построение возмущения, полноту перечисления,
  LP-верификацию, допуски, preservation, conformance.
- НЕ меняет Lean, registry (87), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, `library_sha256`.
- НЕ меняет остальные 7 контрактов. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Совместимость

Старые сертификаты без linkage-входа новый checker отвергает. Все живые вызовы
идут через обновлённый builder (сигнатура та же), тесты строят свежие
сертификаты и адаптируются автоматически.

## 5. Тесты

- `OettliMembershipTheoremContracts`: canonical inputs (flag True); новый факт
  в checked_facts; подмены flag/отсутствие (с пересчётом хеша) → reject;
  nonmember-контракт остаётся valid-but-inconclusive без linkage-ошибок
  (gating); tolerance-kind holds-кейс — valid, без linkage-ошибок
  (kind-независимость).
- Остальное без изменений; контракт CI — без изменений (49 модулей).
- Ожидаемо: docs `--check` current после перегенерации (состав 87/81 не менялся);
  полный сьют зелёный.

# WP-L4-1 slice 8 — rebinding the Krawczyk contract (spec)

Дата: 2026-12-01.
Baseline: `91756ac` (slice 7). Windows закрыт до финализации Level 4.
Настоящий slice привязывает контракт `solver.theorem.krawczyk_uniqueness.v1`
к аффинному ядру slice 6–7. Lean/registry/toolchain/manifest НЕ меняются
(86/81, `stage6`/`scoped_only`, fingerprint прежний).

## 1. Канонический instance (почему именно он)

Базовое existence-доказательство даёт точные данные: бокс `X`, центр `m`,
предобуславливатель, интервальный невязочный остаток `p`, якобиан-бокс.
Оператор Кравчика `K(X) = m + p + W·(X−m)` аффинный, но его матрица
интервальная — подстановка в точечную аффинную лемму была бы нечестной.

Канонический linkage instance полностью выводим из base и тривиален по
содержанию, но реален по механизму (та же схема, что slice 3):

```text
M = 0 (нулевая матрица — неотрицательна тривиально)
t = m + mid(p) (точная середина интервального остатка, Fraction-арифметика)
X = base box
k = 1
```

Корректность: `X−m ∋ 0` ⇒ `K(X) ∋ m+mid(p) = t`; базовый checker уже доказал
`K(X) ⊆ X` (строго) ⇒ `t ∈ X` ⇒ `A(X) = {t} ⊆ X`. Checker перепроверяет всё
это независимо: соответствие `t` base-данным (точное равенство), затем
nesting через `affine_nstep_nesting_bound`. Глубокие instance (нетривиальные
M, k>1 из solver-трасс) — будущие слайсы с явным режимом.

## 1b. Gating (принципиально)

Linkage проверяется ТОЛЬКО когда base checker принял оператор
(`is_valid and claim_holds`, т.е. есть строгое самовложение `K(X) ⊆ X` —
ровно гипотеза аффинной леммы). Для valid-but-inconclusive контрактов
(оператор бокс не вкладывает — штатный исход, см.
`test_far_box_contract_is_valid_but_not_conclusive`) linkage неприменим:
гипотезы леммы нет, и требовать её было бы неверно — контракт обязан остаться
валидным. Факт при этом записан как "режим linkage пересчитан: неприменимо".
Безусловное требование linkage ломало бы осмысленное различие
valid/inconclusive и потому отвергнуто.

## 2. Что меняется

`_SOLVER_THEOREM_SPECS[EXISTENCE_THEOREM_CLAIM]`:

```text
checked_facts += 'affine_nesting_linkage_recomputed'   (3 → 4 факта)
```

Новые REQUIRED inputs контракта (только этот claim):

```text
affine_translation : list of exact rationals (канонический t, строки)
affine_step_count  : exact int ≥ 0 (канонически 1)
affine_linkage     : must be True
```

Builder `krawczyk_uniqueness_theorem_certificate(base_certificate)` — сигнатура
НЕ меняется: канонический instance полностью выводим, новых параметров нет.
`t` вычисляется точной Fraction-арифметикой из base proof; шаги валидации —
ValueError при отсутствии данных.

Checker (`check_solver_theorem_contract_proof`, ветка только этого claim
после base-верификации, ТОЛЬКО если base принят: `is_valid and claim_holds`):

1. `affine_linkage is True`, иначе ошибка;
2. из base proof: `m` (center), `mid(p)` (residual_center), бокс — точно;
   `translation` обязан совпасть с `m+mid(p)` поэлементно, иначе ошибка
   (соответствие linkage ↔ base enforced, а не на словах);
3. `affine_step_count` — точный `int ≥ 0`;
4. `affine_nstep_nesting_bound(zeros, t, lower, upper, k)` — ошибки в отчёт.

Если base не принят (нет строгого самовложения — гипотезы леммы нет),
linkage пропускается без ошибок: контракт остаётся валидным, но
неконклюзивным. M (нули) и бокс берутся из base, а не из declared inputs —
подменить отображение или бокс через inputs нельзя; declared только `t`
(сверяется), `k`, флаг.

## 3. Что slice 8 НЕ делает

- НЕ меняет `external_hypotheses` (остаются 2) и `excluded_claims`: якобиан и
  fixed-point theorem остаются external. Сужение — механическое.
- НЕ заявляет fixed-point, скорость, enclosure, preservation, conformance.
- НЕ меняет Lean, registry (86), toolchain, manifest, status/stage, freeze-tag,
  fingerprint, `library_sha256`.
- НЕ меняет остальные 7 контрактов. НЕ трогает Level 3 closure-документы.
- НЕ открывает Windows. НЕ объявляет Level 4.

## 4. Совместимость

Старые сертификаты без linkage-входов новый checker отвергает. Все живые
вызовы идут через обновлённый builder (сигнатура та же), тесты строят свежие
сертификаты и адаптируются автоматически.

## 5. Тесты

- `KrawczykUniquenessTheoremContracts`: canonical inputs present (translation
  совпадает с независимым пересчётом в тесте, count 1, flag True); custom k=2
  holds; подмены translation/steps/flag, отсутствие входов (с пересчётом хеша)
  → reject; steps bool/str → reject на уровне checker (подмена); far-box
  контракт остаётся valid-but-inconclusive (linkage пропущен без ошибок).
- Остальное без изменений; контракт CI — без изменений (48 модулей).
- Ожидаемо: docs `--check` current после перегенерации (состав 86/81 не менялся);
  полный сьют зелёный.

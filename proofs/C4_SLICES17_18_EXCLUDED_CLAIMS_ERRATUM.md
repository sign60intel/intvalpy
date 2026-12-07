# Erratum: slices 17–18 `excluded_claims` — duplicated/mechanical tokens

Дата: 2026-12-08.
Статус: исправлено в коммите slice 19 (`C4-strict slice 19 ...`).

## Что случилось

Python-блоки slices 17 (auto-F multiplication) и 18 (auto-F division)
создавались механической трансформацией строк (глобальные замены
`subtraction→multiplication→division`, `difference→product→quotient`).
Замены задели и `NON_CLAIMS`-кортежи, чего не было в процедуре slices
15/16 (там — точечные правки):

- slice 17: `*subtraction*` → `*multiplication*` дал дубли
  (`full_binary64_multiplication` ×2 и т.д., 4 дубля) и потерял токены
  `full_binary64_subtraction`, `binary64_negative_subtraction`,
  `binary64_subtraction`, `mixed_sign_binary64_subtraction`,
  `binary64_negative_difference`, `binary64_zero_difference`;
- slice 18: аналогично (4 дубля `*division*`, потеряны subtraction-,
  multiplication- и difference-токены);
- замены `difference→product→quotient` породили неологизмы
  `binary64_negative_product`, `binary64_zero_product`,
  `binary64_negative_quotient`, `binary64_zero_quotient` — эти токены не
  используются нигде больше в репозитории (конвенция чистых slices
  13/14 — `binary64_negative_difference` / `binary64_zero_difference`).

## Почему CI был зелёным

`test_algebraic_core_spec_non_claims_match_registry` сравнивает spec и
registry как множества: дубли схлопываются, а обе стороны содержали
одни и те же искажения (registry писался из спека). Дефект был
самоконсистентным и потому невидимым для механических проверок.

## Исправление

- `intvalpy/kernel/proof_carrying.py`: кортежи 17/18 заменены на
  канонический 39-токенный набор (побайтово равен наборам slices
  15/16/19; проверено программно).
- `proofs/theorem_registry.json`: записи 17/18 переписаны из спека.
- `test/test_binary64_automatic_binade_selection_{multiplication,division}_core.py`:
  граничные списки токенов приведены к каноническим (убраны дубли
  и неологизмы).
- `proofs/theorem_manifest.json`, `doc/src/proof_specs.rst`:
  регенерированы.
- Поведение checker'ов не менялось (`excluded_claims` — маркер скоупа,
  не ветвление решений; trusted-base граница не тронута).

## Урок для процедуры

Глобальные строковые замены по Python-блоку запрещены для будущих
слайсов, если блок содержит `NON_CLAIMS`: кортеж либо копируется
побайтово отдельным шагом с проверкой уникальности токенов, либо
наследуется без изменений. В процедуру slice 19 это уже заложено
(побайтовое равенство всех пяти кортежей проверено скриптом).

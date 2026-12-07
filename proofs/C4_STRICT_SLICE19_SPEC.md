# C4-strict slice 19 — cross-binade mixed-sign addition positive (spec)

Дата: 2026-12-08.
Baseline: `a02c59a` (C4-strict slice 18 зелёный на 3 ОС).
Девятнадцатый slice строгого пути C4: outward для точной положительной
суммы знаковых операндов — левый negative (`sign = true`, бинад `E1`),
правый positive (`sign = false`, бинад `E2`, возможно `E2 ≠ E1`) —
с проверенным выходным бинадом F. Первый slice семейства cross-binade
mixed-sign: знаковый мост (паттерн slice 7) поверх cross-binade ядра
(паттерн slice 12, reuse принятого slice 12, не 3b напрямую).

## 1. Что уже есть (измерено, не предполагается)

- Slice 7: mixed-sign addition positive в одном бинаде (shift `k`,
  reuse 3c-ядра на stripped-паре).
- Slice 12: cross-binade subtraction positive (E1/E2/F, scaled-диапазон,
  прямой вызов 3b).
- Slices 15–18: automatic binade selection для всех операций (derived F).
- Slice 3e: checker fenv independence — только синтаксическая
  независимость, НЕ модель.

**Не доказано**: знаковые операции в разных бинадах (любой знак,
любая операция), nonpositive cross-binade mixed-sign суммы, связь
с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64CrossBinadeMixedSignAdditionPositive.lean`
(знаковый мост по образцу доказательства slice 7, ядро — slice 12):

```text
theorem binary64_cross_binade_mixed_sign_addition_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045,
    left.sign = true, right.sign = false,
    left.exponent = E1, right.exponent = E2,
    mantissas < 2^52,
    0 ≤ scaledMantissa F (right_mag − left_mag) ≤ 2^52 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left + decodeSigned right ≤ decodeSigned up
```

Доказательство: stripped-копии (`sign := false`), `decodeSigned`-леммы,
вызов `binary64_cross_binade_subtraction_positive_outward E2 E1 F`
на паре `(rightPos, leftPos)`, мост `linarith`. Без
`sorry`/`admit`/`axiom`/`unsafe`; сборка со второго захода (первый —
перепутанный порядок бинад `E1 E2` вместо `E2 E1`, поймано элаборатором).

По ходу найден и зафиксирован нетривиальный факт: `rw` по
`decodePositiveNormal`-равенствам через 3b-контейнеры зацикливает
унификатор (`whnf`-таймаут), т.к. контейнеры несут proof-аргументы с
магнитудами. Обход: `rw` только в маленьких целях (гипотезы scaled) +
прямые `exact henc.1/2` через proof irrelevance (см. комментарий в файле
и AUDIT N5). Тот же приём понадобится всем будущим знаковым слайсам
поверх 3b-стиля.

### Python

- `BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_POSITIVE_CLAIM =
  'kernel.binary64_cross_binade_mixed_sign_addition_positive.v1'`.
- Spec: 22 checked facts (зеркало slice 12 + `left_sign_negative`,
  `right_sign_positive` как в slice 7, `sum_positive_holds`,
  `sum_*` вместо `difference_*`; вход `sum_value`).
- Facts: левый парсится `_binary64_negative_bits_shape` (sign обязан
  быть True), правый/контейнеры — позитивным шейпом; signed recompute
  `left_signed = −left_mag`, `sum = left_signed + right_signed`;
  положительность — строгим рациональным `0 < sum` (mantissa-трюк
  slice 7 здесь неприменим — разные бинады).
- Checker: знаковый шейп для `left_bits` (как checker slice 7 — иначе
  `None != tuple` и ложный reject, поймано тестами), mapping на
  `left_signed`/`right_signed`; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема (всего 126) + исправлены
  записи 17/18 (см. §4).
- `proofs/toolchain.json`: +1 allowed claim, 120 → 121.
- `proofs/lakefile.toml`: root
  `kernel.Binary64CrossBinadeMixedSignAdditionPositive`.
- manifest (119 proof files, 126 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_cross_binade_mixed_sign_addition_positive_core.py`
(19 тестов): структура slice 12 + знаковые мутации (sign-флипы left/right
обязаны reject'иться шейпами) + явный nonpositive-тест (отрицательная
и нулевая суммы через мутацию валидного пейлоада — `components()` для
них assert'ится, т.к. F не существует). CASES: `(520,521)`, `(600,601)`,
`(999,1000)`, `(520,520)` с F, выведенным сканированием.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: cross-binade
  mixed-sign subtraction/multiplication/division, nonpositive суммы,
  automatic policy F, связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–18 (кроме ремонта §4), `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Collateral repair: slices 17–18 `excluded_claims`

В этом же коммите — исправление дефекта из
`proofs/C4_SLICES17_18_EXCLUDED_CLAIMS_ERRATUM.md`: глобальные замены
при генерации блоков 17/18 задели NON_CLAIMS-кортежи (дубли токенов,
потеря subtraction/difference-токенов, неологизмы `zero_product` и т.д.).
Исправлено: spec-кортежи → канонический набор, записи registry 17/18
переписаны из спека, граничные тесты 17/18 приведены к каноническому
списку, manifest/docs регенерированы. Поведение checker'ов не менялось.
Впредь: глобальные замены по блокам с NON_CLAIMS запрещены.

## 5. Дальнейший шаг (после зелёного CI)

Кандидат slice 20: cross-binade mixed-sign subtraction negative
(симметрия: `(−a) − b < 0`, ядро — проверенное вычитание) либо
nonpositive-версия этого слайса. Level 3/4 не объявляется без отдельного
решения владельца.

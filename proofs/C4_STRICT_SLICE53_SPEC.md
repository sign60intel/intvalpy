# C4-strict slice 53 — automatic-binade neg/neg subtraction, positive difference (spec)

Дата: 2026-12-09.
Baseline: `a5e19ad` (slice 52, CI 3/3 — без отклонений).
Третий slice семейства auto neg/neg: оба операнда negative,
`(−mL) − (−mR) = mR − mL > 0` при `mR > mL` — положительная разность,
контейнеры positive floor/ceil. Без witnessed cross-binade зеркала
(сл. 37/38 покрывают другие знаковые комбинации): Lean-доказательство —
свежая композиция принятого сл.-12 ядра; Python-чеекер — по схеме
derived-F сл. 41 (зеркалит структуру сл. 25 с перевёрнутыми знаками
левого операнда).

## 1. Что уже есть (измерено, не предполагается)

- Slice 12: cross-binade subtraction positive — Lean-ядро.
- Slice 19: структура sign-bridge + `linarith`-финала для positive
  результата через сл.-12 ядро — образец тактики.
- Slice 25: Python-структура positive-разности (positive контейнеры,
  `difference_positive_holds`) — шаблон блока/теста.
- Случай разобран чтением сл. 37 (positive операнды, отрицательная
  разность) и сл. 38 (оба negative, отрицательная разность при
  mL ≥ mR): positive-difference neg/neg остаётся непокрытой —
  это и есть slice-53.

**Не доказано**: auto neg/neg mul/div, automatic *policy* выбора F
сверх checked range, связь с реальным `double`, IEEE/fenv/compiled.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64AutomaticBinadeNegativeSubtractionPositive.lean`
(теорема
`binary64_automatic_binade_negative_subtraction_positive_outward`;
знаковые мосты `−magL`/`−magR`, сл.-12 ядро на паре `(right, left)`,
positive контейнеры, `linarith`-финал как в сл. 19):

```text
theorem binary64_automatic_binade_negative_subtraction_positive_outward
    (E1 E2 F : Nat) (left right : Bits),
    1 ≤ F ≤ 2045, left.sign = true, right.sign = true,
    exponents = E1/E2, mantissas < 2^52,
    0 ≤ scaledMantissa F (mR − mL) ≤ 2^52 − 1
────────────────────────────────────────────
downPos ≤ (−mL) − (−mR) ≤ upPos   (positive контейнеры, без sign flip)
```

Пойманный машиной баг (честная запись): первая версия файла
унаследовала из шаблона сл. 19 заключение со знаком `+`
(`decodeSigned left + decodeSigned right`), и локальный `lake build`
упал с `linarith failed to find a contradiction` — т.е. чекер
отверг ложную (в общем случае) формулировку. Исправлено на `-`
(`decodeSigned left - decodeSigned right`); сборка exit 0 (4611 jobs).
Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM =
  'kernel.binary64_automatic_binade_negative_subtraction_positive.v1'`.
- Spec: 23 checked facts (структура сл. 25 + `output_exponent_consistent`,
  `left_sign_negative` вместо `left_sign_positive`); F выводится из
  `down_bits[0]`; `difference_positive_holds` (строгое); scaled на
  разности (= mR − mL, что совпадает со signed-разностью).
- Checker: negative шейпы обоих операндов, positive контейнеры;
  trusted-base, экспорт.
- Non-claims: канон-39 побайтово (равенство телу сл. 33 проверено
  программно в генераторе).

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 160. Позиция —
  после сл.-25 зеркала (шаблона Python-блока); в `formal_statement`
  явно зафиксировано отсутствие witnessed cross-binade зеркала.
- `proofs/toolchain.json`: +1 allowed claim, 154 → 155.
- `proofs/lakefile.toml`: root
  `kernel.Binary64AutomaticBinadeNegativeSubtractionPositive`.
- manifest (153 proof files, 160 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_automatic_binade_negative_subtraction_positive_core.py`
(21 тест): сгенерирован из теста сл. 25 скриптом; CASES с mR > mL
(включая (520,520,0,5)); `components()` с F-loop; `test_negative_container_sign_is_rejected`
сохранён; добавлен `test_output_exponent_must_be_consistent`;
добавлен `test_nonpositive_difference_is_rejected` (negative через
swap операндов валидного кейса — F/контейнеры не меняются; zero через
уравнивание операндов, домен сл. 6).
21/21 (первый прогон: 20/21 — падал `test_nonpositive...` на assert'е
генератора `components()` для отрицательного total; исправлено:
negative-кейс строится swap'ом, а не прямым вызовом; перегенерировано —
21/21).

### Процессные находки (без последствий)

1. Scope-инцидент предотвращён guard'ом: между сл. 25 и сл. 26 лежит
   блок сл. 46; scope сужен до [slice25, slice46).
2. Якорь return-dict сл. 25 отличается порядком ключей — учтён.
3. Lean-баг `+`/`-` пойман локальной сборкой до коммита (см. §2).

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: auto
  neg/neg mul/div, automatic policy F, связь с реальным `double`
  (C5 `OPEN`).
- НЕ снимает non-claims (39 excluded, канонический набор).
- НЕ трогает slices 1–52, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.
- Scope сл. 53 — только positive-difference; negative-difference
  остаётся за сл. 52.

## 4. Дальнейший шаг (после зелёного CI)

Кандидаты: auto neg/neg mul (зеркало сл. 39), auto neg/neg div
(зеркало сл. 40) — на решение владельца. Level 3/4 не объявляется без
отдельного решения владельца.

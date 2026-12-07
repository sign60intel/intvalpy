# C4-strict slice 6 — negative-normal zero difference (spec)

Дата: 2026-12-08.
Baseline: `fae2b35` (C4-strict slice 5 зелёный на 3 ОС).
Шестой slice строгого пути C4: точная нулевая разность двух negative
normal binary64-паттернов в одном бинаде с равными мантиссами. Закрывает
разрыв между slice 2 (неположительный результат) и slice 3
(положительный результат) для same-binade negative subtraction.

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slices 1–5: `decodeSigned`, negative addition, subtraction
  (оба знака), multiplication, division.
- WP-3 slice 3d1: zero/subnormal grid
  (`decodeSubnormal`, `subnormalStep`, канонический zero-контейнер).
- Нормальные floor/ceil контейнеры не могут представить ноль: их
  минимальная величина `2^52 · 2^(F−1075) > 0`.

**Не доказано**: nonzero-разность в этом slice; signed-zero семантика;
mixed-sign; cross-binade; связь с реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл
`proofs/kernel/Binary64NegativeNormalZeroDifference.lean`:

```text
theorem binary64_negative_normal_zero_difference_outward
    (E : Nat) (left right : Bits),
    1 ≤ E ≤ 2044,
    left.sign = right.sign = true,
    left.exponent = right.exponent = E,
    left.mantissa < 2^52, right.mantissa < 2^52,
    left.mantissa = right.mantissa
────────────────────────────────────────────────────────────
decodeSubnormal zeroBits ≤ decodeSigned left − decodeSigned right
  ∧ decodeSigned left − decodeSigned right ≤ decodeSubnormal zeroBits
```

где `zeroBits = { sign := false, exponent := 0, mantissa := 0 }` —
канонический positive zero-контейнер, декодируемый через принятый
`decodeSubnormal` (не через normal decode). Доказательство:
`decodeSigned` обоих операндов равен `−decodePositiveNormal`; при равных
экспоненте и мантиссе величины совпадают, значит
`(−L) − (−L) = 0`; `decodeSubnormal zeroBits = 0`. Без
`sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM =
  'kernel.binary64_negative_normal_zero_difference.v1'`.
- `_BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_SPEC`
  (`external_hypotheses = ()`, 21 checked fact).
- Facts: точный `Fraction`-пересчёт magnitude/signed-декодов, равенства
  мантисс, нулевой разности, канонического zero-контейнера
  (`(0, 0)` + `kind = 'zero'`), `decodeSubnormal`-значений и обоих
  неравенств; входы negative-shape, контейнеры positive-shape.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 109
  (`excluded_claims` = 38: positive/negative-result разности и
  signed-zero семантика явно вне этого slice, `binary64_zero_difference`
  больше не non-claim).
- `proofs/toolchain.json`: +1 allowed claim, 103 → 104.
- `proofs/lakefile.toml`: root
  `kernel.Binary64NegativeNormalZeroDifference`.
- manifest (102 proof files, 109 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_negative_normal_zero_difference_core.py`
(19 тестов): zero-разность на разных E (1…2044), канонический
zero-контейнер, отказ при неравных мантиссах, nonzero difference,
nonzero endpoint, неверных bits/kinds/exponents, wire hardening,
envelope, hash, документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты: mixed-sign
  (все операции), nonzero-разность в других конфигурациях, signed-zero
  семантика, cross-binade, связь с реальным `double` (WP-5, C5 strict
  `OPEN`).
- НЕ снимает non-claims: 38 excluded; `binary64_zero_difference` снят
  только потому, что этот частный случай теперь покрыт, остальные
  токены сохранены и дополнены тремя явными маркерами.
- НЕ трогает 3c1–3c4/3d/3e, slices 1–5, `_TRUSTED_BASE_BOUNDARY`,
  stage/status, freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение; ноль здесь —
  положительный, `−0` вне модели.

## 4. Дальнейший шаг (после зелёного CI)

Slices 2 + 3 + 6 вместе покрывают same-binade negative subtraction для
положительной, неположительной и нулевой разности. Кандидаты slice 7:
mixed-sign addition, cross-binade renormalization или negative addition
в других бинадах. Level 3/4 не объявляется без отдельного решения
владельца.

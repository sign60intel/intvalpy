# C4-strict slice 2 — negative-normal subtraction outward enclosure (spec)

Дата: 2026-12-08.
Baseline: `bf4d0b8` (C4-strict slice 1 зелёный на 3 ОС).
Второй slice строгого пути C4: outward для точной разности двух negative
normal binary64-паттернов в одном бинаде, неположительный случай
(`mR ≤ mL` в модулях).

## 1. Что уже есть (измерено, не предполагается)

- C4-strict slice 1: `decodeSigned`, negation symmetry для сложения,
  sign-flip контейнеры со swap.
- WP-3 slice 3c2: positive subtraction core
  (`subtraction_scaled_nonneg`, `subtraction_scaled_le`) + slice 3b
  rounding; выходной бинад-свидетель `F`, `E = F + k`, checked
  shifted-difference range.
- 3c1–3c4 покрывают только `sign = false` в одном бинаде.

**Не доказано**: machine-checked outward для операндов с `sign = true`
в вычитании; positive-result случай (`mL < mR`); mixed-sign; связь с
реальным `double`.

## 2. Что добавляет slice

### Lean

Новый файл `proofs/kernel/Binary64NegativeNormalSubtraction.lean`:

```text
theorem binary64_negative_normal_subtraction_outward
    (E F k : Nat) (left right : Bits),
    1 ≤ E ≤ 2044, 1 ≤ F ≤ 2045, E = F + k,
    left.sign = right.sign = true,
    left.exponent = right.exponent = E,
    right.mantissa ≤ left.mantissa,
    2^52 ≤ (mL − mR)·2^k ≤ 2^53 − 1
────────────────────────────────────────────────────────────
decodeSigned down ≤ decodeSigned left − decodeSigned right
  ∧ decodeSigned left − decodeSigned right ≤ decodeSigned up
```

где `down`/`up` — sign-флипнутые positive `subtractionUp/DownBits`
(down держит magnitude ceil, up — magnitude floor).
Доказательство: подписанная разность = `−(mL − mR)`; прямой вызов
accepted slice 3b на разности модулей (теорема 3c2 для переиспользования
не подходит — требует `sign = false`); `eup`/`edn` связывают контейнеры;
финал — `linarith`. Без `sorry`/`admit`/`axiom`/`unsafe`.

### Python

- `BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM =
  'kernel.binary64_negative_normal_subtraction.v1'`.
- `_BINARY64_NEGATIVE_NORMAL_SUBTRACTION_SPEC` (`external_hypotheses =
  ()`, 24 checked facts: зеркало 3c2 + `left/right_sign_negative` +
  `difference_nonpositive_holds`).
- Facts: точный `Fraction`-пересчёт модулей, подписанных декодов,
  негированной разности, output-свидетеля, shifted range, swapped
  контейнеров, обоих неравенств.
- Checker с теми же декораторами wire hardening; trusted-base, экспорт.

### Реестр и тулинг

- `proofs/theorem_registry.json`: +1 теорема, всего 105
  (`excluded_claims` = 32: список 3c2-формы + `binary64_negative_addition`,
  `binary64_negative_multiplication`, `binary64_negative_division`,
  `binary64_positive_result_difference`, `mixed_sign_binary64_arithmetic`;
  порядок = spec).
- `proofs/toolchain.json`: +1 allowed claim, 99 → 100.
- `proofs/lakefile.toml`: root `kernel.Binary64NegativeNormalSubtraction`.
- manifest (98 proof files, 105 теорем) и `doc/src/proof_specs.rst`
  регенерированы.

### Тесты

`test/test_binary64_negative_normal_subtraction_core.py` (19 тестов):
зеркало CASES 3c2 со `sign=True`, swap-контейнеры, tight-случай
(`scaled = 2`), `positive_result_differences_are_rejected` (mL < mR —
  вне slice), отрицательные (split, endpoints, exponents, patterns incl.
  `sign=False` reject, output bits, wire hardening, envelope, hash),
  документационный контракт и CI matrix.

## 3. Что slice НЕ делает (честная граница C4 strict)

- НЕ закрывает GATE-3 strict: остаётся `BLOCKER`. Открыты:
  positive-result случай, negative mul/div, mixed-sign, cross-binade,
  связь с реальным `double` (WP-5, C5 strict `OPEN`).
- НЕ снимает non-claims (32 excluded, 5 новых токенов добавлены).
- НЕ трогает 3c1–3c4/3d/3e, `_TRUSTED_BASE_BOUNDARY`, stage/status,
  freeze-tag, `verified`-ID, Level 3/4 closure-документы.
- НЕ заявляет compiled/IEEE-754/libm/fenv поведение.

## 4. Дальнейший шаг (после зелёного CI)

C4-strict slice 3 (кандидат): positive-result negative subtraction
(`mL < mR`: swap ролей + positive core 3c2 без отрицания) либо
negative-normal multiplication (знак `+`, модули перемножаются).
Level 3/4 не объявляется без отдельного решения владельца.

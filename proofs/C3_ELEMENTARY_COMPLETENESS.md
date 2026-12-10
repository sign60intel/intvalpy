# C3 elementary completeness — governance record

Дата: 2026-12-10.
Baseline: `0df48e6` (C3-strict slice 15, CI 3/3).
Тип: измерительный/governance-артефакт. Не доказательство, не изменяет
manifest, claims, non-claims или статусы. GATE-3 strict остаётся `BLOCKER`;
Level 3/4 не объявляются.

## 1. Цель

Зафиксировать фактическое покрытие элементарных функций WP-4/C3 strict:
какие функции, на каких доменах и в каких формах имеют machine-checked
outward enclosures, а какие границы остаются вне claims. Это закрывает
«фиксацию elementary completeness» из SPEC slice 13/15 без расширения claims.

## 2. Оси

- **Функция**: `sqrt`, `exp`, `log`, `sin`, `cos`.
- **Форма**: `witness` (рациональный bracket `lo ≤ f(x) ≤ hi` на
  ограниченном домене), `outward` (композиция с bounded rounding
  `roundDown ≤ f(x) ≤ roundUp`), `full` (точное argument reduction к
  приведённому домену + outward), `tight` (фиксированный рациональный
  branch-бракет + outward), `tight full` (tight-бракет + full reduction).
- **Домен**: ограниченный (`unit ball`, `[1,4]`, `[1,2]`, `[-π,π]`) или
  полный рациональный (через reduction).
- **Режим**: rational witness (WP-4 scoped) или C3-strict.

## 3. WP-4 rational witness (scoped, 5 claims)

| Функция | Claim | Домен | Аудит |
|---|---|---|---|
| sqrt | `kernel.sqrt_rational_witness_enclosure.v1` | `x ≥ 0`, square bracket | AUDIT59 |
| exp | `kernel.exp_rational_witness_enclosure.v1` | `|x| ≤ 1`, Taylor/remainder | AUDIT60 |
| log | `kernel.log_artanh_tail_rational_witness_enclosure.v1` | `x ∈ [1,2]`, artanh tail | AUDIT61 |
| cos | `kernel.cos_rational_witness_enclosure.v1` | `|x| ≤ 1`, alternating tail | AUDIT62 |
| sin | `kernel.sin_rational_witness_enclosure.v1` | `|x| ≤ 1`, alternating tail | AUDIT63 |

## 4. WP-4 directed rounding (5 claims, slices 35–39)

| Функция | Claim | Домен | Аудит |
|---|---|---|---|
| exp | `kernel.exp_outward_rounding.v1` | `|x| ≤ 1` | WP-L4-1 slice 35 |
| log | `kernel.log_outward_rounding.v1` | `x ∈ [1,2]` | slice 36 |
| cos | `kernel.cos_outward_rounding.v1` | `|x| ≤ 1` | slice 37 |
| sin | `kernel.sin_outward_rounding.v1` | `|x| ≤ 1` | slice 38 |
| sqrt | `kernel.sqrt_outward_rounding.v1` | `x ≥ 0` | slice 39 |

Slice 40 снял `machine_checked_series_remainders` из 8 exp/log/cos/sin
теорем (rational witness + outward rounding), где proof опирается на
Mathlib-оценки; для `sqrt` (без ряда) токен сохранён.

## 5. C3-strict slices 1–15 (elementary functions)

| Slice | Функция | Форма | Домен | Claim |
|---|---|---|---|---|
| 1 | sin/cos | period reduction | целые периоды | `kernel.sin_cos_period_reduction.v1` |
| 2 | sin/cos | symmetry reduction | симметрия к первичному интервалу | `kernel.sin_cos_symmetry_reduction.v1` |
| 3 | sin/cos | primary enclosure | in-ball series + рамка `±1` | `kernel.sin_cos_primary_enclosure.v1` |
| 4 | sin/cos | full outward | первичный интервал | `kernel.sin_cos_full_outward_enclosure.v1` |
| 5 | sin/cos | tight monotone ring | `1 ≤ |s| ≤ π/2` | `kernel.sin_cos_monotone_ring.v1` |
| 6 | sin/cos | tight full | `q = twoPiLo` | `kernel.sin_cos_tight_full_outward_enclosure.v1` |
| 7 | exp | full-range outward | `x = y·2^k`, `|y| ≤ 1` | `kernel.exp_full_outward_enclosure.v1` |
| 8 | log | full-range outward | `x = y·2^k`, `1 ≤ y ≤ 2` | `kernel.log_full_outward_enclosure.v1` |
| 9 | sqrt | full-range outward | `x = y·4^k`, `1 ≤ y ≤ 4` | `kernel.sqrt_full_outward_enclosure.v1` |
| 10 | sqrt | tight bracket | `y ∈ [1,4]`, split `9/4` | `kernel.sqrt_tight_outward_enclosure.v1` |
| 11 | sqrt | tight full-range | `x = y·4^k`, tight bracket | `kernel.sqrt_tight_full_outward_enclosure.v1` |
| 12 | sin/cos | q-independent monotone ring | `twoPiLo ≤ q ≤ twoPiHi` | `kernel.sin_cos_monotone_ring_q.v1` |
| 13 | sin/cos | q-independent tight full | `twoPiLo ≤ q ≤ twoPiHi` | `kernel.sin_cos_tight_full_outward_enclosure_q.v1` |
| 14 | exp | tight full-range | `x = y·2^k`, `|y| ≤ 1`, fixed branch | `kernel.exp_tight_full_outward_enclosure.v1` |
| 15 | log | tight full-range | `x = y·2^k`, `1 ≤ y ≤ 2`, fixed branch | `kernel.log_tight_full_outward_enclosure.v1` |

## 6. Покрытие по функциям (scoped)

| Функция | Рациональный witness | Directed rounding | Full-range | Tight/full |
|---|---|---|---|---|
| sqrt | ✓ | ✓ | ✓ | ✓ |
| exp | ✓ (unit ball) | ✓ (unit ball) | ✓ | ✓ (slice 14) |
| log | ✓ (`[1,2]`) | ✓ (`[1,2]`) | ✓ | ✓ (slice 15) |
| sin | ✓ (unit ball) | ✓ (unit ball) | ✓ | ✓ (slices 6, 13) |
| cos | ✓ (unit ball) | ✓ (unit ball) | ✓ | ✓ (slices 6, 13) |

## 7. Не-claims (сохраняются)

Системный уровень:
- `machine_checked_transcendental_theorems` (не снят: покрытие
  ограничено конкретными функциями/доменами/формами).
- `machine_checked_series_remainders` (снят только там, где есть proof:
  8 exp/log/cos/sin теорем; остаётся для sqrt и системного уровня).
- `global_argument_reduction` (остаётся; reduction есть только для
  конкретных rational-split путей, не libm-style global reduction).
- `transcendental_operations`, `IEEE_754_rounding`,
  `full_binary64_outward_rounding`, `rounding_mode_conformance`,
  `fenv_state`, `real_double_link`, `verified_compiled_kernel`,
  `verified_libm_conformance`, `Cython_extension_conformance`,
  `global_argument_reduction`.

Per-theorem excluded claims сохраняют все 7 токенов для C3-strict
full/tight slices; WP-4 rational witness/outward slices сохраняют свои
inherited non-claims.

## 8. Что НЕ заявляется

- Общие transcendental-операции или полный machine-checked C3.
- IEEE-754 rounding, fenv, compiled/libm conformance, real `double`.
- Overflow/underflow, subnormal, NaN/Infinity, general arbitrary
  precision.
- Автоматический выбор `p`/`q`/`k`/`order`.
- Level 3/Level 4.

## 9. Статусы

```text
C3 strict        : PARTIAL (GATE-3 BLOCKER)
GATE-3 strict    : BLOCKER
GATE-4           : NOT PASSED
Level 3 scoped   : DECLARED_SCOPED
Level 3 strict   : NOT CLAIMED
Level 4          : NOT DECLARED
```

GATE-3 strict снимается только отдельным owner-решением после strict
C5/C9 и completion audit. Настоящий документ — измерение, не разрешение.
EOF
echo done
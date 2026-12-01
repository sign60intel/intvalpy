# WP-L4-1 slice 20 — legacy inventory (spec)

Дата: 2026-12-01.
Baseline: `a0d6187` (slice 19). Windows закрыт до финализации Level 4.
Настоящий slice — инвентаризация legacy/witness-only поверхности solver'а
(первая половина WP-L4-2 работы): классификация, что выдаёт proof-carrying
сертификаты, что — честно маркированные witness-only/эвристики, а что —
plain-значения без сертификационных претензий. Только аудит-документ +
tripwire-тест + регистрация в CI. Lean, registry, toolchain, manifest,
status/stage, production-код — без изменений (89/107).

## 1. Классификация (4 корзины)

- **P (proof-carrying)**: `is_certified` — property через trusted checker,
  `claim` + `checker_version` + `inputs_hash`, метод `.check()`.
  8 семейств WP-L4-1 (base + theorem contracts), kernel cores, proof_pipeline.
- **W (witness-only, маркированный)**: нет proof term / checker-backed флага,
  но docstring + тест явно фиксируют witness-only статус.
  Эталон: `hansen_sengupta_certificate` (docstring + тест); рядом:
  Rohn LP enclosure note, legacy PSS/PPS plain returns, Gauss-Seidel plain box,
  vertex_solutions plain array, multimethod NotWorse (нет is_certified поля).
- **H (heuristic/sampling records)**: `is_certified: bool` — обычное поле,
  вычисленное из сэмплирования/эвристики, БЕЗ checker'а. Полный pinned-список
  (79 классов) — в аудите; честная маркировка — через docstrings (проверено
  выборочно: сэмплинг/оценка/достаточные условия явно названы).
- **N (plain)**: обычные значения без сертификационной риторики
  (ndarray, Interval, `pruned`, `direction`). Претензий нет.

## 2. Объём и границы

Полный построчный data-flow аудит всех H-классов — за пределами одного slice;
настоящий slice фиксирует: (а) точные множества P/H (механически проверяемо),
(б) правило "никаких новых certificate-классов и смен backing'а без явного
решения" через tripwire-тест, (в) W-инвариант hansen-sengupta структурно
(класс остаётся в H-множестве, не в P). Массовые docstring-правки НЕ делаются:
во-первых, выборочная проверка показала честную маркировку в рискованных
местах; во-вторых, blanket-ярлыки рискуют неверно описать точные
пересчёты; в-третьих — шум диффа. Точечные правки — отдельными слайсами
при необходимости.

## 3. Что slice НЕ делает

- НЕ меняет поведение, Lean, registry (89), toolchain, manifest, status/stage,
  freeze-tag, fingerprint, `library_sha256`.
- НЕ встраивает контракты в живые API — это следующий шаг (slice 21+),
  которому настоящий инвентарь служит входом: сейчас только ОДИН живой
  вызов строит theorem contract (`proof_pipeline.py` → Krawczyk), остальные
  7 — через тесты.
- НЕ объявляет Level 3/4. НЕ открывает Windows. НЕ трогает Level 3 closure-документы.

## 4. Ожидаемо

- `proofs/WP_L4_2_LEGACY_INVENTORY.md` — таблицы P/W/H/N с доказательствами.
- `test/test_legacy_witness_marking.py` — tripwire (53-й модуль proof suite):
  pinned H-множество (ровно 79), pinned P-свойства (checker-backed),
  hansen structural invariant.
- Полный сьют зелёный (состав 89/107 не меняется); RAG — как получится
  (MCP недоступен с slice 9; наверстать пакетно при восстановлении).

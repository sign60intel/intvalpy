# WP-9 / D6 DRAFT — черновик (исторический документ)

Дата: 2026-11-30. WP-9/D6 применён 2026-12-01; фактическое состояние описано в
`proofs/D6_SCOPED_ONLY_RECORD.md`.

## 1. Статус

```text
D5: ACCEPTED — F-05 закрыта
F-04 / C6: OPEN — push недоступен, remote логов нет
GATE-5 strict: NOT PASSED
D6: PENDING
WP-9: NOT STARTED
Completion audit: NOT STARTED
Level 3: NOT DECLARED
```

Этот файл — подготовка будущего решения, а не само решение D6. manifest
остаётся:

```text
"stage": "stage6"
"status": "declared"
```

## 2. Почему сейчас не применяется

По `GAP_LEVEL3_PLAN.md §4`:

```text
WP-5 → WP-6 → GATE-5 → WP-8 → WP-9 → COMPLETION AUDIT
```

GATE-5 требует закрытых `C5`, `C9`, `C6`, `F-04` и наличия remote логов.
Сейчас F-04/C6 OPEN, поэтому переход к WP-9 был бы formal out-of-order.
D5 закрывает только F-05/WP-8 и не даёт права на D6.

## 3. Что должно произойти перед применением D6

1. **Новое разрешение D1** от владельца на authenticated push.
2. WP-7 / remote proof-run по `proofs/WP7_PENDING_REMOTE_RUN.md`.
3. Реальные remote логи для pinned commit на трёх ОС.
4. Фиксация GATE-5 отдельной записью в `CURRENT_DESC.md` и audit-отчётом.
5. Явное решение D6 с выбранным target status и новой freeze-границей.

Если после WP-8/D5 появится новый tracked commit, necesary re-pin: все проверки
повторяются на новом commit, и он становится финальным evidence-anchor.

## 4. Проект решения D6

```text
D6: PENDING — не принято

Предлагаемая форма:
  status: <должен быть выбран явным решением, 현재 "declared">
  stage:  <должен быть выбран явным решением, текущая граница "stage6">
  freeze-tag: пересчитать из финальных Lean/toolchain-файлов
  fingerprint: пересчитать, текущий sha256
               04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
```

Нельзя автоматически считать, что новый status уже известен, или что старый
fingerprint остаётся корректным после изменения границы.

## 5. Что D6 должен сохранить

```text
ORACLE_NON_CLAIMS                  : ровно 5 элементов, без расширения
9 WP-6 spec-local excluded claims  : byte-identical
10 global excluded claims          : без расширения
live scope tokens                  : ровно 2
ID с "verified"                    : не добавлять
freeze-tag / toolchain pin         : пересчитать явно, не по умолчанию
```

Любое скрытое расширение non-claims делает WP-9 несовместимым с планом.

## 6. Порядок команд при будущем применении

После D1/F-04 и явного D6:

```bash
cd /home/serg/WORK/intvalpy/proofs
/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lake build IntvalpyKernel

cd /home/serg/WORK/intvalpy
/tmp/opencode/intvalpy-venv/bin/python proofs/manage_theorem_manifest.py --check

cd /tmp/opencode
/tmp/opencode/intvalpy-venv/bin/python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check
```

Генерация manifest/docs выполняется только отдельным решением и отдельным
коммитом. После этого проводится completion audit по C1–C10. Только положительный
verdict completion audit даёт право на формулировку:

```text
Level 3 реализован machine-checked kernel в заявленном объёме
```

## 7. Что не делать сейчас

```text
manifest --generate               : НЕ выполнять
manifest status/stage правки      : НЕ выполнять
freeze-tag/fingerprint правки     : НЕ выполнять
docs regeneration                 : НЕ выполнять
commit / push                     : НЕ выполнять
Level 3 formulation               : НЕ использовать
```

Текущее состояние остаётся scoped-complete только в machine-checked sense;
F-04/C6, C10/D6 OPEN; strict GATE-3 `BLOCKER`, GATE-4/GATE-5 не пройдены.

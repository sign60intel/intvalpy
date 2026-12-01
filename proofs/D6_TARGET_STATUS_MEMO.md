# D6 TARGET STATUS MEMO — подготовка решения (исторический документ)

Дата: 2026-11-30. D6 принят 2026-12-01; фактическое применение описано в
`proofs/D6_SCOPED_ONLY_RECORD.md`.

Этот меморандум подготовлен до решения и не выбирает target status/stage за
пользователя. Текущее состояние после D6: `stage6` / `scoped_only`.

---

## 1. Текущее состояние

```text
D6                    : PENDING
WP-9                  : NOT STARTED
F-05                  : CLOSED_BY_D5
F-04 / C6             : OPEN — нет push и remote proof-логов
D1                    : DEFERRED_NO_OWNER_AUTH
GATE-5 strict         : NOT PASSED
Completion audit      : NOT STARTED (есть только dry-run)
Level 3               : NOT DECLARED
```

Текущие значения в `proofs/theorem_manifest.json`:

```text
"stage"  : "stage6"
"status" : "declared"
fingerprint sha256 :
  04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
```

---

## 2. Что именно должно быть решено

D6 не применяется автоматически. Явному выбору подлежат:

1. **target `stage`** — не выбран;
2. **target `status`** — не выбран;
3. **freeze-tag / fingerprint** — пересчитать из финальных tracked-файлов;
4. **excluded_claims / non-claims** — можно трогать только без расширения границы;
5. **момент применения** — только после F-04, GATE-5 и re-pin.

Настоящий меморандум не подставляет готовую строку `status`. Точный token
должен быть зафиксирован пользователем отдельным решением.

---

## 3. Возможные направления, не готовые значения

| Направление | Смысл | Можно сейчас |
|---|---|---|
| `DEFERRED` | Оставить `"status": "declared"` до закрытия F-04/C6 | Да, рекомендуется |
| `SCOPED_ONLY` | Минимальный scoped-token после GATE-5, без strict conformance | Нет, GATE-5 не пройден |
| `FULL_LEVEL3_TOKEN` | Token, используемый только после финального completion audit | Нет, audit не проведён |

Если выбирается второе или третье направление, пользователь должен явно указать
конкретную строку token. Нельзя считать, что scoped acceptance `0400cc6` уже
равносильна D6.

---

## 4. Ограничения на любой target status

При любом выборе должны сохраняться:

```text
ORACLE_NON_CLAIMS               : ровно 5 элементов, без расширения
10 global excluded claims       : без изменения
9 WP-6 spec-local excluded claims : byte-identical
2 live scope token              : без расширения
ID с "verified"                 : не добавлять
compiled IEEE-754 conformance   : не заявлять
verified_compiled_kernel        : не заявлять
 Stage 5 native conformance     : не заявлять без реальной attestation
```

D6 меняет governance-границу, а не технические доказательства. Он не может
превратить strict `PARTIAL`/`OPEN` для C3/C4/C5/C9/C10 в `CLOSED`.

---

## 5. prerequisites до применения D6

```text
1. Новое решение D1 от владельца на authenticated push
2. WP-7: реальные remote cross-platform proof-логи для pinned commit
3. F-04 / C6: CLOSED только по этим логам
4. GATE-5: отдельная запись после C5/C9/C6/F-04 closed
5. post-WP-8 commit: re-pin, если артефакты WP-8/D5/dry-run стали tracked
6. D6: явный target stage/status и новый freeze-tag
7. Синхронизация spec ↔ registry ↔ manifest ↔ docs
8. Completion audit по C1–C10
9. Только после положительного verdict — формулировка Level 3
```

F-05 уже закрыта решением D5 и не требует повторного independent review.
Однако D5 не снимает F-04 и не проходит GATE-5.

---

## 6. Процедура после принятия D6

Только после выполненных prerequisites:

```bash
cd /home/serg/WORK/intvalpy/proofs
/home/serg/.elan/toolchains/leanprover--lean4---v4.36.0/bin/lake build IntvalpyKernel

cd /home/serg/WORK/intvalpy
/tmp/opencode/intvalpy-venv/bin/python proofs/manage_theorem_manifest.py --check

cd /tmp/opencode
/tmp/opencode/intvalpy-venv/bin/python /home/serg/WORK/intvalpy/doc/generate_proof_specs.py --check
```

Затем, отдельным решением и отдельным коммитом:

```text
manifest status/stage   : записать явно выбранные значения
freeze-tag / fingerprint: пересчитать и зафиксировать
docs                    : regenerate из тех же источников
CURRENT_DESC.md         : добавить запись о D6
completion audit        : провести после D6, не до
```

---

## 7. Шаблон записи D6 в `CURRENT_DESC.md`

```text
D6 decision
date                :
decision            : ACCEPTED / DEFERRED
target stage        :
target status       :
old fingerprint     : 04da84aa22d365dc5fdd453f95180e606b604f86a9ed0c4ee19f751eb5fd5031
new fingerprint     :
old freeze-tag      :
new freeze-tag      :
claim scope delta   : none / explicit description
ORACLE_NON_CLAIMS   : 5, unchanged
global excluded     : 10, unchanged
WP-6 local excluded : 9, byte-identical
verified IDs added  : none
GATE-5 status       : PASSED / NOT PASSED
completion audit    : PENDING / PASS / FAIL
Level 3 wording     : NOT ALLOWED / ALLOWED after audit
```

---

## 8. Что не делать сейчас

```text
manifest --generate              : НЕ выполнять
manifest status/stage правки     : НЕ выполнять
freeze-tag / fingerprint правки  : НЕ выполнять
docs regeneration                : НЕ выполнять
commit / push                    : НЕ выполнять
Level 3 formulation              : НЕ использовать
считать D6 принятым              : НЕЛЬЗЯ
```

---

## 9. Рекомендация

На текущем снимке единственное совместимое с планом решение:

```text
D6: DEFERRED
Причина: F-04/C6 OPEN, GATE-5 NOT PASSED, completion audit не проведён.
```

После появления authenticated push и remote proof-логов нужно вернуться к этому
меморандуму, выбрать точный target `stage`/`status`, пересчитать freeze-tag и
только затем применять WP-9.

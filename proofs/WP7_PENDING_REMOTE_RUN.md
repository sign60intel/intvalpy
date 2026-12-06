# WP-7 PENDING REMOTE RUN — пакет для будущего authenticated push

Дата: 2026-11-30.
Файл untracked; push, коммит, переключение веток и изменение tracked-файлов не выполнялись.

## 0. Status addendum (2026-12-06, историю ниже не переписывает)

```text
D1 (personal remote) : EXECUTED (владелец пушит каждый slice в personal; origin/master не тронут)
Evidence on HEAD 5993b46 : proofs/WP-7_F04_C6_EVIDENCE_5993B46.md
  Tests 47608605471 : success
  Proof 47608605487 : success (ubuntu + windows + macos)
Live counts supersede §4: 65 proof-модулей (PROOF_MODULES — единственный источник),
  локальный cross-check 65 модулей: Ran 1632 tests OK (skipped=4)
F-04 / C6 strict : OPEN (закрытие — отдельным явным решением владельца)
```

## 1. Статус

```text
D1: DEFERRED_NO_OWNER_AUTH
F-04 / C6: OPEN
WP-7: PREPARED, NOT EXECUTED
GATE-5 strict: NOT PASSED
Level 3: NOT DECLARED
```

Причина: разрешения владельца на push нет. Authenticated push не выполняется,
remote cross-platform proof-логи отсутствуют. Локальный replay не является
evidence для F-04 и в этот пакет как доказательство не входит.

## 2. Что уже зафиксировано

```text
local HEAD        : b3912425299fe6c25deffaec19e913fd54c364b7
parent            : 501f0405609a278589bc82aed7d88c6a4c30f2b8
origin/master     : cb1f73fc7b3a5b46f19edd489afad4e3ea8f2151
unpushed commits  : 0400cc6, 501f040, b391242
D5                : ACCEPTED — F-05 закрыта волевым решением пользователя
```

`D5_F05_CLOSURE_RECORD.md` закрывает только F-05/WP-8. Он не закрывает F-04,
не проходит GATE-5 и не меняет manifest.

Важно: `GAP_LEVEL3_PLAN.md` требует финальный proof-run на коммите,
зафиксированном **после WP-8**. Текущий `b391242` — локальный evidence-anchor для
проверок; если потребуется отдельный commit с WP-8/D5 артефактами,
нужно новое явное решение о re-pin и повторе проверок на этом коммите.

## 3. Действия владельца при появлении разрешения

Только после отдельного разрешения владельца:

```bash
git remote -v
git fetch origin
git status --short --untracked-files=no
git diff --check
git rev-parse HEAD
git rev-parse origin/master

# Точная ветка/цель push выбирается владельцем; пример для master:
git push origin HEAD:master

git rev-parse HEAD
git rev-parse origin/master
```

Обязательно сохранить:

- точный commit hash, который ушёл на remote;
- URL запуска `.github/workflows/proof.yml` для этого commit;
- логи всех трёх ОС;
- время запуска и статус каждого job;
- подтверждение, что job не был `workflow_dispatch` без привязки к commit.

## 4. Что должен показать remote proof job

`.github/workflows/proof.yml` на pinned commit:

```text
matrix OS           : ubuntu-latest, windows-latest, macos-latest
fail-fast           : false
shell               : bash для всех step
уникальных модулей  : 45 = 19 WP-2 + 11 WP-3 + 6 WP-4/WP-6 + 9 WP-5
unittest invocation : ровно 1
manifest --check    : exit 0
docs --check        : exit 0
Lean                : pinned через lean-toolchain / elan
lake build          : IntvalpyKernel
native Stage 5      : только в Ubuntu-only tests.yml, не в proof.yml
```

Запрещённые признаки failing contract:

```text
continue-on-error:
  if:
pytest
второй python -m unittest
сборка Stage 5 .so в cross-platform proof job
```

Ожидаемые локальные счётчики, которые должны совпасть с remote:

```text
test_proof_ci_workflow_contract : Ran 14 tests … OK
45 модулей                      : Ran 1273 tests … OK (skipped=3)
skip-ы                          : только Stage 5 native-attestation без .so
```

## 5. Negative tests для audits после push

Минимальный набор мутаций, которые должны ловить контракт-тесты:

1. удалить модуль из `PROOF_MODULES` или workflow →
   `test_proof_modules_are_explicit` FAIL;
2. добавить второй `python -W ignore -m unittest` →
   `test_there_is_one_unittest_invocation` FAIL;
3. перенести `build_stage5_reference.sh` в `proof.yml` →
   `test_native_stage5_library_stays_in_the_ubuntu_job` FAIL;
4. заменить `status` на `verified` → `manage_theorem_manifest.py --check` FAIL;
5. добавить `verified` в `theorem_id` → validator reject.

## 6. Audit trail шаблон

```text
Remote proof-run evidence
date                    :
commit hash             :
remote / branch         :
workflow run URL        :
ubuntu-latest result    :
windows-latest result   :
macos-latest result     :
contract 14 tests       :
suite 1273 / skipped=3  :
manifest --check        :
docs --check            :
lake build IntvalpyKernel :
negative mutations      :
F-04 verdict            : CLOSED / STILL OPEN
GATE-5 verdict          : PASSED / STILL NOT PASSED
```

## 7. Ограничение

Пока нет authenticated push и реальных remote-логов:

- F-04/C6 остаётся OPEN;
- GATE-5 strict остаётся NOT PASSED;
- WP-9/D6 не применяется;
- manifest остаётся `"stage": "stage6"`, `"status": "declared"`;
- Level 3 не объявляется.

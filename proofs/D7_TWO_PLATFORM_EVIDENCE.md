# D7 — Two-platform proof evidence accepted until Level 4

Дата: 2026-12-01.

## 1. Решение владельца

Пользователь явно решил:

> macOS прошёл успешно, поэтому вплоть до финализации Level 4 верификацию
> Windows останавливаем, все утверждения принимаем на основе двух платформ
> Ubuntu и macOS.

Это отдельное решение **`D7`**. Оно меняет критерий приёмки для `F-04/C6`:
вместо «зелёный authenticated proof job на трёх ОС» до завершения Level 4
принимается **зелёный authenticated proof job на Ubuntu и macOS**.

`D7` — волевое решение владельца проекта, не результат независимого review
и не новое machine-checked доказательство.

## 2. Evidence, на котором принято D7

```text
SHA           : 2db62bd9f06f159739e0897cedfc0937bd5a6e09
remote        : https://github.com/sign60intel/intvalpy.git (личный fork)

Tests         : https://github.com/sign60intel/intvalpy/actions/runs/46552380834
                completed / success
                Ran 3176 tests — OK; ITF1788 — OK
                library-sha256 c4b4a2dddb9abd8fec158cfae37ee0f53e0fc6027832fbff2024ef7595bb5ba0

Proof         : https://github.com/sign60intel/intvalpy/actions/runs/46552385437
                completed / success
                ubuntu-latest : job 142318792115, success 01:19:19Z → 01:23:21Z
                macos-latest  : job 142318792414, success 01:19:20Z → 03:40:10Z
                в обоих job: theorem manifest is current,
                             Ran 1271 tests — OK (skipped=4),
                             Check generated proof specifications — success

Логи         : /tmp/opencode/tests_2db62bd.log
                /tmp/opencode/proof_ubuntu_2db62bd.log
                /tmp/opencode/proof_macos_2db62bd.log
```

Все логи скачаны через authenticated `gh api` и привязаны к конкретному
pushed SHA. Локальный replay техническим evidence не является.

## 3. Что именно закрывается

```text
F-04 / C6   : CLOSED_BY_D7
              (scoped two-platform acceptance, до финализации Level 4)
Windows     : DEFERRED UNTIL LEVEL 4 (proof verification остановлена)
GATE-5 scoped : PASSED (proofs/GATE5_SCOPED_RECORD.md)
GATE-5 strict : NOT PASSED
D6          : ACCEPTED отдельным решением (после D7/GATE-5)
C10 / D6    : CLOSED_BY_D6 (scoped/governance)
WP-9 / D6   : применён: stage6 / scoped_only
Level 3     : НЕ ОБЪЯВЛЕН
```

`CLOSED_BY_D7` означает: двухплатформенный authenticated proof-лог признаётся
достаточным для `F-04/C6` в рамках текущего scoped завершения. Это **не**
утверждение о трёх ОС и **не** утверждение о проверенности Windows.

## 4. Что D7 НЕ делает

- не является финальным completion audit;
- не меняет `proofs/theorem_manifest.json`; D6 принят отдельно после D7;
- не помечает ни один ID как `verified`;
- не добавляет и не расширяет allowed claims или non-claims;
- не меняет `library_sha256`, ADR или attested Stage 5 artifact;
- не объявляет Level 3;
- не отменяет Windows-сборку колёс в `build_wheels.yml`.

## 5. Порядок после D7

```text
1. GATE-5      — scoped record выполнен: proofs/GATE5_SCOPED_RECORD.md
2. WP-9 / D6   — применён: stage6 / scoped_only, proofs/D6_SCOPED_ONLY_RECORD.md
3. Completion audit — финальный verdict по C1–C10 (следующий шаг)
4. Только после этого — формулировка «Level 3 реализован machine-checked kernel…»
```

Manifest на момент D7 был `"stage6"/"declared"`; после шага 2 —
`"stage6"/"scoped_only"` без изменения proof-содержимого.

## 6. Возврат Windows

Windows возвращается на Level 4 по процедуре в
`proofs/WINDOWS_PROOF_DEFERRED.md`: пересборка proof-матрицы на трёх ОС и
получение зелёного Windows-лога. До этого Windows не считается проверенным.

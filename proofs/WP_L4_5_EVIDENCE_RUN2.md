# WP-L4-5 — evidence run 2 (3-OS green on narrowed imports)

Дата: 2026-12-02.
SHA: `322fc48` (WP-L4-5 slice 34: seed additions round 2).
Run: https://github.com/sign60intel/intvalpy/actions/runs/46776259919
Тип: техническая evidence-запись. Исходы — со слов владельца
(логи требуют sign-in; наблюдение зафиксировано здесь как reported fact).

## 1. Исходы по ОС

```text
ubuntu-latest  : GREEN (Proof tests passed)
macos-latest   : GREEN (Proof tests passed)
windows-latest : GREEN (Proof tests passed)
```

Все три джобы Proof job зелёные на финальном SHA. Windows-кеш-gap,
блокировавший run 1 (evidence run 1, `WP_L4_5_EVIDENCE_RUN1.md`),
обойдён сужением импортов (slices 32–34): замыкание 1959 модулей
вместо ~10 700, 0 пересечений с известными отсутствующими.

## 2. Что это закрывает

- DoD-пункт «authenticated cross-platform CI зелёный на финальном SHA» —
  ВЫПОЛНЕН (3 ОС, proof job, без `continue-on-error` для proof-шагов).
- Критерий A2 (3-ОС логи) — evidence настоящее; Ubuntu native-attestation —
  отдельным логом Stage 5 (см. Tests workflow / Stage 5 suites).
- `WINDOWS_PROOF_DEFERRED.md` (SUPERSEDED): возврат подтверждён зеленью —
  Windows проверен наравне с остальными настоящим run'ом.

## 3. Что это НЕ делает

- Evidence run 2 не меняет Lean/registry/toolchain/manifest/stage/status.
- Зелень CI ≠ объявление Level 4: требуется WP-L4-6 completion audit
  (критерии A1–A7) и явное отдельное решение.
- F-04/C6 остаются `CLOSED_BY_D7` (двухплатформенное основание);
  трёхплатформенный факт фиксируется здесь как evidence, не как пересмотр D7.

## 4. Дальше

WP-L4-6 completion audit по зафиксированным критериям A1–A7, затем явное
решение о Level 4 — отдельными шагами по указанию владельца.

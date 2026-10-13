# Security Audit

Дата: 2026-10-13  
Стенды: LIVE http://ckitest.ru + LOCAL pytest

## Findings

| ID | Severity | Finding | Status |
|----|----------|---------|--------|
| SEC-01 | Medium | Production `ALLOW_MOCK_MODE`/`FORCE_MOCK` включены — осознанно для витрины без credentials; риск — если UI врёт про «живые» данные | Mitigated UX (баннер + «Демо-пример») |
| SEC-02 | Low | HTTPS→HTTP redirect на ckitest.ru | Open (SpaceWeb SSL) |
| SEC-03 | Pass | Allow-list параметров: чужой ISIN → 400 LIVE | Verified |
| SEC-04 | Pass | Extra URL param → 400 LIVE | Verified |
| SEC-05 | Pass | SSRF unit tests (file://, metadata IP) | LOCAL pytest |
| SEC-06 | Pass | Rate limit unit test | LOCAL pytest |
| SEC-07 | Pass | Secrets masking | LOCAL pytest |
| SEC-08 | Pass | No public arbitrary proxy | Code review |
| SEC-09 | Info | CORS allow-origin includes ckitest.ru | OK for same-site |
| SEC-10 | Info | Analytics JSONL local file — no PII required | OK |

## Direct API bypass

Hidden scenarios cannot be invented: only registry IDs. Params validated against allow-list options.

## Credentials

Not in frontend. Not committed. FTP used only via env historically.

## Conclusion

No P0 credential leaks found. Main residual risk: honest labeling of mock on production stand + HTTPS.

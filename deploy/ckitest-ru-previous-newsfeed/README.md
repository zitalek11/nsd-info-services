# ckitest.ru — previous site backup (CKI Event Radar / news feed)

**Captured:** 2026-10-13  
**Purpose:** Recoverable archive before temporarily replacing the stand with NSD Info Services showcase.  
**Do not delete this directory** until the news feed is restored or explicitly retired.

## What was live

| Item | Value |
|------|--------|
| URL | `http://ckitest.ru/` (HTTPS → 302 → HTTP) |
| Alias / docs stand | `http://ckitest.ru.swtest.ru/` |
| Product | **ЦКИ Event Radar** (лента событий / «news feed») |
| Health | `GET /api/health` → `{"ok":true,"product":"CKI Event Radar"}` |
| UI assets (Sep 29 2026) | `/assets/index-DSVX4KPk.js`, `/assets/index-DbYhCB_N.css` |
| Server | nginx/1.31.3 in front; SpaceWeb shared hosting (CGI/WSGI/Passenger) behind |

## Backup layout

```
deploy/ckitest-ru-previous-newsfeed/
├── README.md                          ← this file
├── live-snapshot/                     ← downloaded from http://ckitest.ru
│   ├── index.html
│   ├── assets/…                       ← matching live hashes
│   ├── api-health.json
│   ├── api-sources-sample.json
│   ├── api-events-sample.json         ← truncated head (~12KB; live was ~2.1MB)
│   └── headers-*.txt
└── local-source-archive/
    ├── deploy-sweb/                   ← from cki-event-radar/deploy/sweb
    │   ├── .htaccess
    │   ├── radar.wsgi
    │   ├── passenger_wsgi.py
    │   ├── api.py
    │   └── cfacki.htaccess
    └── web-dist-if-present/           ← local dist; **byte-size match** to live JS
```

Source repo for full backend restore: `/Users/manager/Projects/CKI/cki-event-radar`  
(Python package under `src/`, config under `config/`, SQLite under `data/` on the host).

## How SpaceWeb deploy works (team pattern)

1. **FTP upload** to SpaceWeb (same pattern as `cki-proof/deploy/deploy-ftp.py`):
   - Host default seen in sibling project: `77.222.40.49` (also `ckitest.ru:21` accepts FTP)
   - Credentials via env only: `FTP_USER`, `FTP_PASS`, optional `FTP_HOST`, `FTP_REMOTE`
   - presentationcki example remote: `/presentationcki_online/public_html`
   - **ckitest remote path not recorded in repos** (likely `…/public_html` for that domain account)
2. **Static UI** in `public_html` (`index.html` + `assets/`).
3. **Python API** via SpaceWeb CGI/WSGI:
   - `.htaccess` rewrites `/api` → `radar.wsgi`
   - App root on host: `$RADAR_SWEB_HOME/radar` (placeholder `/home/z/HOSTING_USER/radar` in scripts — real login never committed)
   - `vendor/` + `src/` + `data/radar.sqlite` + `config/` live under that home tree

**No FTP/SSH passwords or hosting login were found** in CKI `.env` files, keychain, or shell env at backup time.

## Restore Event Radar later

### A. Frontend-only emergency restore (static shell)

Upload contents of `local-source-archive/web-dist-if-present/` (or `live-snapshot/` for the same asset hashes) into the domain `public_html`.  
API will only work if the Python/`radar` tree on the host was left intact.

### B. Full restore (recommended)

1. Obtain SpaceWeb FTP: `FTP_USER`, `FTP_PASS`, `FTP_REMOTE` (and confirm `RADAR_SWEB_HOME`).
2. From `cki-event-radar`:
   - rebuild UI: `cd web && npm ci && npm run build`
   - upload `web/dist/*` + `deploy/sweb/.htaccess` + `radar.wsgi` (and related) to `public_html`
   - ensure `$HOME/radar` still has `src/`, `vendor/`, `config/`, `data/`
3. Verify:
   - `http://ckitest.ru/` → title «ЦКИ Event Radar»
   - `http://ckitest.ru/api/health` → `product: CKI Event Radar`

### C. If server-side `radar/` was wiped

Redeploy from `cki-event-radar` per `deploy/sweb/*` (set real `RADAR_SWEB_HOME`), reinstall vendor deps on host, restore SQLite from any host backup if available. This archive does **not** contain the remote SQLite DB.

## After NSD showcase is removed

1. Restore Event Radar (above).
2. Keep this folder or delete only after restore is verified.
3. Update memory note: stand is news feed again.

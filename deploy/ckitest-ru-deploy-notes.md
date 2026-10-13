# Deploy NSD Info Services → ckitest.ru (SpaceWeb)

## Status (2026-10-13)

**Working.** FastAPI serves under `/api` via `mod_wsgi` + `a2wsgi` (Event Radar pattern).

Health: `GET http://ckitest.ru/api/health` → ok / Информационные сервисы НРД.

News-feed backup: [`ckitest-ru-previous-newsfeed/`](./ckitest-ru-previous-newsfeed/README.md). Remote `~/radar` not restored / not modified.

## Layout on host

| Piece | Where |
|-------|--------|
| FTP web root | `/public_html` — SPA, `.htaccess`, `nsd.wsgi` |
| Python app | `/home/z/<login>/nsd-info-services` (`backend/`, `vendor/`, `data/`) |
| Event Radar (untouched) | `/home/z/<login>/radar` |

## Credentials

Export only (do not commit):

```bash
export FTP_HOST=77.222.40.49
export FTP_USER=…
export FTP_PASS=…
export FTP_REMOTE=/public_html
export NSD_SWEB_HOME=/home/z/<login>
```

## Scripts

- `deploy/ckitest-ru/build-package.sh` + `deploy-ftp.py` — static package
- `deploy/ckitest-ru/deploy-host-tree.py` — backend/vendor + patched WSGI
- `deploy/ckitest-ru/sweb/` — templates (placeholder home path)

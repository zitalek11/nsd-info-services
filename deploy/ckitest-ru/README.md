# Deploy NSD info-services showcase → ckitest.ru (SpaceWeb)

## Status (2026-10-13)

**Live:** static SPA + FastAPI under `/api` via Apache `mod_wsgi` + `a2wsgi`.

- UI: http://ckitest.ru/
- Health: http://ckitest.ru/api/health → `status=ok`, `app=Информационные сервисы НРД`
- Demo: http://ckitest.ru/cki/financial-statements?demo=1

News-feed (Event Radar) backup (local only): [`../ckitest-ru-previous-newsfeed/`](../ckitest-ru-previous-newsfeed/). Remote `~/radar` left untouched.

## Architecture (same as Event Radar)

| Piece | Remote path |
|-------|-------------|
| Static SPA + `.htaccess` + `nsd.wsgi` | `/public_html` (FTP) |
| App + vendor wheels | `~/nsd-info-services/{backend,vendor,data}` → `/home/z/<login>/nsd-info-services` |
| Python | Apache `mod_wsgi` 4.9.4 / Python 3.11 |

`.htaccess` routes `/api` → `nsd.wsgi`. WSGI sets `FORCE_MOCK=true` for the showcase when upstream demo credentials are absent.

## Deploy

Credentials via env only (do not commit):

```bash
export FTP_HOST=77.222.40.49
export FTP_USER='…'
export FTP_PASS='…'
export FTP_REMOTE='/public_html'
export NSD_SWEB_HOME="/home/z/$FTP_USER"   # filesystem path Apache sees

cd /Users/manager/Projects/CKI/nsd-info-services

# 1) frontend package (optional if only API changed)
./deploy/ckitest-ru/build-package.sh
python3 deploy/ckitest-ru/deploy-ftp.py

# 2) backend + manylinux vendor + patched WSGI
pip install --target deploy/ckitest-ru/host-tree/nsd-info-services/vendor \
  --platform manylinux2014_x86_64 --implementation cp --python-version 311 --only-binary=:all: \
  -r deploy/ckitest-ru/sweb/requirements-sweb.txt
rsync -a --delete --exclude '__pycache__' --exclude 'tests' \
  backend/app deploy/ckitest-ru/host-tree/nsd-info-services/backend/
mkdir -p deploy/ckitest-ru/host-tree/nsd-info-services/data
touch deploy/ckitest-ru/host-tree/nsd-info-services/data/analytics.jsonl
python3 deploy/ckitest-ru/deploy-host-tree.py
# Prefer tarball+CGI extract for large vendor trees (see agent notes); script uploads file-by-file.
```

Repo stubs in `sweb/` keep placeholder `HOSTING_USER`. `deploy-host-tree.py` patches the live home path at upload time (same approach as Event Radar’s live `radar.wsgi`).

## Restore news feed

See [`../ckitest-ru-previous-newsfeed/README.md`](../ckitest-ru-previous-newsfeed/README.md). Do not overwrite `~/radar`.

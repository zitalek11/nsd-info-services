#!/usr/bin/env bash
# Assemble public_html package for SpaceWeb FTP upload.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PKG="$(cd "$(dirname "$0")" && pwd)/package"
DIST="$ROOT/frontend/dist"

if [[ ! -f "$DIST/index.html" ]]; then
  echo "Building frontend…"
  (cd "$ROOT/frontend" && npm install && npm run build)
fi

rm -rf "$PKG"
mkdir -p "$PKG"
cp -R "$DIST"/. "$PKG"/
cp "$(dirname "$0")/sweb/.htaccess" "$PKG/.htaccess"
cp "$(dirname "$0")/sweb/nsd.wsgi" "$PKG/nsd.wsgi"
cp "$(dirname "$0")/sweb/passenger_wsgi.py" "$PKG/passenger_wsgi.py"

cat > "$PKG/DEPLOY-NOTE.txt" <<'EOF'
Static + WSGI stubs for ckitest.ru.
Also upload backend + vendor wheels to ~/nsd-info-services on the host
(see deploy/ckitest-ru/README.md). Set NSD_SWEB_HOME to the real home path.
EOF

echo "Package ready: $PKG"
find "$PKG" -type f | wc -l

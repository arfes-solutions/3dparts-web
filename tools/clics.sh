#!/usr/bin/env bash
# Resumen de clics de la web (Pedir, Wallapop, correo, pedidos enviados...).
# Uso: CLOUDFLARE_ACCOUNT_ID=... tools/clics.sh [días]   (por defecto 7)
# Necesita un token de Cloudflare con permiso de lectura de Account Analytics
# (en la sesión de Claude lo pone el proxy; fuera, exporta CLOUDFLARE_API_TOKEN).
set -euo pipefail
DIAS="${1:-7}"
: "${CLOUDFLARE_ACCOUNT_ID:?Falta CLOUDFLARE_ACCOUNT_ID}"
URL="https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/analytics_engine/sql"
AUTH=()
[ -n "${CLOUDFLARE_API_TOKEN:-}" ] && AUTH=(-H "Authorization: Bearer $CLOUDFLARE_API_TOKEN")
sql() { curl -s "${AUTH[@]}" "$URL" --data-binary "$1 FORMAT TabSeparated"; }

echo "== Clics de los últimos $DIAS días, por botón =="
sql "SELECT blob1 AS evento, SUM(_sample_interval) AS clics FROM clics_3dparts
     WHERE timestamp > NOW() - INTERVAL '$DIAS' DAY GROUP BY evento ORDER BY clics DESC"
echo
echo "== Detalle (botón · qué · página · país) =="
sql "SELECT blob1, blob2, blob3, blob4, SUM(_sample_interval) AS clics FROM clics_3dparts
     WHERE timestamp > NOW() - INTERVAL '$DIAS' DAY GROUP BY blob1, blob2, blob3, blob4 ORDER BY clics DESC LIMIT 40"

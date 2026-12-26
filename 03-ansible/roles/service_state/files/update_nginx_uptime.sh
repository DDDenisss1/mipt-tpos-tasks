#!/bin/sh
set -eu

STATE_FILE=${1:-/opt/service_state.json}
PID_FILE=${2:-/run/nginx.pid}

[ -f "$STATE_FILE" ] || exit 1
[ -f "$PID_FILE" ] || exit 1

NGINX_PID=$(cat "$PID_FILE")
case "$NGINX_PID" in
    ''|*[!0-9]*) exit 1 ;;
esac
[ "$NGINX_PID" -gt 1 ] || exit 1
[ "$(ps -o comm= -p "$NGINX_PID" | tr -d ' ')" = nginx ] || exit 1
ELAPSED=$(ps -o etimes= -p "$NGINX_PID" | tr -d ' ')
case "$ELAPSED" in
    ''|*[!0-9]*) exit 1 ;;
esac
MINUTES=$((ELAPSED / 60))

# Временный файл размещаем рядом с JSON для атомарной замены.
TMP_FILE=$(mktemp "$(dirname "$STATE_FILE")/.service_state.XXXXXX")
trap 'rm -f "$TMP_FILE"' EXIT

jq -e --argjson uptime "$MINUTES" \
  '.uptime = $uptime' \
  "$STATE_FILE" > "$TMP_FILE"

chmod 0644 "$TMP_FILE"
mv -f "$TMP_FILE" "$STATE_FILE"

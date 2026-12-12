#!/usr/bin/env bash
# deploy-onyx.sh — задеплоїти Agent Ledger на testnet Gno.land (Onyx, onyx-1).
#
# Використання:
#   bash deploy-onyx.sh            # чекати фандинг до 30 хв, потім деплой
#   bash deploy-onyx.sh --check    # лише показати адресу й баланс
#   bash deploy-onyx.sh --wait 900 # чекати 15 хв
set -uo pipefail
export HOME="${HOME:-/home/ec2-user}"
GNOBIN="$HOME/bin"
KEY="${GNO_KEY:-gno-onyx}"
RPC="${GNO_RPC:-https://rpc.onyx.testnets.gno.land:443}"
CHAIN_ID="${GNO_CHAIN_ID:-onyx-1}"
PKGPATH="gno.land/r/g1rvwdktyrphxffv9mfw20uu3xwzz039kyvytvtv/agentledger"
PKGDIR="$(cd "$(dirname "$0")" && pwd)/r/dima/agentledger"
PASSFILE="$HOME/.hermes/state/gno-onyx.pass"
WAIT=1800
CHECK_ONLY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --check) CHECK_ONLY=1; shift ;;
    --wait) WAIT="$2"; shift 2 ;;
    *) echo "unknown arg: $1"; exit 2 ;;
  esac
done

ADDR=$("$GNOBIN/gnokey" list 2>/dev/null | awk -v k="$KEY" '$0 ~ k {for(i=1;i<=NF;i++) if($i ~ /^g1/) {gsub(/,$/,"",$i); print $i}}')
[ -z "$ADDR" ] && { echo "❌ ключ $KEY не знайдено (gnokey add $KEY)"; exit 1; }

balance() {
  # Відповідь ноди: {"BaseAccount":{...,"coins":"300000000ugnot",...}} — гроші лежать
  # у рядку coins, а не окремим полем "ugnot". Парсимо саме цей рядок.
  "$GNOBIN/gnokey" query auth/accounts/"$ADDR" -remote "$RPC" 2>/dev/null \
    | grep -o '"coins": *"[0-9]*ugnot"' | head -1 | tr -dc '0-9'
}

echo "адреса : $ADDR"
echo "faucet : https://faucet.gno.land  (встав цю адресу)"
B=$(balance); B=${B:-0}
echo "баланс : ${B} ugnot"

if [ "${CHECK_ONLY:-0}" = "1" ]; then
  [ "$B" -gt 0 ] && echo "✅ акаунт профінансований — можна деплоїти" || echo "⏳ ще без токенів"
  exit 0
fi

if [ "$B" -eq 0 ]; then
  echo "⏳ чекаю фандинг (до $((WAIT/60)) хв)…"
  spent=0
  while [ "$spent" -lt "$WAIT" ]; do
    sleep 30; spent=$((spent+30))
    B=$(balance); B=${B:-0}
    if [ "$B" -gt 0 ]; then echo "✅ отримано ${B} ugnot"; break; fi
  done
fi
[ "${B:-0}" -eq 0 ] && { echo "❌ токенів не надійшло — відкрий faucet і повтори"; exit 1; }

[ -f "$PASSFILE" ] || { echo "❌ немає $PASSFILE (пароль ключа)"; exit 1; }
cd "$PKGDIR" || exit 1
echo "=== addpkg"
printf '%s\n' "$(cat "$PASSFILE")" | "$GNOBIN/gnokey" maketx addpkg \
  -insecure-password-stdin \
  -pkgpath "$PKGPATH" -pkgdir . \
  -gas-wanted 30000000 -gas-fee 2000000ugnot \
  -broadcast -chainid "$CHAIN_ID" -remote "$RPC" "$KEY" 2>&1 | tail -8

echo "=== перевірка через qrender"
sleep 3
"$GNOBIN/gnokey" query vm/qrender -remote "$RPC" -data "$PKGPATH:" 2>&1 | head -20
echo
echo "лінк для сабміту: https://gno.land/${PKGPATH#gno.land/}"

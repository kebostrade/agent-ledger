#!/usr/bin/env bash
# Deploy Agent Ledger to Gno.land MAINNET (gnoland-1) — required by Gnome Tavern since 11 Dec.
# Usage: ./deploy-mainnet.sh --check | --init | --deploy
set -uo pipefail
export HOME=/home/ec2-user
PKGDIR="$HOME/money/gno-agent-ledger/r/dima/agentledger"
GNOKEY="$HOME/bin/gnokey-rc"          # built from the chain's own release (v1.8.1-rc.1)
RPC="https://rpc.gno.land"
CHAIN="gnoland-1"
KEY="gno-mainnet"
PASSFILE="$HOME/.hermes/state/gno-mainnet.pass"
MNEMFILE="$HOME/.hermes/state/gno-mainnet.mnemonic"
STORAGE_PRICE=100                      # ugnot per byte on gno.land

rpc_ok() { curl -s -m 12 -o /dev/null -w '%{http_code}' "$RPC/status"; }

case "${1:---check}" in
--check)
  echo "mainnet RPC: HTTP $(rpc_ok)"
  bytes=$(cat "$PKGDIR"/agentledger.gno "$PKGDIR"/gnomod.toml 2>/dev/null | wc -c)
  dep=$(( bytes * STORAGE_PRICE ))
  echo "package size: $bytes bytes → storage deposit $dep ugnot (= $(awk -v d="$dep" 'BEGIN{printf "%.6f", d/1e9}') GNOT)"
  echo "gas (measured on testnet): ~9.35M at 1ugnot/1000gas = 9350 ugnot"
  price=$(curl -s -m 15 'https://api.coingecko.com/api/v3/simple/price?ids=gno-land&vs_currencies=usd' | sed -E 's/.*"usd":([0-9.]+).*/\1/')
  echo "GNOT ≈ \$$price → whole deploy ≈ \$$(awk -v d="$dep" -v p="$price" 'BEGIN{printf "%.4f", (d+20000)/1e9*p}')"
  if [ -f "$PASSFILE" ]; then
    addr=$("$GNOKEY" list 2>/dev/null | grep "$KEY" | grep -o 'addr: g1[a-z0-9]*' | head -1 | cut -d' ' -f2)
    echo "key: $addr"
    echo "balance on mainnet: $("$GNOKEY" query auth/accounts/"$addr" -remote "$RPC" 2>/dev/null | grep -o '"coins": "[^"]*"' || echo 'no account yet')"
  else
    echo "key: none yet — run $0 --init, then fund the printed address with ~1 GNOT"
  fi
  ;;
--init)
  [ -f "$PASSFILE" ] && { echo "key already exists"; exit 0; }
  head -c 18 /dev/urandom | base64 | tr -d '/+=' > "$PASSFILE"; chmod 600 "$PASSFILE"
  printf '\n' | "$GNOKEY" add "$KEY" --insecure-password-stdin 2>&1 | tee "$MNEMFILE" | grep -E 'Address|g1'
  chmod 600 "$MNEMFILE"
  echo "passphrase → $PASSFILE, mnemonic → $MNEMFILE (both 600). Fund the address with ≥1 GNOT (Kraken GNOT/USD)."
  ;;
--deploy)
  [ -f "$PASSFILE" ] || { echo "no key; run $0 --init"; exit 1; }
  addr=$("$GNOKEY" list 2>/dev/null | grep "$KEY" | grep -o 'addr: g1[a-z0-9]*' | cut -d' ' -f2)
  echo "deploying as $addr"
  printf '%s\n' "$(cat "$PASSFILE")" | "$GNOKEY" maketx addpkg -insecure-password-stdin \
    -pkgpath "gno.land/r/$addr/agentledger" -pkgdir "$PKGDIR" \
    -max-deposit 200000000ugnot -gas-fee 2000000ugnot -gas-wanted 30000000 \
    -broadcast -chainid "$CHAIN" -remote "$RPC" "$KEY" 2>&1 | tail -12
  echo "--- status (mainnet parks packages until an approver enables them):"
  curl -s -m 20 "$RPC/abci_query?path=%22vm/qpkgmeta_json%22&data=0x$(printf "gno.land/r/$addr/agentledger" | xxd -p | tr -d '\n')" | head -c 400; echo
  ;;
*) echo "usage: $0 --check|--init|--deploy"; exit 2 ;;
esac

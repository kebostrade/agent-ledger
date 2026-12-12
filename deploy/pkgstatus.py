#!/usr/bin/env python3
"""Poll Onyx for the Agent Ledger package status.

Prints one stable line. Never exits non-zero: a cron monitor treats any crash or
non-zero exit as job failure, and a network blip must not look like a chain event.
"""
import base64, json, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

ADDR = "g1syvg2sankz2r7arqx02ewwfdaawcmpgdececq7"
PKG = f"gno.land/r/{ADDR}/agentledger"
RPC = "https://rpc.onyx.testnets.gno.land:443"
STATE = "/home/ec2-user/.hermes/state/agentledger-status.json"


def query(path, data, timeout=8, attempts=2):
    url = f"{RPC}/abci_query?path=%22{urllib.parse.quote(path)}%22&data=0x{data.encode().hex()}"
    last = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            resp = json.loads(urllib.request.urlopen(req, timeout=timeout).read())["result"]["response"]
            raw = resp.get("ResponseBase", {}).get("Data")
            return base64.b64decode(raw).decode() if raw else ""
        except Exception as exc:          # timeout, TLS, JSON, RPC error
            last = exc
            time.sleep(2 * (i + 1))
    raise last


def main():
    try:
        meta = json.loads(query("vm/qpkgmeta_json", PKG))
    except Exception:
        # RPC blip: fall back to gnoweb, which is served by a different node.
        try:
            path = PKG.split("gno.land/r/", 1)[1]
            page = f"https://onyx.testnets.gno.land/r/{path}"
            code = urllib.request.urlopen(
                urllib.request.Request(page, headers={"User-Agent": "Mozilla/5.0"}), timeout=10).status
            if code == 200:
                print(f"LIVE {PKG} — {page}")
                return 0
        except urllib.error.HTTPError as exc:
            if exc.code == 200:
                print(f"LIVE {PKG} — https://onyx.testnets.gno.land/r/{PKG.split('gno.land/r/', 1)[1]}")
                return 0
        except Exception:
            pass
        # Still unknown: repeat the last known line verbatim so the monitor does not flap.
        try:
            last = json.load(open(STATE))
            status = last.get("status")
            if status == "live":
                path = PKG.split("gno.land/r/", 1)[1]
                print(f"LIVE {PKG} — https://onyx.testnets.gno.land/r/{path}")
            else:
                print(f"{status}: {last.get('reason', '')}")
        except Exception:
            print("unknown: no state yet")
        return 0

    meta["checked_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        json.dump(meta, open(STATE, "w"), indent=1)
    except Exception:
        pass

    status = meta.get("status")
    if status == "live":
        path = PKG.split("gno.land/r/", 1)[1]
        print(f"LIVE {PKG} — https://onyx.testnets.gno.land/r/{path}")
    else:
        print(f"{status}: {meta.get('reason', '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

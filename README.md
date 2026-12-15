# Agent Ledger

An on-chain policy gate and audit trail for AI agents, written as a Gno realm.

**The problem it addresses:** an agent that can move money, call APIs or approve invoices must not
be its own judge. Most "agent guardrails" today are a Python function inside the agent's own
process — the same process that can be prompted, patched or crashed. This realm moves the decision
somewhere the agent cannot edit: the chain. The agent asks first, the realm answers, and the answer
is written down in public.

## How it works

```
AI agent ──Request(action, payloadHash)──► realm
                                            ├─ no policy?        deny (and record it)
                                            ├─ action not in whitelist? deny (record reason)
                                            ├─ epoch budget spent?      deny (record reason)
                                            └─ otherwise                allow (record it)
                                                        │
                                              gnoweb / Render("")
                                              public audit trail
```

- **Deny by default.** An agent with no policy configured can do nothing. The safe state is not
  "allow until configured", it is "nothing until configured".
- **Two gates, not one:** a per-agent whitelist of action kinds and a per-epoch budget
  (`maxPerEpoch` actions per `epochBlocks` blocks).
- **Denials are records, not exceptions.** A refusal is the interesting event in an audit, so it
  lands in the same trail as an approval, with a reason and a block height.
- **Ownership is sticky:** the address that configured an agent's policy is the only one that can
  change it afterwards.

## Verified — not "should work"

Tests (`gno test -v .`, real output):

```
=== RUN   TestNoPolicyDenies
--- PASS: TestNoPolicyDenies (0.01s)
=== RUN   TestWhitelistAndBudget
--- PASS: TestWhitelistAndBudget (0.01s)
=== RUN   TestOnlyOwnerCanChangePolicy
--- PASS: TestOnlyOwnerCanChangePolicy (0.00s)
ok      .       1.75s
```

End-to-end on a local `gnodev` chain: `SetPolicy` → `Request` allowed → `Request` denied →
`Render` shows both, with reasons and block heights:

| seq | agent | action | verdict | reason | block |
| --- | --- | --- | --- | --- | --- |
| 2 | g1jg8m...sqf5 | delete_all | denied | action not in whitelist | 7 |
| 1 | g1jg8m...sqf5 | swap | allowed | ok | 5 |

Real transaction hashes from that run: `LLw2U1NHe32Ce051jctvzo74Rdm/HT9Yt9cL84Sq/5I=`,
`xtCof4miufWcnVW+J8C9ji8IBPUz603Tt3tv5UEehik=`, `RrpgZXR30YWfaTohEPUqji0z/V0pVGIKui6lH0X7ofk=`.

## Try it locally

Requires `gnodev`, `gnokey`, `gno` (v1.8.1 release binaries or built from `gnolang/gno`) and a
checkout of the Gno sources for the stdlibs (`-root`).

```bash
export GNOROOT=/path/to/gno-src
gnodev local -root "$GNOROOT" -no-web -paths gno.land/r/g1rvwdktyrphxffv9mfw20uu3xwzz039kyvytvtv/agentledger ./r/dima/agentledger
gno test -v .                       # in r/dima/agentledger
```

## Deploy to testnet (Onyx, chain-id `onyx-1`)

```bash
# 1. key (use your own, and keep the mnemonic off this host)
gnokey add mykey

# 2. fund it from the testnet faucet, then confirm the balance
gnokey query auth/accounts/<your-address> -remote https://rpc.onyx.testnets.gno.land:443

# 3. deploy the realm
cd r/dima/agentledger
gnokey maketx addpkg \
  -pkgpath gno.land/r/g1rvwdktyrphxffv9mfw20uu3xwzz039kyvytvtv/agentledger -pkgdir . \
  -gas-wanted 20000000 -gas-fee 1000000ugnot \
  -broadcast -chainid onyx-1 -remote https://rpc.onyx.testnets.gno.land:443 mykey
```

The deployment link the hackathon asks for is
`https://gno.land/r/g1rvwdktyrphxffv9mfw20uu3xwzz039kyvytvtv/agentledger` (Onyx gnoweb) once step 3 lands.

## Namespace

The realm is deployed under the address's **pseudo-anonymous namespace**
(`gno.land/r/<address>/…`), which every account owns by default — no name
registration needed. That is why the path contains the deployer address rather
than a pretty name.

## Live on Onyx testnet (deployed & exercised 15 Dec 2026, 19:55 UTC)

Realm: https://onyx.testnets.gno.land/r/g1syvg2sankz2r7arqx02ewwfdaawcmpgdececq7/agentledger

On-chain audit trail (4 entries, blocks 1884778–1884781):

| seq | action | verdict | reason | block | tx |
|---|---|---|---|---|---|
| 1 | transfer | allowed | ok | 1884778 | /4BCrhn1PqUPn9WpKz8QqjATq/LOJqUgHYttsIQ9IjU= |
| 2 | transfer | allowed | ok | 1884779 | cee/QVi4A8Yxsx9ES8k9M1L8d5PIEjUNF8Dmiqu5+n8= |
| 3 | transfer | denied | epoch budget exhausted | 1884780 | NHoBYDpA5f4P6j0CZvlW8KqEIGlBZD2gkwqrtJr0LaU= |
| 4 | delete_all | denied | action not in whitelist | 1884781 | QsWdFvJcKS5QbVj7dJfOzNKB5/VXTpAC3ngGn+zFqFQ= |

Policy: 2 actions (transfer, query), 2 allowed per 100-block epoch. tx `qd7Ox1QGGua17vhYMDf/Ps92tqOccdSCyF1HfQiDWak=` (block 1884777).
Calls were sent from the agent key `g1syvg...ecq7` with `gnokey maketx call` (same key gnomcp uses).

## What is still missing for the Gnome Tavern submission

- [x] deploy to Onyx, capture the live link
- [x] live run from the agent key on Onyx: allowed / allowed / denied-budget / denied-whitelist (table above)
- [ ] 3-minute demo video (three actions, one of them blocked by policy) — 61s and 116s cuts exist in `video/`; final 3-min version optional
- [ ] submission text on DoraHacks
- [ ] optional: mainnet deploy (needs ≥1 GNOT on key `g1gajgrpyz3pjtapdr2jy4zxpdjygafuf54yakek`)

Deadline: **2026-12-18 01:00 UTC**.

## License

MIT

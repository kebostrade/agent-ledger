# Deploy status — 2026-12-12 (Onyx testnet)

## Done and verified locally
- realm `agentledger.gno` + 3 tests; `gno test -v` passes on **the chain's own release**
  (`v1.8.1-rc.1`, GNOROOT=~/gno-rc): TestNoPolicyDenies, TestWhitelistAndBudget, TestOnlyOwnerCanChangePolicy
- end-to-end on a local `gnodev` chain: SetPolicy → Request(allowed) → Request(denied) → Render shows both
  (tx hashes in README)

## Submitted to testnet (parked by the network, not by us)
- tool: `gnomcp` 0.13.1 (official MCP server), agent key `g1syvg2sankz2r7arqx02ewwfdaawcmpgdececq7`,
  funded automatically from the testnet faucet (50 GNOT, tx `a35823b8…`)
- addpkg tx: `0e5afb41888296fd8c1fabaf4317d2de6a49ed9daab610e7de2ecf8107bca8d4`
  at height 1812596, gas used 9 347 702
- chain answer: **PARKED — waiting for a package approver to enable it** (onyx runs an inert
  code-submission policy; every `addpkg` lands disabled until an approver enables it)

## Why earlier attempts looked like "deployment does not work"
Every package deployed with `gnokey maketx addpkg` (both the `dima` namespace attempt and the
address-namespace attempts, including a 10-line `counter` control) was accepted, committed, and then
invisible to gnoweb (`404`) and to `vm/qrender`/`vm/qfile` ("not available" — that also answers for
`gno.land/r/gnoland/home`, so those RPC queries are pruned for everyone). The control package proves
the fault was never our code: the network accepts deploys and parks them.

## Next step to go live
1. If the approver (gpao) enables within ~10 min of the deploy → `https://onyx.testnets.gno.land/r/g1syvg2sankz2r7arqx02ewwfdaawcmpgdececq7/agentledger` starts rendering.
2. If it is still parked, ask in the Gno.land Discord/Gnome Tavern channel for approval of that tx hash
   (organizers approve submissions), or deploy again once approved — same path, same key.
3. Meanwhile the submission can ship with: public repo + tests + the local-chain demo video + this tx
   as the deployment receipt.

# Gnome Tavern submission — copy-paste package

**Deadline:** 2026-12-18 01:00 UTC (18.12, 03:00 Kyiv)
**Event:** Gnome Tavern (Gno.land hackathon, DoraHacks) — prize pool $40,000 in GNOT ($10,000 upfront: $2,000 / $1,000 / 14 × $500 + retention)
**Category:** Tool (AI agents on gnomcp)

## Links (all HTTP 200, checked 15 Dec 2026)
- Live realm (Onyx testnet): https://onyx.testnets.gno.land/r/g1syvg2sankz2r7arqx02ewwfdaawcmpgdececq7/agentledger
- Public repo: https://github.com/kebostrade/agent-ledger
- Demo video (116 s, EN narration + subtitles): https://raw.githubusercontent.com/kebostrade/agent-ledger/master/video/agent-ledger-story-en.mp4
- Short cut (61 s): https://raw.githubusercontent.com/kebostrade/agent-ledger/master/video/agent-ledger-demo-en.mp4
- Local chain run log: repo `demo-run.log`

## Short description (paste into DoraHacks)
Agent Ledger — an on-chain policy gate and public audit trail for AI agents, written as a Gno realm.

An agent that can move money, call APIs or approve invoices must not be its own judge. The realm answers first and writes the verdict down: deny by default, per-agent action whitelist, per-epoch budget. Denials are records, not exceptions — every allowed and denied request is a line in a public audit trail rendered in gnoweb.

Live on Onyx testnet (link above): SetPolicy, then 4 requests — transfer allowed, transfer allowed, transfer denied by epoch budget, delete_all denied by whitelist (blocks 1884778–1884781). 3 unit tests pass on the chain's own release (v1.8.1-rc.1): TestNoPolicyDenies, TestWhitelistAndBudget, TestOnlyOwnerCanChangePolicy.

## What's already done
- [x] realm + 3 tests (`gno test -v` on v1.8.1-rc.1, GNOROOT=~/gno-rc)
- [x] deployed to Onyx testnet; approvers enabled it; gnoweb renders the audit trail
- [x] live on-chain run: 5 txs (SetPolicy + 4 requests) — see README table
- [x] public repo with README and run log
- [x] demo video (116 s EN story cut; 61 s EN cut)

## What Dima must do (DoraHacks requires login)
1. Open the hackathon page on DoraHacks → Submit project
2. Name: **Agent Ledger** (must NOT start with "Gno" — disqualification rule)
3. Paste description above, add the links
4. Video: upload or paste the URL if the form asks
5. Deadline check: 18.12 03:00 Kyiv (01:00 UTC)

## Optional: mainnet
`./deploy-mainnet.sh --check` → key g1gajgrpyz3pjtapdr2jy4zxpdjygafuf54yakek has 0 balance; needs ≥1 GNOT (whole deploy ≈ 0.00055 GNOT). Only needed for retention multiplier, not for the upfront prize.

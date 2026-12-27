# KinFork

Build and query two ancestry paths from fictional narrative evidence on GenLayer.

[Contract](https://explorer-studio.genlayer.com/address/0xB158bD1896DA6121c523c8E16908d90B89E01215) · [Deployment](https://explorer-studio.genlayer.com/transactions/0x6cd5b1fecb9e939258b1b2031a3c91e020764ab085efebcad10d72d970a303bd) · [Receipts](evidence.json)

## Two lines, one common ancestor

An archive editor has selected two fictional characters. An ambiguous family reference can change both the nearest common ancestor and the degree of kinship. The editor supplies evidence but cannot insert a link by assertion alone. Validators independently resolve direction and certainty. Only PARENT with ASSERTED extends the selected lineage. A step-parent, rumor or reversed relationship leaves the graph unchanged and appends a reason to history.

Start with `start_tree(a,b)`. The same signer calls `attach(id,version,child,parent,excerpt)`. Version is the current history length, including rejected interpretations. Use unique names up to 40 characters and excerpts up to 320. Names are trimmed and lowercased. The 32-entry limit bounds traversal and history. Only an endpoint or an existing branch tip can gain a parent. Overwrites and cycles revert.

In record 1 a stepmother reference fails the biological link test. Later excerpts connect Rae through Ana and Kit through Tim to Bo. Read `result.steps` for the distances to the first shared ancestor. A zero distance gives LINEAL. Two ones give SIBLINGS. Exactly one distance of one, with the other larger, gives AVUNCULAR. Otherwise cousin degree is the shorter distance minus one and removal is their absolute difference. Disjoint paths remain UNLINKED.

This is an interpretive index over one selected path per character. It cannot authenticate documents, distinguish namesakes, represent all family structures or establish real-world kinship. Keep real personal information off-chain.

## Run and verify

Use Python 3.12 and Node 24. From the repository root run

```sh
python -m unittest -v
npm ci --ignore-scripts
npm run verify
```

Offline tests replace the host with synthetic ballots. The network verifier independently reads Stable Studionet (61999), compares deployed bytes and source digest, decodes calls, checks signer addresses and successful votes, then compares the latest finalized state for each example. See [source](contract.py) and [call sequence](examples.json). Read `size()` for the count and `inspect(id)` for JSON, starting at 1. Missing records return an empty string.

**Evidence:** 7 successful transactions including deployment. 1 unsuccessful attempts are grouped separately.

For an independent deployment run `npm run exercise` in a fresh checkout. It creates ephemeral accounts, uses the test faucet and writes an ignored run.json. Use an isolated deployment while replaying the numbered calls. The script retries a finalized unsuccessful write at most twice and stops on unresolved failures. Exact outcomes may differ across runs.

Every semantic write uses GenLayer multi-validator execution. A malformed response gets one additional model attempt. The verifier reruns the observation and compares normalized facts in fixed order. No single server labels the inputs. Without this step a trusted interpreter must supply the facts driving the transition. Strict agreement can reduce availability. Untrusted text can still confuse models and multiple validators can share a bias. All inputs and history are public.

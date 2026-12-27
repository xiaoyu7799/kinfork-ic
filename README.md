# KinFork

Build and query two ancestry paths from fictional narrative evidence on GenLayer.

[Contract](https://explorer-studio.genlayer.com/address/0x70BBC29AfaC3602770C9A213d64b3939de1EAa43) · [Deployment](https://explorer-studio.genlayer.com/transactions/0x96585e730bdc25ba05fde06abfc498ff4767aa43eb1b2d41a16ee86c25248c1e) · [Receipts](evidence.json)

## A contested family tree

Two readers tracing fictional characters can disagree about whether a narrator contradicted a parent claim or merely mentioned a step-parent. A tree editor cannot activate the link alone. Other addresses can corroborate a claim, challenge it, and resolve it using an explicit correction. A consumer can query a versioned kinship certificate without appointing the editor to decide a dispute.

### Try the three-address example

Read the snapshots for tree 2 in [evidence.json](evidence.json). The example uses distinct test keys controlled by one runner. They demonstrate address separation only.

| Version | Evidence | Effect |
| --- | --- | --- |
| 0 | Kit and Bo are named as endpoints | No connection |
| 1 | The editor submits a parent claim | Pending |
| 2 | Another reader explicitly denies the pending claim | The certificate freezes before activation |
| 3 | A new reader supplies a correction disambiguating the two children | The corrected edge activates and the certificate reads LINEAL |

Tree 1 separately shows a pending claim. It remains open to contributors. The first run stopped at a network rate limit. The bundled replay uses two separate opener accounts.

The negative resolution path is covered in the offline tests. An explicit correction that excludes the proposed parent permanently revokes that claim. A mere repetition cannot decide the dispute.

### Calls and invariants

- `start_tree(a, b)` creates a tree with distinct endpoints. Use stable, unique fictional names up to 40 characters. Names are trimmed and lowercased.
- `submit(id, version, child, parent, source, excerpt)` uses the current tree version. Each accepted contribution increments it once. A citation label is at most 64 characters and a quote at most 360. Per claim, contributor addresses, normalized labels and normalized excerpts must all be distinct.
- Only the opener may propose edges, starting at either endpoint or an existing confirmed parent. Each child reserves one parent. Reserving a link checks for cycles across all claims, including pending and revoked ones. A tree has at most 12 claims. Challenges may target a pending or confirmed link. New proposals stop while any dispute is open.
- `certificate(id)` returns JSON with the endpoints, version and computed relationship. It reverts while any dispute is open or the endpoints are disconnected. Re-read before relying on a certificate. A previously downloaded result may have been superseded. The graph in `inspect` is diagnostic during a freeze.

### What validators compare

Independent readers classify the direction and certainty of the submitted excerpt. An affirmative biological link is SUPPORT. An explicit certain denial is COUNTER. A rumor and an unrelated relationship can differ as readings but both are INSUFFICIENT. A dispute instead presents all prior evidence and the proposed correction. Only a correction addressing the error and reaching a definite conclusion can restore or revoke the link. The contract compares these effects and computes the graph itself.

The first common ancestor gives the two step counts. A zero means LINEAL, two ones mean SIBLINGS and a single one with a longer second path means AVUNCULAR. Otherwise cousin degree is the shorter distance minus one and removal is the absolute difference. Disconnected paths remain UNLINKED.

### Limits

This is one selected path per character. Source labels are references supplied by users. No external archive authenticates the quotes. A single person can control multiple keys or fabricate a correction. A hostile contributor can freeze a tree until another supplies a qualifying correction. There is no timeout or administrator override. Resolved cases are terminal. Start a new tree for a new edition or a different parent. Never use this protocol for real identity, inheritance or legal decisions.


## Audit the example

Run `node audit.mjs` offline. It reconstructs the example's intermediate states from the final evidence log and the recorded transaction arguments, checks each actor, and independently recomputes the relationship at every step. Run `npm run verify` to also verify the final graph and current certificate against the network. The offline audit assumes the supplied evidence file is intact.

[Previous deployment receipts](v1.json) · [Previous contract](https://explorer-studio.genlayer.com/address/0xB158bD1896DA6121c523c8E16908d90B89E01215)

## Run and verify

Use Python 3.12 and Node 24. From the repository root run

```sh
python -m unittest -v
npm ci --ignore-scripts
npm run verify
```

Offline tests replace the host with synthetic ballots. The network verifier independently reads Stable Studionet (61999), compares deployed bytes and source digest, decodes calls, checks signer addresses and successful votes, then compares the latest finalized state for each example. See [source](contract.py) and [call sequence](examples.json). Read `size()` for the count and `inspect(id)` for JSON, starting at 1. Missing records return an empty string.

**Evidence:** 7 successful transactions including deployment. 0 unsuccessful attempts listed separately.

For an independent deployment run `npm run exercise` in a fresh checkout. It creates ephemeral accounts, uses the test faucet and writes an ignored run.json. Use an isolated deployment while replaying the numbered calls. The script retries a finalized unsuccessful write at most twice and stops on unresolved failures. Exact outcomes may differ across runs.

Every semantic write uses GenLayer multi-validator execution. A malformed response gets one additional model attempt. The verifier reruns the observation and compares their canonical effects. No single server labels the inputs. Without this step a trusted interpreter must supply the facts driving the transition. Strict agreement can reduce availability. Untrusted text can still confuse models and multiple validators can share a bias. All inputs and history are public.

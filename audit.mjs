// Rebuild each example snapshot from the final tree's signed source log.
// Run verify.mjs as well to authenticate calldata and final state against Studionet.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
const proof = JSON.parse(readFileSync("evidence.json"));
for (const tree of [1, 2]) {
  const records = proof.records.filter((r) => r.id === tree);
  const transactions = proof.transactions.filter(
    (t, i) => i === 0 || proof.records[i - 1].id === tree,
  );
  const final = records.at(-1).state;
  const edges = {};
  const cases = {};
  const paths = (person) => {
    const path = [person];
    while (Object.hasOwn(edges, person)) {
      person = edges[person];
      assert(!path.includes(person));
      path.push(person);
    }
    return path;
  };

  function relation([a, b]) {
    const left = paths(a),
      right = paths(b);
    const common = left.find((x) => right.includes(x));
    if (common === undefined) return { kind: "UNLINKED" };
    const steps = [left.indexOf(common), right.indexOf(common)];
    const low = Math.min(...steps),
      high = Math.max(...steps);
    const kind =
      low === 0
        ? "LINEAL"
        : low === 1
          ? high === 1
            ? "SIBLINGS"
            : "AVUNCULAR"
          : "COUSINS";
    return {
      kind,
      steps,
      common,
      degree: low < 2 ? null : low - 1,
      removed: high - low,
    };
  }

  const owner = transactions[1].actor.toLowerCase();
  assert.equal(transactions[1].method, "start_tree");
  assert.deepEqual(
    transactions[1].args.map((x) => x.trim().toLowerCase()),
    final.pair,
  );
  for (const [version, { id, state }] of records.entries()) {
    const tx = transactions[version + 1];
    if (version) {
      assert.equal(tx.method, "submit");
      const [number, prior, childName, parentName, source, excerpt] = tx.args;
      assert.equal(number, id);
      assert.equal(prior, version - 1);
      const child = childName.trim().toLowerCase(),
        parent = parentName.trim().toLowerCase();
      const claim = (cases[child] ??= { parent, sources: [], status: "NEW" });
      assert.equal(parent, claim.parent);
      const contribution = final.cases[child].sources[claim.sources.length];
      const by = tx.actor.toLowerCase();
      assert.equal(by, contribution.by);
      assert.equal(source.trim().toLowerCase(), contribution.source);
      assert.equal(excerpt.trim(), contribution.excerpt);
      for (const old of claim.sources) {
        assert.notEqual(old.by, by);
        assert.notEqual(old.source, contribution.source);
        assert.notEqual(
          old.excerpt.toLowerCase(),
          contribution.excerpt.toLowerCase(),
        );
      }
      if (claim.status === "NEW") assert.equal(by, owner);
      const transitions = {
        NEW: { SUPPORT: "PENDING" },
        PENDING: { SUPPORT: "CONFIRMED", COUNTER: "DISPUTED" },
        CONFIRMED: { COUNTER: "DISPUTED" },
        DISPUTED: { RESTORED: "RESTORED", REVOKED: "REVOKED" },
      };
      claim.status = transitions[claim.status]?.[contribution.ruling];
      assert.ok(claim.status);
      claim.sources.push(contribution);
      if (["RESTORED", "CONFIRMED"].includes(claim.status))
        edges[child] = parent;
      else delete edges[child];
    }
    const result = relation(final.pair);
    const frozen = Object.values(cases).some((x) => x.status === "DISPUTED");
    assert.deepEqual(state, {
      author: owner,
      pair: final.pair,
      version,
      edges,
      cases,
      result,
      state: frozen ? "FROZEN" : result.kind,
    });
    console.log(version, state.state);
  }
}

"""Exercise synthetic model responses offline. The host double does not emulate GenVM."""
import json
import sys
import unittest

from types import ModuleType, SimpleNamespace



class Return:
    def __init__(self, result):
        self.calldata = result


def consensus(leader, validator):
    proposed = leader()
    assert validator(Return(proposed))
    assert not validator(Return("null"))
    assert not validator(ValueError())
    return proposed


host = ModuleType("genlayer")
host.gl = SimpleNamespace(
    Contract=object,
    public=SimpleNamespace(view=lambda f: f, write=lambda f: f),
    vm=SimpleNamespace(UserError=ValueError, Return=Return, run_nondet_unsafe=consensus),
    nondet=SimpleNamespace(),
    message=SimpleNamespace(sender_address=SimpleNamespace()),
)
host.TreeMap = dict
host.u32 = int
sys.modules["genlayer"] = host
import contract as c


class Behavior(unittest.TestCase):
    def setUp(self):
        self.app = c.KinFork()
        self.app.archive = {}
        self.sign("a")

    def sign(self, name):
        host.gl.message.sender_address.as_hex = name

    def output(self, **fields):
        host.gl.nondet.exec_prompt = lambda *args, **kwargs: fields

    def record(self):
        return json.loads(self.app.inspect(1))

    def test_invalid_ballot(self):
        for value in [{}, {"x": True}, {"x": "yes", "extra": 1}]:
            self.output(**value)
            with self.assertRaises(ValueError):
                c.ballot("", {}, {"x": ["YES"]})

    def test_validator_divergence(self):
        values = iter([{"x": "yes"}, {"x": "no"}])
        host.gl.nondet.exec_prompt = lambda *args, **kwargs: next(values)
        with self.assertRaises(AssertionError):
            c.ballot("", {}, {"x": ["YES", "NO"]})

    def prepare(self):
        self.app.start_tree("A", "B")
        self.output(relation="PARENT", certainty="ASSERTED")
        for version, who in enumerate(["a", "b"]):
            self.sign(who)
            self.app.submit(1, version, "A", "B", str(version), "Source " + str(version))
        self.assertEqual(json.loads(self.app.certificate(1))["result"]["kind"], "LINEAL")
        self.sign("c")
        self.output(relation="DENIAL", certainty="ASSERTED")
        self.app.submit(1, 2, "A", "B", "3", "No")
        self.assertEqual(self.record()["state"], "FROZEN")
        self.assertEqual(self.record()["edges"], {})
        with self.assertRaises(ValueError):
            self.app.certificate(1)

    def test_revocation(self):
        self.prepare()
        self.sign("d")
        self.output(correction="REPEAT", conclusion="NO")
        with self.assertRaises(ValueError):
            self.app.submit(1, 3, "A", "B", "4", "Again")
        self.output(correction="EXPLICIT", conclusion="NO")
        self.app.submit(1, 3, "A", "B", "4", "Correction")
        self.assertEqual(self.record()["cases"]["a"]["status"], "REVOKED")
        self.assertEqual(self.record()["state"], "UNLINKED")
        with self.assertRaises(ValueError):
            self.app.certificate(1)

    def test_restore(self):
        self.prepare()
        self.output(correction="EXPLICIT", conclusion="YES")
        for who in ["a","b","c"]:
            self.sign(who)
            with self.assertRaises(ValueError):
                self.app.submit(1, 3, "A", "B", "4", "Correction")
        self.sign("d")
        self.app.submit(1, 3, "A", "B", "4", "Correction")
        self.assertEqual(json.loads(self.app.certificate(1))["version"], 4)
        self.assertEqual(self.record()["edges"], {"a":"b"})

    def test_reserved_cycle_and_duplicate_checks(self):
        self.app.start_tree("A","B")
        self.output(relation="PARENT", certainty="ASSERTED")
        self.app.submit(1,0,"A","B","book","Quote")
        with self.assertRaises(ValueError):
            self.app.submit(1,1,"B","A","two","cycle")
        for who, version, source, text in [("a",1,"two","q"),("b",1,"Book","q"),
                                           ("b",1,"two"," quote "),("b",0,"two","q")]:
            self.sign(who)
            with self.assertRaises(ValueError):
                self.app.submit(1,version,"A","B",source,text)
        self.assertEqual(self.record()["edges"], {})

    def test_semantic_boundaries(self):
        self.assertEqual(c.stance(["PARENT","SPECULATIVE"]), c.stance(["OTHER","ASSERTED"]))
        self.assertNotEqual(c.stance(["DENIAL","ASSERTED"]), c.stance(["PARENT","ASSERTED"]))
        self.assertNotEqual(c.resolution(["EXPLICIT","YES"]), c.resolution(["EXPLICIT","NO"]))

    def test_paths(self):
        edges = dict(a="b", b="c", c="d", e="f", f="d")
        self.assertEqual(c.measure(edges, "c", "f")["kind"], "SIBLINGS")
        self.assertEqual(c.measure(edges, "a", "f")["kind"], "AVUNCULAR")
        self.assertEqual(c.measure(edges, "a", "e"),
                         dict(common="d", steps=[3,2], degree=1, removed=1, kind="COUSINS"))

    def test_correction_encoding(self):
        self.output(correction="explicit", conclusion=True)
        self.assertEqual(c.ballot("", {}, dict(correction=["EXPLICIT"], conclusion=["YES"]), c.resolution), "RESTORED")

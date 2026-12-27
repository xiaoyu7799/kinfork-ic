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
                c.ballot("", {}, {"x": ["yes"]})

    def test_validator_divergence(self):
        values = iter([{"x": "yes"}, {"x": "no"}])
        host.gl.nondet.exec_prompt = lambda *args, **kwargs: next(values)
        with self.assertRaises(AssertionError):
            c.ballot("", {}, {"x": ["yes", "no"]})


    def test_direction(self):
        self.app.start_tree("A", "B")
        self.output(relation="REVERSE", certainty="ASSERTED")
        self.app.attach(1, 0, "A", "B", "A fathered B")
        self.assertFalse(self.record()["edges"])
        self.output(relation="PARENT", certainty="ASSERTED")
        self.app.attach(1, 1, "A", "B", "B fathered A")
        self.assertEqual(self.record()["state"], "LINEAL")
        with self.assertRaises(ValueError):
            self.app.attach(1, 2, "B", "A", "A fathered B")

    def test_paths(self):
        edges = dict(a="b", b="c", c="d", e="f", f="d")
        self.assertEqual(c.measure(edges, "c", "f")["kind"], "SIBLINGS")
        self.assertEqual(c.measure(edges, "a", "f")["kind"], "AVUNCULAR")
        self.assertEqual(c.measure(edges, "a", "e"),
                         dict(common="d", steps=[3,2], degree=1, removed=1, kind="COUSINS"))

    def test_guard(self):
        self.app.start_tree("A", "B")
        for child, version in [("X", 0), ("A", 1)]:
            with self.assertRaises(ValueError):
                self.app.attach(1, version, child, "C", "excerpt")
        self.sign("other")
        with self.assertRaises(ValueError):
            self.app.attach(1, 0, "A", "C", "excerpt")

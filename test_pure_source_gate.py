import unittest
from pure_source_gate import validate

class GateTests(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(validate(b"def audit(baseline, candidate, protected):\n    return []\n")["state"],"STATIC_PASS")
    def test_wrong_signature(self):
        with self.assertRaises(ValueError): validate(b"def audit(x): return x")
    def test_import(self):
        with self.assertRaises(ValueError): validate(b"import math\ndef audit(baseline, candidate, protected): return []")
    def test_unknown_call(self):
        with self.assertRaises(ValueError): validate(b"def audit(baseline, candidate, protected): return unknown()")
    def test_recursion(self):
        with self.assertRaises(ValueError): validate(b"def audit(baseline, candidate, protected): return audit(baseline,candidate,protected)")
    def test_invalid_syntax(self):
        with self.assertRaises(ValueError): validate(b"def audit(:")
    def test_size(self):
        with self.assertRaises(ValueError): validate(b"x"*12001)

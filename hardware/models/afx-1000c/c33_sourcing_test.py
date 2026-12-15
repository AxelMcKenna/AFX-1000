"""Make sure similar-looking or differently rated parts cannot clear the C33 order audit."""

import unittest
from unittest.mock import patch

import c33_build as order


class Sourcing(unittest.TestCase):
    def test_substitutions(self):
        load = order.rows
        for ref, edit in [
            ("A.C22", dict(package="0402")),
            ("A.C28", dict(tolerance="±5%")),
            ("A.C410", dict(pitch="2.5mm")),
            ("A.C502", dict(voltage="6.3V")),
            ("A.R414", dict(stock_seen="19")),
            ("W.C2", dict(tempco="X5R")),
            ("W.R22", dict(tempco="±50ppm/℃")),
            ("W.R23", dict(value="11.3Ω")),
            ("W.R7", dict(power="1W")),
            ("W.U5", dict(model="LTC6994IS6-2#WTRMPBF")),
            ("W.U15", dict(model="TPS2553DBVR")),
        ]:

            def altered(path):
                records = load(path)
                if path.name == "sourcing.csv":
                    (row,) = [r for r in records if ref in r["placements"].split()]
                    row.update(edit)
                return records

            with (
                self.subTest(ref=ref),
                patch.object(order, "rows", altered),
                self.assertRaises(AssertionError),
            ):
                order.generate()

    def test_unchanged(self):
        self.assertEqual(order.generate()["manifest"], 427)


if __name__ == "__main__":
    unittest.main()

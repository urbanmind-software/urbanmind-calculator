import unittest
from finance import simulate


class FinanceTests(unittest.TestCase):
    def test_amortization(self):
        for mode in (0, 1):
            for n in (1, 3, 12, 360, 600):
                for rate in ("0", "0,000001", "1", "2.75"):
                    _, rows = simulate(mode, "10000,01", rate, n)
                    balance = 1000001
                    self.assertEqual(len(rows), n)
                    for _, payment, interest, amort, rest in rows:
                        self.assertEqual(amort + interest, payment)
                        self.assertEqual(balance - amort, rest)
                        self.assertGreaterEqual(amort, 0)
                        balance = rest
                    self.assertEqual(balance, 0)

    def test_examples(self):
        for mode, expected in enumerate(("888,49","933,33","10000,00","10000,00",
                                        "8874,49","11200,00","12,68250301%",
                                        "0,08295381%","10100,00","9900,00")):
            self.assertEqual(simulate(mode,10000,1,12,100)[0][0][1], expected)
        for m, expected in [(2,"11200,00"), (3,"11268,25"), (5,"12536,50")]:
            self.assertEqual(simulate(m,10000,1,12,100)[0][-1][1], expected)
        self.assertEqual(simulate(5,100,0,12,10)[0][-1][1],"220,00")
        self.assertEqual(simulate(8,100,-3,0)[0][0][1],"97,00")

    def test_invalid(self):
        for args in [(0,100,1,0),(1,0,1,3),(5,100,1,601),(9,100,101,1),
                     (0,"1.000,00",1,3),(2,100,"NaN",12),(5,10,1,1,-1)]:
            with self.assertRaises(ValueError):
                simulate(*args)

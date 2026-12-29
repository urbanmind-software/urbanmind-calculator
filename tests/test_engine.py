import unittest
import math
from engine import evaluate, CalcError
class TestEngine(unittest.TestCase):
    def test_leading_zeros(self):
        for expr, value in [("005+2",7),("000",0),("00.05",0.05),("1e-005",1e-5)]:
            self.assertAlmostEqual(evaluate(expr),value)

    def test_contextual_percent(self):
        cases = [
            ("100−10%", 90),
            ("100+10%", 110),
            ("200−15%", 170),
            ("200+15%", 230),
            ("100-10%-10%", 81),
            ("100+10%+10%", 121),
            ("100-10%+10%", 99),
            ("200×10%", 20),
            ("200÷10%", 2000),
            ("50%", 0.5),
            ("100-0.1", 99.9),
            ("100-10/100", 99.9),
            ("(50+150)-(5+10)%", 170),
            ("100+(10%)", 110),
            ("200+-10%", 180),
            ("200+2*10%", 200.2),
            ("200+10%*2", 200.2),
            ("200+sqrt(100)%", 220),
            ("200+10%^2", 200.01),
            ("80−12.5%", 70),
            ("100-100%", 0),
            ("100−150%", -50),
            ("1000−1e1%", 900),
            ("100+0%", 100),
        ]
        for expr, expected in cases:
            with self.subTest(expr=expr):
                self.assertAlmostEqual(evaluate(expr),expected)
        self.assertAlmostEqual(evaluate("Ans-10%",ans=90),81)
        self.assertAlmostEqual(evaluate("x+x%",x=10),11)
        for expr in ["%","1/%","1/0%","__pct(10)"]:
            with self.assertRaises(CalcError):
                evaluate(expr)

    def test_functions(self):
        cases={"2+3*4":14,"(2+3)*4":20,"2^3^2":512,"sin(30)+sqrt(144)":12.5,"cos(60)":.5,"tan(45)":1,"asin(0.5)":30,"acos(0.5)":60,"atan(1)":45,"log(1000)":3,"ln(e)":1,"fact(5)":120,"fact(0)":1,"50%":.5,"200×10%":20,"200/10%":2000,"(20+30)%":.5,"sqrt(100)%":.1,"inv(4)":.25,"abs(-4)":4,"exp(0)":1,"π":math.pi,"-2^2":-4,"1e-5":1e-5,"2−3":-1}
        for expr,expected in cases.items():
            with self.subTest(expr=expr):self.assertAlmostEqual(evaluate(expr),expected)
    def test_mode_and_answer(self):
        self.assertAlmostEqual(evaluate("sin(pi/2)",False),1)
        self.assertEqual(evaluate("Ans+2",ans=5),7)
    def test_invalid(self):
        for expr in ["1/0","sqrt(-1)","log(0)","fact(-1)","fact(1.5)","fact(171)","tan(90)","2^1000000000","(-1)^.5","1e999","__import__('os')","[1,2]","(1).__class__","lambda: 1","True","x=3","sin(1,2)","sin(1,x=1)",""]:
            with self.subTest(expr=expr),self.assertRaises(CalcError):evaluate(expr)
if __name__=="__main__":unittest.main()

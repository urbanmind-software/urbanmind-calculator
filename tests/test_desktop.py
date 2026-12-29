import math
import unittest
from unittest.mock import MagicMock
import desktop
from engine import evaluate
from utilities import convert, solve, UNITS


class DesktopTests(unittest.TestCase):
    def test_angles(self):
        self.assertAlmostEqual(evaluate("sin(100)","grad"),1)
        self.assertAlmostEqual(evaluate("atan(1)","grad"),50)
        self.assertAlmostEqual(evaluate("cos(60)",True),.5)
        self.assertAlmostEqual(evaluate("sin(pi/2)",False),1)

    def test_units(self):
        for name, options in UNITS.items():
            first=next(iter(options))
            for target in options:
                v=convert(name,first,target,12)
                self.assertAlmostEqual(convert(name,target,first,v),12)
        self.assertEqual(convert("Temperatura","°C","°F",0),32)
        self.assertEqual(convert("Combustível","km/L","L/100 km",20),5)
        with self.assertRaises(ValueError):
            convert("Temperatura","K","°C",-2)

    def test_tools(self):
        self.assertEqual(solve(1,["200","5,5"]),"1100")
        self.assertEqual(solve(2,["2024-02-28","","2"]),"2024-03-01")
        self.assertEqual(solve(2,["2024-02-28","2024-03-01",""]),"2 dias")
        self.assertIn("1100",solve(3,["1000","10"]))
        self.assertEqual(solve(4,["100","2 4; 5 10"]),"400")
        self.assertIn("x₁ = 3",solve(5,["1","-5","6"]))
        self.assertEqual(solve(6,["1 2; 3 4","*","2; 1"]),"4\n10")
        self.assertEqual(solve(7,["1","1","2"]),"1  1")

    def test_reports(self):
        self.assertNotIn("<script>",desktop.report("mode",[["<script>"]]))
        self.assertEqual(desktop.safe_cell("=1+2"),"'=1+2")
        self.assertEqual(desktop.safe_cell("-1.2"),"-1.2")
        self.assertEqual(desktop.graph_rows(("hist",[1,2,3],[2,8]))[2],(2,3,8))
        canvas=MagicMock()
        canvas.winfo_width.return_value=500
        canvas.winfo_height.return_value=400
        canvas.find_all.return_value=[1]
        canvas.coords.return_value=[10,12]
        canvas.type.return_value="text"
        canvas.itemcget.return_value="A<B"
        self.assertIn("A&lt;B",desktop.vector(canvas))

    def test_session(self):
        d=dict(urbanmind=1,mode="Padrão",memory=0,ans=2)
        self.assertEqual(desktop.validate(d),d)
        for values in [dict(memory=math.inf),dict(finance=[-1]),dict(x=[]),dict(mode="bad")]:
            with self.assertRaises(ValueError):
                desktop.validate(dict(d,**values))

    def test_format(self):
        obj=desktop.Desktop()
        obj.opt={"rounding":"Par mais próximo","format":"2 casas","separator":",","group":True}.get
        self.assertEqual(obj.formatted(12345.678),"12.345,68")

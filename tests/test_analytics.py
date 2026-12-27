import math
import tempfile
import unittest
from pathlib import Path
from analytics import *
from engine import evaluate,CalcError
from scientific_ui import Workbench

class TestAnalytics(unittest.TestCase):
    def test_describe(self):
        a=describe([1,2,3,4,5])
        expected={"Observações (n)":5,"Soma":15,"Média":3,"Mediana":3,"Mínimo":1,"Máximo":5,"Q1 (25%)":2,"Q3 (75%)":4,"IQR":2,"Variância populacional":2,"Variância amostral":2.5,"Desvio padrão amostral":math.sqrt(2.5),"Desvio padrão populacional":math.sqrt(2),"P10":1.4,"P90":4.6}
        for key,value in expected.items():
            with self.subTest(key=key):self.assertAlmostEqual(a[key],value)
        self.assertEqual(describe([1,1,2])["Moda"],"1")
        self.assertEqual(describe([1,2])["Moda"],"Sem moda (todos únicos)")
        self.assertIsNone(describe([1])["Variância amostral"])
    def test_pairs(self):
        b=bivariate([1,2,3,4,5],[3,5,7,9,11])
        for k,v in {"Correlação de Pearson":1,"Inclinação (b)":2,"Intercepto (a)":1,"R²":1,"Covariância amostral":5,"Covariância populacional":4}.items():
            self.assertAlmostEqual(b[k],v)
        self.assertAlmostEqual(bivariate([1,2,3],[3,2,1])["Correlação de Pearson"],-1)
        self.assertIsNone(bivariate([1,1],[1,2])["Inclinação (b)"])
        self.assertIsNone(bivariate([1,2],[2,2])["R²"])
        with self.assertRaises(ValueError):bivariate([1,2],[1])
        with self.assertRaises(ValueError):bivariate([1],[1])
    def test_parse(self):
        self.assertEqual(parse_values("1,2; 3\n4"),[1,2,3,4])
        self.assertEqual(parse_values("1,5;2,5\n3,5",True),[1.5,2.5,3.5])
        for s in ["", "NaN","inf","x","1e101"]:
            with self.subTest(s=s),self.assertRaises(ValueError):parse_values(s)
        with self.assertRaises(ValueError):percentile([1,2],101)
        self.assertAlmostEqual(percentile([1,2],90),1.9)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/"x.csv"
            file.write_text("município;receita;despesa\nA;10,5;8,5\nB;20,5;15,5\n",encoding="utf-8")
            names,rows=read_csv(file,";",True)
            self.assertEqual(names,["município","receita","despesa"])
            self.assertEqual(select_columns(rows,1,2,True),([10.5,20.5],[8.5,15.5]))
            with self.assertRaises(ValueError):select_columns(rows,0)
            file.write_text("1,2\n3,4\n")
            self.assertEqual(select_columns(read_csv(file,",",False)[1],0,1),([1,3],[2,4]))
            file.write_text("a,b\n1,2,3\n")
            with self.assertRaises(ValueError):read_csv(file)
    def test_graph_values(self):
        edges,counts=histogram([0,1,2,3,4],2)
        self.assertEqual(edges,[0,2,4]);self.assertEqual(counts,[2,3])
        self.assertEqual(histogram([2,2],10),([2,2],[2]))
        self.assertEqual(box_summary([1,2,3,4,100]),(1,2,3,4,4,[100]))
        self.assertAlmostEqual(evaluate("sin(x)",False,x=math.pi/2),1)
        self.assertEqual(evaluate("x^2+1",x=3),10)
        with self.assertRaises(CalcError):evaluate("x")
    def test_canvas_drawing_no_display(self):
        class FakeCanvas:
            def __init__(self):self.calls=[]
            def winfo_width(self):return 800
            def winfo_height(self):return 500
            def __getattr__(self,k):
                def call(*a,**kw):
                    self.calls.append(k)
                    for v in a:
                        if isinstance(v,float):assert math.isfinite(v)
                return call
        obj=Workbench.__new__(Workbench);obj.canvas=FakeCanvas()
        obj.c={"fg":"white","muted":"gray","active":"blue"}
        graphs=[("hist",*histogram([1,2,3,4],2)),("hist",*histogram([1,1],2)),("box",box_summary([1,2,3,4,100]),5),("scatter",[(1,3),(2,5)],bivariate([1,2],[3,5])),("function",[(-1,1),(0,None),(1,1)],"1/x^2")]
        for graph in graphs:
            with self.subTest(kind=graph[0]):
                obj.graph=graph;obj.draw()
        self.assertIn("create_rectangle",obj.canvas.calls)
        self.assertIn("create_oval",obj.canvas.calls)
if __name__=="__main__":unittest.main()

"""Smoke tests for the desktop (skipped when Tk has no display)."""
import tkinter as tk
import unittest
from unittest.mock import patch
import app


class NavigationTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            if "display" in str(exc).lower():
                self.skipTest(str(exc))
            raise
        self.addCleanup(self.root.destroy)
        self.root.withdraw()
        with patch.object(app, "preferences", return_value={}):
            self.calc = app.Calculator(self.root)

    def test_workspace(self):
        c = self.calc
        bar, toolbar = c.menubar, c.toolbar
        c.expr.set("2+3")
        c.navigate("Financeira")
        c.finance.fields[0][2].set("1000")
        c.finance.fields[1][2].set("10")
        c.finance.compute()
        self.assertEqual(c.finance.result[-1][1], "1761,16")
        c.navigate("Estatística")
        c.workbench.example()
        original = c.workbench.values()
        c.navigate("Gráficos")
        c.workbench.generate()
        self.assertEqual(c.workbench.graph[0], "hist")
        c.toggle_theme()
        for mode in app.MODES * 3:
            c.navigate(mode)
            self.root.update_idletasks()
            self.assertEqual(c.active_page.winfo_manager(), "pack")
            self.assertIs(c.menubar, bar)
            self.assertIs(c.toolbar, toolbar)
            self.assertEqual(str(self.root.cget("menu")), str(bar))
        self.assertEqual(c.expr.get(), "2+3")
        self.assertEqual(c.workbench.values(), original)
        self.assertEqual(c.finance.result[-1][1], "1761,16")
        self.assertFalse(any(isinstance(w, tk.Toplevel) for w in self.root.winfo_children()))

    def test_menus_and_files(self):
        import tempfile
        from pathlib import Path
        c = self.calc
        self.assertEqual(c.menubar.index("end"),5)
        for lang, label in [("EN","File"),("ES","Archivo"),("PT","Arquivo")]:
            c.settings_vars["language"].set(lang)
            c.translate()
            self.assertEqual(c.menubar.entrycget(0,"label"),label)
        c.navigate("Científica")
        c.expr.set("2+3")
        c.calculate()
        c.context()
        self.assertEqual(c.files.entrycget(c.export_indices[1],"state"),"disabled")
        self.assertEqual(c.files.entrycget(c.export_indices[0],"state"),"normal")
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder)/"test.umcalc")
            with patch("desktop.filedialog.asksaveasfilename",return_value=path):
                c.save_session()
            c.expr.set("123")
            with patch("desktop.messagebox.askyesno",return_value=True):
                c.open_session(path)
            self.assertEqual(c.expr.get(),"5")
            self.assertEqual(c.ans,5)

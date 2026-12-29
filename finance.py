"""Offline financial simulations. Monetary values in the schedule are cents."""
import csv
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from decimal import Decimal, localcontext, ROUND_HALF_UP

MODES = ("Financiamento Price", "Financiamento SAC", "Juros simples",
         "Juros compostos / valor futuro", "Valor presente", "Investimento com aportes",
         "Taxa mensal → anual", "Taxa anual → mensal", "Correção monetária", "Desconto")
NOTE = "Simulação sem tarifas, seguros ou tributos. Valores em reais. Não use separador de milhar."
HEAD = ("Mês", "Parcela", "Juros", "Amortização", "Saldo")


def number(text, places, label):
    text = str(text).strip().replace(",", ".")
    if not re.fullmatch(r"-?[0-9]{1,12}(?:\.[0-9]{1," + str(places) + "})?", text):
        raise ValueError(f"{label} inválido. Use até {places} casas decimais.")
    return Decimal(text)


def cents(value):
    if abs(value) >= 10**12:
        raise ValueError("Valor fora do limite de 12 dígitos inteiros.")
    return int((value * 100).to_integral_value(rounding=ROUND_HALF_UP))


def cash(c):
    return f"{c // 100},{c % 100:02d}"


def schedule(principal, rate, months, price):
    # Round each theoretical remaining balance, avoiding cumulative payment drift.
    growth = (1 + rate) ** months
    balance = principal
    rows = []
    for month in range(1, months + 1):
        if price and rate:
            ratio = (growth - (1 + rate) ** month) / (growth - 1)
            remaining = int((principal * ratio).to_integral_value(rounding=ROUND_HALF_UP))
        else:
            remaining = (2 * principal * (months - month) + months) // (2 * months)
        interest = int((balance * rate).to_integral_value(rounding=ROUND_HALF_UP))
        paid = balance - remaining
        rows.append((month, paid + interest, interest, paid, remaining))
        balance = remaining
    return rows


def simulate(mode, amount, percent, term, deposit="0"):
    with localcontext() as ctx:
        ctx.prec = 50
        pct = number(percent, 6, "Percentual")
        if not (Decimal("-100") if mode == 8 else 0) <= pct <= (100 if mode == 9 else 10000):
            raise ValueError("Percentual fora do intervalo permitido.")
        rate = pct / 100
        if mode in (6, 7):
            effective = ((1 + rate) ** (12 if mode == 6 else Decimal(1)/12) - 1) * 100
            label = "Taxa anual efetiva" if mode == 6 else "Taxa mensal efetiva"
            return [(label, f"{effective:.8f}".replace(".", ",")+"%")], []
        value = number(amount, 2, "Valor")
        if value < 0 or (mode in (0, 1) and not value):
            raise ValueError("Informe um valor válido e financiamento positivo.")
        n = 1
        if mode < 6:
            if not re.fullmatch("[0-9]{1,3}", str(term).strip()) or not 1 <= int(term) <= 600:
                raise ValueError("Prazo de 1 a 600 meses inteiros.")
            n = int(term)
        if mode in (0, 1):
            rows = schedule(cents(value), rate, n, mode == 0)
            total = sum(r[1] for r in rows)
            return [("Primeira parcela", cash(rows[0][1])), ("Última parcela", cash(rows[-1][1])),
                    ("Juros totais", cash(total-cents(value))), ("Total pago", cash(total))], rows
        factor = (1 + rate) ** n
        if mode == 4:
            return [("Valor presente", cash(cents(value / factor)))], []
        if mode in (8, 9):
            change = cents(value * abs(rate))
            result = cents(value * (1 + rate)) if mode == 8 else cents(value) - change
            return [("Valor corrigido" if mode == 8 else "Preço final", cash(result)),
                    ("Variação absoluta" if mode == 8 else "Desconto", cash(abs(result-cents(value))))], []
        aporte = number(deposit, 2, "Aporte") if mode == 5 else Decimal(0)
        if aporte < 0:
            raise ValueError("O aporte não pode ser negativo.")
        future = value * (1 + rate*n if mode == 2 else factor)
        future += aporte * ((factor - 1)/rate if rate else n)
        invested = cents(value + aporte*n)
        final = cents(future)
        return [("Capital aplicado", cash(invested)), ("Juros", cash(final-invested)),
                ("Valor futuro", cash(final))], []


class FinanceWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("UrbanMind • Calculadora financeira")
        self.geometry("800x570")
        self.minsize(620, 470)
        box = ttk.Frame(self, padding=14)
        box.pack(fill="both", expand=True)
        self.mode = ttk.Combobox(box, values=MODES, state="readonly")
        self.mode.current(0)
        self.mode.pack(fill="x")
        self.mode.bind("<<ComboboxSelected>>", self.configure_fields)
        inputs = ttk.Frame(box)
        inputs.pack(fill="x", pady=8)
        self.fields = []
        for i, default in enumerate(("10000", "1", "12", "100")):
            inputs.columnconfigure(i, weight=1, uniform="input")
            label = ttk.Label(inputs)
            label.grid(row=0, column=i, sticky="w")
            var = tk.StringVar(self, value=default)
            entry = ttk.Entry(inputs, textvariable=var, width=12)
            entry.grid(row=1, column=i, padx=(0, 6), sticky="ew")
            var.trace_add("write", self.reset)
            self.fields.append((label, entry, var))
        actions = ttk.Frame(box)
        actions.pack(fill="x")
        ttk.Button(actions, text="Calcular", command=self.compute).pack(side="left")
        self.save = ttk.Button(actions, text="Exportar CSV…", command=self.export)
        self.save.pack(side="left", padx=8)
        self.hint = ttk.Label(box, wraplength=585)
        self.hint.pack(anchor="w", pady=5)
        self.summary = ttk.Label(box, font=("TkDefaultFont", 11, "bold"), justify="left")
        self.summary.pack(anchor="w", pady=6)
        table = ttk.Frame(box)
        table.pack(fill="both", expand=True)
        self.gridview = ttk.Treeview(table, columns=HEAD, show="headings")
        for i, name in enumerate(HEAD):
            self.gridview.heading(name, text=name)
            self.gridview.column(name, width=55 if i == 0 else 130, minwidth=44, anchor="e")
        scroll = ttk.Scrollbar(table, command=self.gridview.yview)
        scroll.pack(side="right", fill="y")
        self.gridview.configure(yscrollcommand=scroll.set)
        self.gridview.pack(fill="both", expand=True)
        self.bind("<Return>", lambda e: self.compute())
        self.configure_fields()

    def reset(self, *_):
        self.summary.configure(text="")
        self.gridview.delete(*self.gridview.get_children())
        self.save.configure(state="disabled")
        self.data = []

    def configure_fields(self, *_):
        self.reset()
        m = self.mode.current()
        labels = ["Valor futuro (R$)" if m == 4 else "Valor (R$)",
                  {7:"Taxa anual (%)", 8:"Índice acumulado (%)", 9:"Desconto (%)"}.get(m,"Taxa mensal (%)"),
                  "Meses", "Aporte mensal (R$)"]
        for i, (label, entry, _) in enumerate(self.fields):
            label.configure(text=labels[i])
            entry.configure(state="normal" if (m not in (6,7), True, m < 6, m == 5)[i] else "disabled")
        extra = ("Parcelas no fim do mês. Arredondamento em centavos." if m < 2 else
                 "Aportes no fim do mês." if m == 5 else "")
        self.hint.configure(text=NOTE+" "+extra)
        self.compute()

    def compute(self):
        self.reset()
        try:
            result, rows = simulate(self.mode.current(), *(v.get() for _,_,v in self.fields))
        except ValueError as e:
            self.summary.configure(text=str(e))
            return
        self.summary.configure(text="\n".join(f"{k}   {v}" for k,v in result))
        self.data = [["Operação", self.mode.get()], [self.hint.cget("text")]]
        self.data += [[l.cget("text"), v.get().strip().replace(".",",")] for l,e,v in self.fields if not e.instate(["disabled"])]
        self.data.extend(result)
        if rows:
            self.data.append(HEAD)
            for month, *values in rows:
                row = [month, *map(cash, values)]
                self.gridview.insert("", "end", values=row)
                self.data.append(row)
        self.save.configure(state="normal")

    def export(self):
        path = filedialog.asksaveasfilename(parent=self, defaultextension=".csv",
            initialfile="urbanmind-financas.csv", filetypes=[("CSV","*.csv")])
        if path:
            try:
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    csv.writer(f, delimiter=";").writerows(self.data)
            except OSError as exc:
                messagebox.showerror("Falha ao salvar", str(exc), parent=self)

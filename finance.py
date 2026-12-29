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


def reais(value):
    if value.endswith("%"):
        return value
    whole, fraction = value.split(",")
    return "R$ " + f"{int(whole):,}".replace(",", ".") + "," + fraction


class FinancePanel(tk.Frame):
    def __init__(self, parent, palette):
        super().__init__(parent)
        self.widgets = []
        self.c = palette
        self.view = 0
        self.rows = []
        self.data = []
        self.style = ttk.Style(self)
        box = self.color(tk.Frame(self), "bg")
        box.pack(fill="both", expand=True, padx=16, pady=12)
        bar = self.make_frame(box)
        bar.pack(fill="x")
        self.label(bar, "Finanças", 17, bold=True).pack(side="left")
        self.mode = ttk.Combobox(bar, values=MODES, state="readonly", width=30)
        self.mode.current(0)
        self.mode.pack(side="left", padx=14)
        self.mode.bind("<<ComboboxSelected>>", self.configure_fields)
        self.save = self.button(bar, "Exportar CSV…", self.export)
        self.save.pack(side="right")
        self.button(bar, "Calcular", self.compute, True).pack(side="right", padx=6)
        inputs = self.make_frame(box)
        inputs.pack(fill="x", pady=(10, 4))
        self.fields = []
        for default in ("10000", "1", "12", "100"):
            cell = self.make_frame(inputs)
            label = self.label(cell, "", 10, fg="muted")
            label.pack(anchor="w")
            var = tk.StringVar(self, value=default)
            entry = self.color(tk.Entry(cell, textvariable=var, width=10,
                font=("TkDefaultFont", 12), relief="flat", highlightthickness=1),
                "entry", "fg")
            entry.pack(fill="x", ipady=5, pady=3)
            var.trace_add("write", self.reset)
            self.fields.append((label, entry, var))
        self.hint = self.label(box, "", 9, fg="muted")
        self.hint.configure(justify="left", wraplength=700)
        self.hint.pack(anchor="w")
        box.bind("<Configure>", lambda e: self.hint.configure(wraplength=max(350, e.width-10)))
        self.cards = self.make_frame(box)
        self.cards.pack(fill="x", pady=10)
        self.tabs = self.make_frame(box)
        self.body = self.make_frame(box)
        self.body.pack(fill="both", expand=True)
        self.switches = []
        for i, name in enumerate(("Parcelas", "Evolução", "Price × SAC")):
            button = self.button(self.tabs, name, lambda i=i: self.show(i))
            button.pack(side="left", padx=(0,5))
            self.switches.append(button)
        self.table = self.make_frame(self.body)
        self.gridview = ttk.Treeview(self.table, columns=HEAD, show="headings",
                                     style="Finance.Treeview", height=5)
        for i, name in enumerate(HEAD):
            self.gridview.heading(name, text=name, anchor="e")
            self.gridview.column(name, width=65 if not i else 145,
                                 minwidth=58 if not i else 138, anchor="e")
        for orient, side, fill in (("vertical","right","y"), ("horizontal","bottom","x")):
            scroll = ttk.Scrollbar(self.table, orient=orient, command=getattr(self.gridview, fill+"view"))
            scroll.pack(side=side, fill=fill)
            self.gridview.configure(**{fill+"scrollcommand":scroll.set})
        self.gridview.pack(fill="both", expand=True)
        self.chart = self.color(tk.Canvas(self.body, height=100, highlightthickness=0), "panel")
        self.chart.bind("<Configure>", lambda _: self.draw())
        self.message = self.label(self.body, "", 12, fg="muted")
        self.apply_theme(palette)
        self.configure_fields()

    def color(self, widget, bg, fg=None):
        self.widgets.append((widget, bg, fg))
        return widget

    def make_frame(self, parent):
        return self.color(tk.Frame(parent), "bg")

    def label(self, parent, text, size, bold=False, fg="fg"):
        return self.color(tk.Label(parent, text=text, font=("TkDefaultFont", size,
            "bold" if bold else "normal")), "bg", fg)

    def button(self, parent, text, command, primary=False):
        return self.color(tk.Button(parent, text=text, command=command,
            relief="flat", cursor="hand2", padx=12, pady=6, borderwidth=0,
            highlightthickness=0), "accent" if primary else "key", "white" if primary else "fg")

    def apply_theme(self, c):
        self.c = c
        self.configure(bg=c["bg"])
        for w, bg, fg in self.widgets:
            w.configure(bg=c[bg])
            if fg:
                w.configure(fg=c.get(fg, fg))
            if isinstance(w, tk.Button):
                w.configure(activebackground=c["active"], activeforeground=c["fg"],
                            disabledforeground=c["muted"])
            if isinstance(w, tk.Entry):
                w.configure(insertbackground=c["fg"], highlightbackground=c["key"],
                            highlightcolor=c["accent"])
        self.style.configure("Finance.Treeview", background=c["panel"], foreground=c["fg"],
                             fieldbackground=c["panel"], rowheight=28, borderwidth=0)
        self.style.map("Finance.Treeview", background=[("selected",c["accent"])],
                       foreground=[("selected","white")])
        self.style.configure("Finance.Treeview.Heading", background=c["key"],
                             foreground=c["fg"], padding=5)
        self.gridview.tag_configure("odd", background=c["entry"])
        self.gridview.tag_configure("even", background=c["panel"])
        if self.data:
            self.render_cards()
            self.show(self.view)

    def reset(self, *_):
        self.data = []
        self.rows = []
        self.save.configure(state="disabled")
        self.gridview.delete(*self.gridview.get_children())
        self.tabs.pack_forget()
        for child in self.cards.winfo_children():
            child.destroy()
        for child in self.body.winfo_children():
            child.pack_forget()
        self.message.configure(text="Pressione Enter ou clique em Calcular.")
        self.message.pack(expand=True)

    def configure_fields(self, *_):
        m = self.mode.current()
        labels = ["Valor futuro (R$)" if m == 4 else "Valor (R$)",
                  {7:"Taxa anual (%)", 8:"Índice acumulado (%)", 9:"Desconto (%)"}.get(m,"Taxa mensal (%)"),
                  "Meses", "Aporte mensal (R$)"]
        self.visible = (m not in (6,7), True, m < 6, m == 5)
        for i,(label, entry, _) in enumerate(self.fields):
            label.configure(text=labels[i])
            entry.master.pack_forget()
        for visible, (_,entry,_) in zip(self.visible, self.fields):
            if visible:
                entry.master.pack(side="left", expand=True, fill="x", padx=(0,6))
        extra = ("Parcelas no fim do mês. Arredondamento em centavos." if m < 2 else
                 "Aportes no fim do mês." if m == 5 else "")
        self.hint.configure(text=NOTE+" "+extra)
        self.view = 0
        self.compute()

    def compute(self):
        self.reset()
        args = [v.get() for _,_,v in self.fields]
        m = self.mode.current()
        try:
            self.result, self.rows = simulate(m, *args)
            if self.rows:
                self.comparison = [simulate(i, *args)[0] for i in (0,1)]
        except ValueError as exc:
            self.message.configure(text=str(exc))
            return
        self.data = [["Operação", self.mode.get()], [self.hint.cget("text")]]
        self.data += [[l.cget("text"), v.get().strip().replace(".",",")]
                      for active,(l,_,v) in zip(self.visible,self.fields) if active]
        self.data.extend(self.result)
        if self.rows:
            self.tabs.pack(fill="x", before=self.body, pady=(0,6))
            self.data.append(HEAD)
            widths = [65,145,145,145,145]
            for month, *values in self.rows:
                row = [month, *map(cash, values)]
                self.data.append(row)
                display = [month, *map(reais, row[1:])]
                for i in range(1,5):
                    widths[i] = max(widths[i], 18+10*len(display[i]))
                self.gridview.insert("", "end", values=display, tags=("odd" if month%2 else "even",))
            for name,width in zip(HEAD,widths):
                self.gridview.column(name,width=width,minwidth=width)
            self.gridview.yview_moveto(0)
        self.save.configure(state="normal")
        self.render_cards()
        self.show(self.view)

    def render_cards(self):
        c = self.c
        for child in self.cards.winfo_children():
            child.destroy()
        for k in range(4):
            self.cards.columnconfigure(k, weight=int(k<len(self.result)), uniform="cards" if k<len(self.result) else "")
        for i,(title, value) in enumerate(self.result):
            panel = tk.Frame(self.cards, bg=c["panel"], padx=10, pady=8)
            panel.grid(row=0, column=i, sticky="nsew", padx=(0,5))
            tk.Label(panel, text=title, bg=c["panel"], fg=c["muted"],
                     font=("TkDefaultFont",10)).pack(anchor="w")
            text = reais(value)
            amount = tk.Label(panel, text=text, bg=c["panel"], fg=c["fg"],
                              font=("TkDefaultFont",14,"bold"))
            amount.pack(anchor="w",fill="x")
            panel.bind("<Configure>", lambda e, w=amount, n=len(text):
                       w.configure(wraplength=max(120,e.width-22), anchor="w",
                                   font=("TkDefaultFont", max(8,min(14,int((e.width-20)/n))),"bold")))

    def show(self, index):
        self.view = index
        for child in self.body.winfo_children():
            child.pack_forget()
        if not self.rows:
            self.message.configure(text="Resultado disponível para exportação em CSV.")
            self.message.pack(expand=True)
            return
        for i,b in enumerate(self.switches):
            b.configure(bg=self.c["accent" if i==index else "key"],
                        fg="white" if i==index else self.c["fg"])
        if index == 0:
            self.table.pack(fill="both", expand=True)
        else:
            self.chart.pack(fill="both", expand=True)
            self.chart.after_idle(self.draw)

    def draw(self):
        cv, c = self.chart, self.c
        if not self.rows or not self.view or not cv.winfo_exists():
            return
        cv.delete("all")
        w,h = cv.winfo_width(),cv.winfo_height()
        if w < 100 or h < 60:
            return

        def text(x,y,s,anchor="w",bold=False):
            cv.create_text(x,y,text=s,anchor=anchor,fill=c["fg"],
                           font=("TkDefaultFont",10,"bold" if bold else "normal"))

        if self.view == 2:
            step = min(48,h/5)
            for j, label in enumerate(("Indicador","Price","SAC")):
                text((16,w*.61,w-22)[j],step/2,label,"e" if j else "w",True)
            for i, (price,sac) in enumerate(zip(*self.comparison)):
                y = (i+1.5)*step
                if not i%2:
                    cv.create_rectangle(0,y-step/2,w,y+step/2,fill=c["entry"],outline="")
                text(16,y,price[0])
                text(w*.61,y,reais(price[1]),"e",i==3)
                text(w-22,y,reais(sac[1]),"e",i==3)
            return
        n = len(self.rows)
        for j,(column,color) in enumerate(((4,"#229d86"),(2,"#d88734"),(3,"#538ad6"))):
            top = j*(h-25)/3
            bottom = (j+1)*(h-25)/3-6
            values = [row[column] for row in self.rows]
            low,high = min(values),max(values)
            text(12,(top+bottom)/2,HEAD[column],bold=True)
            left,right = 132,w-185
            points = []
            for i,v in enumerate(values):
                x = left+(right-left)*i/max(1,n-1)
                y = (top+bottom)/2 if low==high else bottom-4-(v-low)*(bottom-top-10)/(high-low)
                points.extend((x,y))
            cv.create_line(left,bottom,right,bottom,fill=c["key"])
            if n>1:
                cv.create_line(*points,fill=color,width=2)
            for x,y in (points[:2],points[-2:]):
                cv.create_oval(x-3,y-3,x+3,y+3,fill=color,outline="")
            text(w-10,top+12,reais(cash(high)),"e")
            if low!=high and bottom-top>38:
                text(w-10,bottom-10,reais(cash(low)),"e")
        text(132,h-13,"Mês 1")
        if n>1:
            text(w-185,h-13,f"Mês {n}","e")

    def export(self):
        path = filedialog.asksaveasfilename(parent=self.winfo_toplevel(), defaultextension=".csv",
            initialfile="urbanmind-financas.csv", filetypes=[("CSV","*.csv")])
        if path:
            try:
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    csv.writer(f, delimiter=";").writerows(self.data)
            except OSError as exc:
                messagebox.showerror("Falha ao salvar", str(exc), parent=self.winfo_toplevel())

"""UrbanMind Scientific Calculator — desktop GUI."""
import tkinter as tk
from tkinter import messagebox, ttk
from engine import evaluate, format_result, CalcError
from scientific_ui import Workbench

VERSION="0.3.0-dev"
DARK={"bg":"#111822","panel":"#1b2533","entry":"#0b121b","fg":"#e7edf4","muted":"#9aabbe","key":"#273749","num":"#34465a","accent":"#117d68","danger":"#853b48","active":"#456780"}
LIGHT={"bg":"#eaf0f5","panel":"#ffffff","entry":"#f5f8fa","fg":"#172638","muted":"#52667c","key":"#dce6ef","num":"#edf2f7","accent":"#117d68","danger":"#ad4350","active":"#bfd1e1"}
STANDARD_KEYS = [
    ["MC", "MR", "M+", "M−"],
    ["AC", "DEL", "%", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "−"],
    ["1", "2", "3", "+"],
    ["±", "0", ".", "="],
]
MODES = ("Padrão", "Científico")
KEYS=[
    ["MC","MR","M+","M−","AC","DEL"],
    ["sin","cos","tan","log","ln","√"],
    ["asin","acos","atan","x²","xʸ","x!"],
    ["("," )","π","e","exp","1/x"],
    ["7","8","9","÷","%","Abs"],
    ["4","5","6","×","Ans","±"],
    ["1","2","3","−","+","="],
    ["0",".","00"]
]
TOKENS={"√":"sqrt(","x²":"^2","xʸ":"^","x!":"fact(","1/x":"inv(","Abs":"abs(","sin":"sin(","cos":"cos(","tan":"tan(","asin":"asin(","acos":"acos(","atan":"atan(","log":"log(","ln":"ln(","exp":"exp("," )":")"}

class Calculator:
    def __init__(self, root):
        self.root=root
        self.mode = tk.StringVar(master=root, value=MODES[1])
        self.dark=True
        self.degrees=True
        self.memory=0.
        self.ans=0.
        self.completed=False
        self.history=[]
        self.expr=tk.StringVar()
        self.result=tk.StringVar(value="0")
        self.status=tk.StringVar(value="Pronto")
        root.title("UrbanMind Scientific Calculator • v"+VERSION)
        root.geometry("880x570")
        root.minsize(650,490)
        root.bind("<Return>",lambda e:self.calculate() or "break")
        root.bind("<KP_Enter>",lambda e:self.calculate() or "break")
        root.bind("<Escape>",lambda e:self.press("AC") or "break")
        self.render()
        root.bind("<F1>", lambda _: self.help_dialog())
        root.bind("<Control-q>", lambda _: root.destroy())

    def menus(self):
        bar = tk.Menu(self.root)
        self.root.config(menu=bar)
        def section(title):
            menu = tk.Menu(bar, tearoff=False)
            bar.add_cascade(label=title, menu=menu)
            return menu

        file = section("Arquivo")
        file.add_command(label="Nova conta", accelerator="Esc", command=lambda: self.press("AC"))
        file.add_separator()
        file.add_command(label="Sair", accelerator="Ctrl+Q", command=self.root.destroy)
        edit = section("Editar")
        for name, action, shortcut in [("Recortar","Cut","X"),("Copiar","Copy","C"),("Colar","Paste","V")]:
            edit.add_command(label=name, accelerator="Ctrl+"+shortcut,
                             command=lambda a=action: self.entry.event_generate("<<"+a+">>"))
        edit.add_separator()
        edit.add_command(label="Copiar resultado", command=self.copy)
        edit.add_command(label="Limpar histórico", command=self.clear_history)
        view = section("Exibir")
        for mode in MODES:
            view.add_radiobutton(label=mode, variable=self.mode, value=mode, command=self.render)
        view.add_separator()
        view.add_command(label="Tema claro" if self.dark else "Tema escuro", command=self.toggle_theme)
        tools = section("Ferramentas")
        tools.add_command(label="Calculadora financeira…", command=self.open_finance)
        tools.add_command(label="Estatística e gráficos", command=self.open_workbench)
        tools.add_command(label="Usar radianos" if self.degrees else "Usar graus", command=self.toggle_angle)
        tools.add_command(label="Limpar memória", command=lambda: self.press("MC"))
        help_menu = section("Ajuda")
        help_menu.add_command(label="Guia rápido", accelerator="F1", command=self.help_dialog)
        help_menu.add_command(label="Sobre a calculadora", command=self.about)

    def help_dialog(self):
        messagebox.showinfo("Guia rápido",
            "Alterne entre Padrão e Científico pelo menu Exibir.\n"
            "A troca muda apenas o teclado e mantém sua conta.\n"
            "Enter calcula e Esc limpa a expressão.\n"
            "Use ponto ou vírgula decimal, sem separar milhares.\n"
            "Exemplos em graus (DEG)\n"
            "  sin(30) + sqrt(144) = 12,5\n  200 × 10% = 20\n"
            "Use * para multiplicar e ^ para potências.\n"
            "Após =, x² eleva o resultado inteiro ao quadrado.\n"
            "Dê dois cliques no histórico para recuperar uma conta.",
            parent=self.root)

    def about(self):
        messagebox.showinfo("Sobre a calculadora",
            "UrbanMind Scientific Calculator\nVersão "+VERSION+
            "\n\n© 2026 UrbanMind AI Labs\nLicença MIT\n\n"
            "github.com/urbanmind-software/urbanmind-calculator", parent=self.root)

    def render(self):
        for child in self.root.winfo_children():
            if not isinstance(child, tk.Toplevel):
                child.destroy()
        self.menus()
        c=DARK if self.dark else LIGHT
        self.c=c
        self.root.configure(bg=c["bg"])
        def label(parent,text=None,variable=None,size=11,color=None,**kw):
            return tk.Label(parent,text=text,textvariable=variable,bg=c["bg"],fg=color or c["fg"],font=("TkDefaultFont",size),**kw)
        def btn(parent,text,action,bg=None,fg=None):
            return tk.Button(parent,text=text,command=action,relief="flat",bd=0,highlightthickness=0,bg=bg or c["key"],fg=fg or c["fg"],activebackground=c["active"],activeforeground=c["fg"],font=("TkDefaultFont",12),cursor="hand2",padx=8,pady=7)
        top=tk.Frame(self.root,bg=c["bg"])
        top.pack(fill="x",padx=18,pady=(15,8))
        label(top,"UrbanMind",size=18).pack(side="left")
        selector = ttk.Combobox(top, textvariable=self.mode, values=MODES,
                                width=11, state="readonly", takefocus=True)
        selector.pack(side="left", padx=10)
        selector.bind("<<ComboboxSelected>>", lambda event: self.render())
        standard = self.mode.get() == MODES[0]
        layout = STANDARD_KEYS if standard else KEYS
        btn(top,"Claro" if self.dark else "Escuro",self.toggle_theme).pack(side="right")
        btn(top,"Estatística e gráficos",self.open_workbench,c["accent"],"white").pack(side="right",padx=6)
        if not standard:
            btn(top,"DEG" if self.degrees else "RAD",self.toggle_angle).pack(side="right",padx=6)
        body=tk.Frame(self.root,bg=c["bg"]);body.pack(fill="both",expand=True,padx=18,pady=(0,16))
        body.columnconfigure(0,weight=3);body.columnconfigure(1,weight=2);body.rowconfigure(0,weight=1)
        left=tk.Frame(body,bg=c["bg"]);left.grid(row=0,column=0,sticky="nsew",padx=(0,12))
        display=tk.Frame(left,bg=c["entry"]);display.pack(fill="x",pady=(0,10))
        self.entry=tk.Entry(display,textvariable=self.expr,bg=c["entry"],fg=c["fg"],insertbackground=c["fg"],relief="flat",font=("TkDefaultFont",16),justify="right")
        self.entry.pack(fill="x",padx=12,pady=(12,2),ipady=5)
        self.entry.bind("<Key>",self.on_key)
        tk.Label(display,textvariable=self.result,bg=c["entry"],fg="#48bfa8" if self.dark else "#08715c",anchor="e",font=("TkDefaultFont",25),wraplength=430).pack(fill="x",padx=12,pady=(0,10))
        keys=tk.Frame(left,bg=c["bg"]);keys.pack(fill="both",expand=True)
        for col in range(len(layout[0])): keys.columnconfigure(col,weight=1,uniform="key")
        for i,row in enumerate(layout):
            keys.rowconfigure(i,weight=1,uniform="key")
            for j,k in enumerate(row):
                bcolor=c["accent"] if k=="=" else c["danger"] if k=="AC" else c["num"] if k.isdigit() or k=="." else c["key"]
                b=btn(keys,k.strip(),lambda k=k:self.press(k),bcolor,"#ffffff" if k in ("=","AC") else None)
                span=len(layout[0]) // len(row)
                b.grid(row=i,column=j*span,columnspan=span,sticky="nsew",padx=2,pady=2)
        label(left,variable=self.status,size=10,color=c["muted"],anchor="w").pack(fill="x",pady=(8,0))
        right=tk.Frame(body,bg=c["bg"]);right.grid(row=0,column=1,sticky="nsew")
        label(right,"Histórico",size=15).pack(anchor="w",pady=(0,8))
        hist=tk.Frame(right,bg=c["panel"]);hist.pack(fill="both",expand=True)
        sb=tk.Scrollbar(hist);sb.pack(side="right",fill="y")
        self.listbox=tk.Listbox(hist,bg=c["panel"],fg=c["fg"],selectbackground=c["accent"],selectforeground="white",relief="flat",highlightthickness=0,font=("TkDefaultFont",11),yscrollcommand=sb.set)
        self.listbox.pack(fill="both",expand=True,padx=6,pady=6);sb.configure(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>",self.restore)
        for entry in self.history:self.listbox.insert("end",entry[0]+"  =  "+entry[1])
        actions=tk.Frame(right,bg=c["bg"]);actions.pack(fill="x",pady=(8,0))
        btn(actions,"Copiar resultado",self.copy).pack(side="left",fill="x",expand=True,padx=(0,3))
        btn(actions,"Limpar",self.clear_history).pack(side="left",fill="x",expand=True,padx=(3,0))
        label(right,"Duplo clique para reutilizar uma expressão.",size=9,color=c["muted"],wraplength=260).pack(anchor="w",pady=(6,0))
        self.entry.focus_set()
        self.entry.icursor("end")
    def open_finance(self):
        from finance import FinanceWindow
        if not getattr(self, "finance", None) or not self.finance.winfo_exists():
            self.finance = FinanceWindow(self.root)
        self.finance.deiconify()
        self.finance.lift()
        self.finance.focus_set()

    def open_workbench(self):
        if getattr(self,"workbench",None) and self.workbench.win.winfo_exists():
            self.workbench.win.lift();self.workbench.win.focus_set()
        else:self.workbench=Workbench(self.root,self.c)
    def toggle_theme(self):
        self.dark=not self.dark;self.render()
    def toggle_angle(self):
        self.degrees=not self.degrees;self.status.set("Ângulos em "+("graus" if self.degrees else "radianos"));self.render()
    def on_key(self,event):
        if self.completed and event.char and (event.char.isdigit() or event.char.isalpha() or event.char in ".,("):
            self.expr.set("");self.completed=False
        elif event.char and event.char in "+-*/^%":
            self.completed=False
    def insert(self,token):
        if self.completed:
            if token not in ("+","−","×","÷","^","^2","%","*","/","-"): self.expr.set("")
            self.completed=False
        try:
            a,b=self.entry.index("sel.first"),self.entry.index("sel.last")
            self.entry.delete(a,b);self.entry.icursor(a)
        except tk.TclError: pass
        self.entry.insert("insert",token);self.entry.focus_set()
    def press(self,k):
        if k=="=": self.calculate()
        elif k=="AC": self.expr.set("");self.result.set("0");self.status.set("Pronto");self.completed=False
        elif k in ("x²","xʸ") and self.completed:
            self.expr.set("("+format_result(self.ans)+")"+TOKENS[k])
            self.completed=False
            self.entry.icursor("end")
            self.entry.focus_set()
        elif k=="DEL":
            self.completed=False
            try:self.entry.delete("sel.first","sel.last")
            except tk.TclError:
                pos=self.entry.index("insert")
                if pos:self.entry.delete(pos-1)
        elif k=="MC":self.memory=0.;self.status.set("Memória limpa")
        elif k=="MR":self.insert(format_result(self.memory))
        elif k in ("M+","M−"):
            try:
                value=evaluate(self.expr.get().replace(",", "."),self.degrees,self.ans)
                self.memory+=value if k=="M+" else -value
                self.status.set("Memória: "+format_result(self.memory))
            except CalcError as e:self.status.set(str(e))
        elif k=="±":self.expr.set("-("+self.expr.get()+")");self.entry.icursor("end");self.completed=False
        else:self.insert(TOKENS.get(k,k))
    def calculate(self):
        original=self.expr.get()
        try:
            value=evaluate(original.replace(",", "."),self.degrees,self.ans)
            self.ans=value
            result=format_result(value)
            self.result.set(result)
            self.expr.set(result);self.entry.icursor("end")
            self.history.insert(0,(original,result))
            self.history=self.history[:100]
            self.listbox.insert(0,original+"  =  "+result)
            if self.listbox.size()>100:self.listbox.delete(100,"end")
            self.status.set("Resultado calculado")
            self.completed=True
        except CalcError as e:
            self.status.set(str(e));self.result.set("Erro");self.completed=False
    def restore(self,event=None):
        selection=self.listbox.curselection()
        if selection:
            self.expr.set(self.history[selection[0]][0]);self.completed=False;self.entry.focus_set();self.entry.icursor("end")
    def copy(self):
        if self.result.get()!="Erro":
            self.root.clipboard_clear();self.root.clipboard_append(self.result.get());self.status.set("Resultado copiado")
    def clear_history(self):
        self.history.clear();self.listbox.delete(0,"end");self.status.set("Histórico limpo")

if __name__=="__main__":
    root=tk.Tk()
    Calculator(root)
    root.mainloop()

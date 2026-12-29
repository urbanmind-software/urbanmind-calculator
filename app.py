"""UrbanMind Calculator — desktop GUI."""
import tkinter as tk
import json
from pathlib import Path
from tkinter import messagebox, ttk
from engine import evaluate, format_result, CalcError
from scientific_ui import Workbench

VERSION="0.3.0-rc1"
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
MODES = ("Padrão", "Científica", "Financeira", "Estatística", "Gráficos")
PREFS = Path.home() / ".config" / "urbanmind-calculator" / "interface.json"


def preferences():
    try:
        data = json.loads(PREFS.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (ValueError, OSError):
        return {}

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

from desktop import Desktop

class Calculator(Desktop):
    def __init__(self, root):
        self.root=root
        pref = preferences()
        initial = pref.get("mode")
        self.mode = tk.StringVar(master=root, value=initial if initial in MODES else MODES[1])
        self.dark = pref.get("dark") is not False
        self.degrees = pref.get("degrees") is not False
        self.history_visible = tk.BooleanVar(master=root, value=pref.get("history") is not False)
        self.finance = self.workbench = None
        self.memory=0.
        self.ans=0.
        self.completed=False
        self.history=[]
        self.expr=tk.StringVar()
        self.result=tk.StringVar(value="0")
        self.status=tk.StringVar(value="Pronto")
        root.title("UrbanMind Calculator • v"+VERSION)
        root.geometry("990x675")
        root.minsize(760, 570)
        root.protocol("WM_DELETE_WINDOW", self.close)
        for key in ("<Return>", "<KP_Enter>"):
            root.bind(key, self.enter)
        root.bind("<Escape>", self.escape)
        for i, mode in enumerate(MODES, 1):
            root.bind(f"<Control-Key-{i}>", lambda e, m=mode: self.navigate(m))
        self.auto_path=PREFS.with_name("session.umcalc")
        self.setup(pref)
        self.menus()
        self.render()
        self.set_angle()
        if self.opt("theme")=="Sistema":
            self.theme_changed()
        if self.opt("restore") and self.auto_path.is_file():
            self.guarded(lambda:self.open_session(self.auto_path,automatic=True))

    def help_dialog(self):
        messagebox.showinfo("Guia rápido",
            "Use o seletor ou Ctrl+1 a Ctrl+5 para trocar de área.\n"
            "Estatística e Gráficos compartilham X e Y.\n"
            "Nos teclados, Enter calcula e Esc limpa a expressão.\n"
            "Use ponto ou vírgula decimal, sem separar milhares.\n"
            "Exemplos em graus (DEG)\n"
            "  sin(30) + sqrt(144) = 12,5\n  200 × 10% = 20\n"
            "Use * para multiplicar e ^ para potências.\n"
            "Após =, x² eleva o resultado inteiro ao quadrado.\n"
            "Dê dois cliques no histórico para recuperar uma conta.",
            parent=self.root)

    def about(self):
        messagebox.showinfo("Sobre a calculadora",
            "UrbanMind Calculator\nVersão "+VERSION+
            "\n\n© 2026 UrbanMind AI Labs\nLicença MIT\n\n"
            "github.com/urbanmind-software/urbanmind-calculator", parent=self.root)

    def close(self):
        if self.opt("confirm") and not messagebox.askyesno("Sair","Fechar a calculadora?",parent=self.root):
            return
        if self.opt("restore"):
            try:
                self.auto_path.parent.mkdir(parents=True,exist_ok=True)
                text=json.dumps(self.session_data(),ensure_ascii=False,allow_nan=False)
                if len(text.encode())>8000000:
                    raise ValueError("Sessão maior que 8 MB.")
                tmp=self.auto_path.with_suffix(".tmp")
                tmp.write_text(text,encoding="utf-8")
                tmp.replace(self.auto_path)
            except (ValueError,OSError) as exc:
                if not messagebox.askyesno("Sessão",f"{exc}\nSair sem salvar?",parent=self.root):
                    return
        self.save_preferences()
        self.root.destroy()

    def save_preferences(self):
        data = dict(mode=self.mode.get(), dark=self.dark, degrees=self.degrees is True,
                    history=self.history_visible.get())
        data.update({k:v.get() for k,v in self.settings_vars.items()})
        data["recent"]=self.recent
        if self.opt("persist"):
            data["operations"]=self.history
        try:
            PREFS.parent.mkdir(parents=True, exist_ok=True)
            temp = PREFS.with_suffix(".tmp")
            temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            temp.replace(PREFS)
        except OSError:
            messagebox.showwarning("Preferências", "Não foi possível salvar as preferências.", parent=self.root)

    def enter(self, event):
        if isinstance(event.widget, (ttk.Combobox, tk.Text, tk.Button, ttk.Button)):
            return
        mode = self.mode.get()
        if mode in MODES[:2]:
            self.calculate()
        elif mode == MODES[2]:
            self.finance.compute()
        elif mode == MODES[3]:
            self.workbench.calculate()
        else:
            self.workbench.generate()
        return "break"

    def escape(self, event):
        if self.full.get():
            self.full.set(False)
            self.toggle_window("-fullscreen",self.full)
            return "break"
        if self.mode.get() in MODES[:2] and event.widget is not self.selector:
            self.press("AC")
            return "break"

    def navigate(self, mode):
        self.mode.set(mode)
        self.switch_mode()
        return "break"

    def update_history(self):
        if self.history_visible.get():
            self.right.grid()
        else:
            self.right.grid_remove()
        self.body.columnconfigure(1, weight=2 if self.history_visible.get() else 0)

    def switch_mode(self, event=None):
        mode = self.mode.get()
        keyboard = mode in MODES[:2]
        if keyboard:
            page = self.body
            for name, pad in self.keypads.items():
                if name != mode:
                    pad.grid_remove()
            self.keypads[mode].grid(row=0, column=0, sticky="nsew")
            target = self.entry
        elif mode == MODES[2]:
            if self.finance is None:
                from finance import FinancePanel
                self.finance = FinancePanel(self.root, self.c)
            page = self.finance
            target = next(entry for visible, (_,entry,_) in zip(page.visible,page.fields) if visible)
        else:
            if self.workbench is None:
                self.workbench = Workbench(self.root, self.c)
            page = self.workbench.win
            self.workbench.show(mode == MODES[4])
            target = self.workbench.tx if mode == MODES[3] else self.workbench.plot_selector
        previous = getattr(self, "active_page", None)
        if previous is not page:
            if previous is not None and previous.winfo_exists():
                previous.pack_forget()
            padding = dict(padx=18, pady=(0,16)) if keyboard else {}
            page.pack(fill="both", expand=True, **padding)
            self.active_page = page
        state = "normal" if keyboard else "disabled"
        self.angle_button.configure(state=state)
        self.context()
        target.focus_set()

    def render(self):
        if hasattr(self, "body"):
            self.body.destroy()
        c=DARK if self.dark else LIGHT
        if self.opt("contrast"):
            c=dict(DARK,bg="black",entry="black",fg="white",muted="#ffff80",panel="#181818",key="#282828",num="#383838")
        self.footer.configure(bg=c["panel"],fg=c["fg"])
        self.c=c
        if getattr(self, "finance", None) and self.finance.winfo_exists():
            self.finance.apply_theme(c)
        if self.workbench is not None:
            self.workbench.apply_theme(c)
        self.root.configure(bg=c["bg"])
        def label(parent,text=None,variable=None,size=11,color=None,**kw):
            return tk.Label(parent,text=text,textvariable=variable,bg=c["bg"],fg=color or c["fg"],font=("TkDefaultFont",size),**kw)
        def btn(parent,text,action,bg=None,fg=None):
            return tk.Button(parent,text=text,command=action,relief="flat",bd=0,highlightthickness=0,bg=bg or c["key"],fg=fg or c["fg"],activebackground=c["active"],activeforeground=c["fg"],font=("TkDefaultFont",12),cursor="hand2",padx=8,pady=7)
        if not hasattr(self, "toolbar"):
            self.toolbar = tk.Frame(self.root)
            self.toolbar.pack(fill="x", padx=12, pady=(12, 8))
            self.brand = label(self.toolbar, "UrbanMind", size=16)
            self.brand.pack(side="left")
            self.selector = ttk.Combobox(self.toolbar, textvariable=self.mode, values=MODES,
                                         width=16, state="readonly", takefocus=True)
            self.selector.pack(side="left", padx=8)
            self.selector.bind("<<ComboboxSelected>>", self.switch_mode)
            self.theme_button = btn(self.toolbar, "", self.toggle_theme)
            self.theme_button.pack(side="right")
            self.angle_button = btn(self.toolbar, "DEG", self.toggle_angle)
            self.angle_button.pack(side="right", padx=5)
        self.toolbar.configure(bg=c["bg"])
        self.brand.configure(bg=c["bg"], fg=c["fg"])
        for button in (self.theme_button, self.angle_button):
            button.configure(bg=c["key"], fg=c["fg"], activebackground=c["active"],
                             activeforeground=c["fg"])
        self.theme_button.configure(text="Claro" if self.dark else "Escuro")
        self.angle_button.configure(text=self.opt("angle"))
        self.body = body = tk.Frame(self.root, bg=c["bg"])
        body.columnconfigure(0,weight=3);body.columnconfigure(1,weight=2);body.rowconfigure(0,weight=1)
        left=tk.Frame(body,bg=c["bg"]);left.grid(row=0,column=0,sticky="nsew",padx=(0,12))
        display=tk.Frame(left,bg=c["entry"]);display.pack(fill="x",pady=(0,10))
        self.entry=tk.Entry(display,textvariable=self.expr,bg=c["entry"],fg=c["fg"],insertbackground=c["fg"],relief="flat",font=("TkDefaultFont",16),justify="right")
        self.entry.pack(fill="x",padx=12,pady=(12,2),ipady=5)
        self.entry.bind("<Key>",self.on_key)
        tk.Label(display,textvariable=self.result,bg=c["entry"],fg="#48bfa8" if self.dark else "#08715c",anchor="e",font=("TkDefaultFont",25),wraplength=430).pack(fill="x",padx=12,pady=(0,10))
        holder = tk.Frame(left, bg=c["bg"])
        holder.pack(fill="both", expand=True)
        holder.grid_propagate(False)
        holder.rowconfigure(0, weight=1)
        holder.columnconfigure(0, weight=1)
        self.keypads = {}
        for mode, layout in zip(MODES, (STANDARD_KEYS, KEYS)):
            keys = self.keypads[mode] = tk.Frame(holder, bg=c["bg"])
            for col in range(len(layout[0])): keys.columnconfigure(col,weight=1,uniform="key")
            for i,row in enumerate(layout):
                keys.rowconfigure(i,weight=1,uniform="key")
                for j,k in enumerate(row):
                    bcolor=c["accent"] if k=="=" else c["danger"] if k=="AC" else c["num"] if k.isdigit() or k=="." else c["key"]
                    b=btn(keys,k.strip(),lambda k=k:self.press(k),bcolor,"#ffffff" if k in ("=","AC") else None)
                    span=len(layout[0]) // len(row)
                    b.grid(row=i,column=j*span,columnspan=span,sticky="nsew",padx=2,pady=2)

        self.right=right=tk.Frame(body,bg=c["bg"]);right.grid(row=0,column=1,sticky="nsew")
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
        self.entry.icursor("end")
        self.update_history()
        self.switch_mode()

    def toggle_theme(self):
        self.settings_vars["theme"].set("Claro" if self.dark else "Escuro")
        self.theme_changed()

    def toggle_angle(self):
        modes=("DEG","RAD","GRAD")
        self.settings_vars["angle"].set(modes[(modes.index(self.opt("angle"))+1)%3])
        self.set_angle()

    def on_key(self,event):
        if event.state & 4:
            return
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
            self.result.set(self.formatted(value))
            self.expr.set(result);self.entry.icursor("end")
            self.history.insert(0,(original,result))
            self.history=self.history[:self.opt("limit")]
            self.listbox.insert(0,original+"  =  "+result)
            if self.listbox.size()>self.opt("limit"):self.listbox.delete(self.opt("limit"),"end")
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
        if self.opt("persist"):self.save_preferences()

if __name__=="__main__":
    root=tk.Tk()
    Calculator(root)
    root.mainloop()

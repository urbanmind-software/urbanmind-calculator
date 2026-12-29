"""Desktop navigation, sessions and printable reports."""
import csv
from decimal import Decimal, localcontext, ROUND_HALF_EVEN, ROUND_HALF_UP, ROUND_DOWN
import json
import math
import tempfile
import webbrowser
from html import escape
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from utilities import TOOLS, tool

REPO="https://github.com/urbanmind-software/urbanmind-calculator"
MODES=("Padrão","Científica","Financeira","Estatística","Gráficos")
LICENCE = 'MIT License\n\nCopyright (c) 2026 UrbanMind AI Labs\n\nPermission is hereby granted, free of charge, to any person obtaining a copy\nof this software and associated documentation files (the "Software"), to deal\nin the Software without restriction, including without limitation the rights\nto use, copy, modify, merge, publish, distribute, sublicense, and/or sell\ncopies of the Software, and to permit persons to whom the Software is\nfurnished to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR\nIMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,\nFITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE\nAUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER\nLIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,\nOUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.\n'
GUIDE="""Escolha a área no seletor do topo ou no menu Exibir.

Padrão e Científica
Use ponto ou vírgula decimal, sem separadores de milhares. Enter calcula. Esc limpa. Em somas e subtrações, a porcentagem usa o subtotal. Por exemplo, 100 − 10% = 90 e 100 − 10% − 10% = 81. Isolada, 10% vale 0,1. O ajuste de casas decimais muda a exibição. Os cálculos científicos usam ponto flutuante.

Financeira
Escolha a operação e informe os campos ativos. Os empréstimos usam taxa mensal e prestações no fim do mês. Aportes também ocorrem no fim do mês. A simulação exclui tarifas, seguros e impostos.

Estatística e Gráficos
Insira X e Y em Estatística ou importe CSV. Para vírgula decimal, marque a opção e separe valores por ponto e vírgula. Calcule e selecione Gráficos. Gere o gráfico novamente após mudar os dados. As funções do gráfico usam radianos.

Arquivos
Salvar cria uma sessão .umcalc em texto JSON com os dados de entrada das áreas abertas. A sessão contém dados pessoais se você os digitou. O histórico só é guardado nas preferências quando autorizado. CSV exporta resultados. Para PDF, abra a prévia e selecione Salvar como PDF na janela de impressão do navegador.

As ferramentas auxiliares usam janelas próprias. O câmbio usa a taxa digitada. Feche normalmente para salvar as preferências."""
REFERENCE="""sin, cos, tan • funções trigonométricas na unidade selecionada
asin, acos, atan • funções inversas
sqrt • raiz quadrada
ln, log • logaritmos natural e decimal
exp • exponencial de base e
abs • módulo
inv • inverso
fact • fatorial de inteiro de 0 a 170
Ans • último resultado
pi, e • constantes

Exemplos
sin(30) em graus = 0,5
sqrt(144) + 2^3 = 20
200 × 10% = 20
fact(5) = 120"""
FORMULAS="""Área do círculo = πr²
Hipotenusa = √(a² + b²)
Juros simples • M = C(1 + i n)
Juros compostos • M = C(1 + i)ⁿ
Taxa anual efetiva = (1 + taxa mensal)¹² − 1
Média = soma dos valores / quantidade
Variância amostral = Σ(x − média)² / (n − 1)
As taxas nas fórmulas são frações. Exemplo: 1% = 0,01."""
CONSTANTS="""π ≈ 3,141592653589793
e ≈ 2,718281828459045
φ ≈ 1,618033988749895
Velocidade da luz no vácuo = 299 792 458 m/s
Constante de Planck = 6,62607015 × 10⁻³⁴ J·s
Carga elementar = 1,602176634 × 10⁻¹⁹ C"""


def vector(canvas):
    width,height=canvas.winfo_width(),canvas.winfo_height()
    if width<250 or height<180:
        raise ValueError("Amplie a janela e gere o gráfico.")
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
           f'<rect width="100%" height="100%" fill="{canvas.cget("bg")}"/>']
    for item in canvas.find_all():
        kind=canvas.type(item)
        coords=canvas.coords(item)
        x,y=coords[:2]
        get=lambda k:canvas.itemcget(item,k)
        color=get("fill") or "none"
        if kind=="text":
            anchor={"w":"start","e":"end"}.get(get("anchor"),"middle")
            parts.append(f'<text x="{x}" y="{y+4}" fill="{color}" text-anchor="{anchor}" font-size="12" font-family="sans-serif">{escape(get("text"))}</text>')
        elif kind=="line":
            points=" ".join(map(str,coords))
            parts.append(f'<polyline points="{points}" stroke="{color}" stroke-width="{get("width")}" fill="none"/>')
        elif kind in ("rectangle","oval"):
            u,v=coords[2:]
            attrs=f'fill="{color}" stroke="{get("outline") or "none"}"'
            if kind=="rectangle":
                parts.append(f'<rect x="{x}" y="{y}" width="{u-x}" height="{v-y}" {attrs}/>')
            else:
                parts.append(f'<ellipse cx="{(x+u)/2}" cy="{(y+v)/2}" rx="{abs(u-x)/2}" ry="{abs(v-y)/2}" {attrs}/>')
    return "".join(parts)+"</svg>"


def report(mode,rows,svg=""):
    html="""<!doctype html><meta charset="utf-8"><title>UrbanMind Calculator</title>
<style>body{font:15px system-ui;color:#162735;margin:5%}h1{color:#08715c}td{padding:6px;border-bottom:1px solid #ddd}table{border-collapse:collapse;width:100%}td+td{text-align:right}tr{break-inside:avoid}svg{width:100%;max-height:62vh}button{padding:10px}@media print{button{display:none}}</style>
<button onclick="window.print()">Imprimir ou salvar como PDF</button>
<h1>UrbanMind Calculator</h1>"""
    return html+"<h2>"+escape(mode)+"</h2>"+svg+"<table>"+"".join(
        "<tr>"+"".join("<td>"+escape(str(v))+"</td>" for v in row)+"</tr>" for row in rows)+"</table>"


def graph_rows(graph):
    kind,a,b=graph
    if kind=="hist":
        return [("Início","Fim","Frequência")]+list(zip(a,a[1:],b))
    if kind=="box":
        return list(zip(("Limite inferior","Q1","Mediana","Q3","Limite superior"),a[:5]))+[("Atípico",v) for v in a[5]]
    return [("X","Y")]+list(a)


def safe_cell(value):
    s=str(value)
    if s.lstrip().startswith(("=","+","-","@")):
        try:
            float(s.replace(",","."))
        except ValueError:
            return "'"+s
    return s


def validate(data):
    if not isinstance(data,dict) or data.get("urbanmind")!=1 or data.get("mode") not in MODES:
        raise ValueError("Sessão UrbanMind inválida.")
    for key in ("expr","x","y","function","xmin","xmax","bins","kind","p"):
        if not isinstance(data.get(key,""),str):
            raise ValueError("Campo inválido.")
    if data.get("kind","Histograma") not in ("Histograma","Boxplot","Dispersão X/Y","Função matemática"):
        raise ValueError("Gráfico inválido.")
    for key in ("ans","memory"):
        if type(data.get(key)) not in (int,float) or not math.isfinite(data[key]):
            raise ValueError("Valor inválido.")
    if "finance" in data:
        f=data["finance"]
        if not isinstance(f,list) or len(f)!=5 or type(f[0])!=int or not 0<=f[0]<10 or not all(isinstance(v,str) for v in f[1:]):
            raise ValueError("Dados financeiros inválidos.")
    return data


class Desktop:
    def setup(self,pref):
        self.session=None
        self.recent=[s for s in pref.get("recent",[]) if isinstance(s,str)][:6] if isinstance(pref.get("recent"),list) else []
        self.undo_stack=[]
        self.redo_stack=[]
        self.before=""
        self.replaying=False
        self.expr.trace_add("write",self.record)
        self.full=tk.BooleanVar(self.root,False)
        self.topmost=tk.BooleanVar(self.root,False)
        self.settings_vars={}
        self.defaults=dict(show_status=True,show_memory=False,confirm=False,persist=False,
                        contrast=False,format="Auto",separator=".",limit=100,angle="DEG" if self.degrees else "RAD",
                        restore=False,rounding="Par mais próximo",zoom=100,start="Última",language="PT",group=False,theme="Escuro" if self.dark else "Claro")

        for k,v in self.defaults.items():
            val=pref.get(k,v)
            if k=="angle" and val not in ("DEG","RAD","GRAD"): val="DEG"
            if type(val)!=type(v):
                val=v
            var={bool:tk.BooleanVar,int:tk.IntVar,str:tk.StringVar}[type(v)]
            self.settings_vars[k]=var(self.root,val)
        self.defaults.update(theme="Escuro",angle="DEG")
        self.scale=float(self.root.tk.call("tk","scaling"))
        self.apply_zoom()
        if self.opt("start") in MODES:
            self.mode.set(self.opt("start"))
        if self.opt("persist") and isinstance(pref.get("operations"),list):
            self.history=[tuple(row) for row in pref["operations"] if isinstance(row,list) and len(row)==2 and all(isinstance(x,str) for x in row)][:self.opt("limit")]
        self.info=tk.StringVar(self.root)
        self.footer=tk.Label(self.root,textvariable=self.info,anchor="w",padx=14,pady=4)
        self.folder=tempfile.TemporaryDirectory(prefix="urbanmind-")
        self.last_field=None
        self.root.bind("<FocusIn>",self.remember,add="+")
        self.status.trace_add("write",lambda *_: self.refresh_footer())
        self.refresh_footer()

    def opt(self,name):
        return self.settings_vars[name].get()

    def remember(self,event):
        if isinstance(event.widget,(tk.Entry,tk.Text,ttk.Entry)) and not isinstance(event.widget,ttk.Combobox):
            self.last_field=event.widget

    def refresh_footer(self):
        message=self.mode.get()
        if self.mode.get() in MODES[:2]:
            message+="    "+self.status.get()
        if self.opt("show_memory"):
            message+=f"     M = {self.memory:.12g}"
        self.info.set(message if self.opt("show_status") else f"M = {self.memory:.12g}")
        if self.opt("show_status") or self.opt("show_memory"):
            if not self.footer.winfo_manager():
                self.footer.pack(side="bottom",fill="x",before=self.toolbar) if hasattr(self,"toolbar") else self.footer.pack(side="bottom",fill="x")
        else:
            self.footer.pack_forget()

    def record(self,*_):
        after=self.expr.get()
        if not self.replaying and after!=self.before:
            self.undo_stack=(self.undo_stack+[self.before])[-150:]
            self.redo_stack.clear()
        self.before=after

    def field(self):
        w=self.last_field
        if w is not None and w.winfo_exists() and w.winfo_ismapped():
            return w
        return self.entry if self.mode.get() in MODES[:2] else None

    def edit_field(self,action):
        w=self.field()
        if w is None:
            return
        w.focus_set()
        if action=="SelectAll":
            if isinstance(w,tk.Text):
                w.tag_add("sel","1.0","end-1c")
            else:
                w.selection_range(0,"end")
        elif action in ("Undo","Redo") and w is self.entry:
            a,b=self.undo_stack,self.redo_stack
            if action=="Redo":
                a,b=b,a
            if a:
                b.append(self.expr.get())
                self.replaying=True
                self.expr.set(a.pop())
                self.replaying=False
                self.completed=False
                self.entry.icursor("end")
        else:
            w.event_generate("<<"+action+">>")

    def session_data(self):
        d=dict(urbanmind=1,mode=self.mode.get(),expr=self.expr.get(),memory=self.memory,
               ans=self.ans,angle=self.opt("angle"))
        if self.finance:
            d["finance"]=[self.finance.mode.current()]+[v.get() for _,_,v in self.finance.fields]
        w=self.workbench
        if w:
            d.update(x=w.tx.get("1.0","end-1c"),y=w.ty.get("1.0","end-1c"),comma=w.comma.get())
            d.update({key:getattr(w,key).get() for key in ("p","kind","bins","function","xmin","xmax")})
        return d

    def save_session(self,ask=False):
        path=None if ask else self.session
        if not path:
            path=filedialog.asksaveasfilename(parent=self.root,defaultextension=".umcalc",
                filetypes=[("UrbanMind","*.umcalc")])
        if path:
            text=json.dumps(self.session_data(),ensure_ascii=False,allow_nan=False)
            if len(text.encode())>8000000:
                raise ValueError("Sessão maior que 8 MB.")
            Path(path).write_text(text,encoding="utf-8")
            self.track(path)
            self.status.set("Sessão salva.")

    def track(self,path):
        self.session=str(path)
        self.recent=([str(path)]+[x for x in self.recent if x!=str(path)])[:6]
        self.update_recent()

    def clear_recent(self):
        self.recent=[]
        self.update_recent()
        self.save_preferences()

    def open_session(self,path=None,automatic=False):
        if not path:
            path=filedialog.askopenfilename(parent=self.root,filetypes=[("UrbanMind","*.umcalc")])
        if not path:
            return
        if Path(path).stat().st_size>8000000:
            raise ValueError("Sessão maior que 8 MB.")
        d=validate(json.loads(Path(path).read_text(encoding="utf-8")))
        if not automatic and not messagebox.askyesno("Abrir sessão","Substituir as entradas atuais pelos dados salvos?",parent=self.root):
            return
        self.expr.set(d.get("expr",""))
        self.completed=False
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.ans,self.memory=d["ans"],d["memory"]
        self.result.set(self.formatted(self.ans))
        if d.get("angle") in ("DEG","RAD","GRAD"):
            self.settings_vars["angle"].set(d["angle"])
            self.set_angle()
        if self.finance or "finance" in d:
            self.navigate(MODES[2])
            f=d.get("finance",[0,"10000","1","12","100"])
            self.finance.mode.current(f[0])
            for (_,_,var),v in zip(self.finance.fields,f[1:]):
                var.set(v)
            self.finance.configure_fields()
        if self.workbench or "x" in d:
            self.navigate(MODES[3])
            w=self.workbench
            w.clear()
            w.comma.set(bool(d.get("comma")))
            w.tx.insert("1.0",d.get("x",""))
            w.ty.insert("1.0",d.get("y",""))
            for key,default in dict(p="95",kind="Histograma",bins="10",function="x^2",xmin="-10",xmax="10").items():
                getattr(w,key).set(d.get(key,default))
        self.navigate(d["mode"])
        if not automatic:
            self.track(path)
        self.status.set("Sessão aberta.")

    def output(self):
        mode=self.mode.get()
        if mode in MODES[:2]:
            if not self.history:
                raise ValueError("Calcule uma expressão primeiro.")
            return [("Expressão","Resultado")]+self.history
        if mode==MODES[2] and self.finance.data:
            return self.finance.data
        if mode==MODES[3] and self.workbench.results:
            return [("Indicador","X / modelo","Y")]+self.workbench.results
        if mode==MODES[4] and self.workbench.graph:
            return graph_rows(self.workbench.graph)
        raise ValueError("Calcule os resultados ou gere um gráfico primeiro.")

    def export(self,kind):
        if kind=="copy" and self.mode.get() in MODES[:2]:
            self.copy()
            return
        rows=self.output()
        graphics=self.mode.get()==MODES[4]
        if kind=="copy":
            text=self.result.get() if self.mode.get() in MODES[:2] else "\n".join("\t".join(map(str,row)) for row in rows)
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            return
        if kind=="print":
            html=report(self.mode.get(),rows[:1] if graphics else rows,vector(self.workbench.canvas) if graphics else "")
            path=Path(self.folder.name)/"relatorio.html"
            path.write_text(html,encoding="utf-8")
            self.visit(path.as_uri())
            return
        name=filedialog.asksaveasfilename(parent=self.root,defaultextension="."+kind,filetypes=[(kind.upper(),"*."+kind)])
        if name:
            if kind=="svg":
                Path(name).write_text(vector(self.workbench.canvas),encoding="utf-8")
            else:
                with open(name,"w",encoding="utf-8-sig",newline="") as f:
                    csv.writer(f,delimiter=";").writerows([safe_cell(x) for x in r] for r in rows)

    def visit(self,url):
        if not webbrowser.open(url):
            messagebox.showinfo("Abrir no navegador",url,parent=self.root)

    def formatted(self,v):
        f=self.opt("format")
        spec={"Auto":".15g","Científica":".8e","2 casas":".2f","4 casas":".4f","8 casas":".8f"}.get(f,".15g")
        if spec.endswith("f"):
            with localcontext() as ctx:
                ctx.prec=340
                how={"Truncar":ROUND_DOWN,"Meio para cima":ROUND_HALF_UP}.get(
                    self.opt("rounding"),ROUND_HALF_EVEN)
                v=Decimal(str(v)).quantize(Decimal(1).scaleb(-int(spec[1])),rounding=how)
        text=format(v,("," if self.opt("group") else "")+spec)
        return text.translate(str.maketrans(".,",",.")) if self.opt("separator")=="," else text

    def format_changed(self):
        if self.result.get()!="Erro":
            self.result.set(self.formatted(self.ans))

    def set_angle(self):
        a=self.opt("angle")
        self.degrees="grad" if a=="GRAD" else a=="DEG"
        self.angle_button.configure(text=a)
        self.status.set("Unidade angular • "+a)

    def apply_zoom(self,step=0):
        value=max(80,min(150,self.opt("zoom")+step))
        self.settings_vars["zoom"].set(value)
        self.root.tk.call("tk","scaling",self.scale*value/100)
        if hasattr(self,"toolbar"):
            self.render()
            def redraw(w):
                if isinstance(w,tk.Toplevel):
                    return
                if "font" in w.keys() and w.cget("font"):
                    w.configure(font=w.cget("font"))
                for item in w.winfo_children():
                    redraw(item)
            redraw(self.root)

    def toggle_window(self,key,var):
        self.root.attributes(key,var.get())

    def theme_changed(self):
        t=self.opt("theme")
        if t=="Sistema":
            import os
            import subprocess
            import sys
            try:
                if sys.platform.startswith("linux"):
                    setting=subprocess.check_output(["gsettings","get","org.gnome.desktop.interface","color-scheme"],timeout=2,text=True)
                    self.dark="dark" in setting
                elif os.name=="nt":
                    import winreg
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
                        self.dark=not winreg.QueryValueEx(key,"AppsUseLightTheme")[0]
                else:
                    raise OSError()
            except (OSError,subprocess.SubprocessError):
                self.settings_vars["theme"].set("Escuro" if self.dark else "Claro")
                messagebox.showinfo("Tema","Não foi possível ler o tema do sistema.",parent=self.root)
        else:
            self.dark=t=="Escuro"
        self.render()

    def limit_history(self):
        self.history=self.history[:self.opt("limit")]
        self.listbox.delete(self.opt("limit"),"end")

    def restore_option(self):
        if self.opt("restore") and not messagebox.askyesno("Restaurar sessão",
                "Ao sair, guardar as entradas (inclusive dados financeiros e estatísticos) em arquivo local sem criptografia?",parent=self.root):
            self.settings_vars["restore"].set(False)
        if not self.opt("restore"):
            self.auto_path.unlink(missing_ok=True)
        self.save_preferences()

    def privacy(self):
        self.save_preferences()

    def reset_options(self):
        if not messagebox.askyesno("Configurações","Restaurar preferências? O histórico salvo em disco será removido.",parent=self.root):
            return
        for k,v in self.defaults.items():
            self.settings_vars[k].set(v)
        self.history_visible.set(True)
        self.recent=[]
        self.update_recent()
        self.set_angle()
        self.dark=True
        self.apply_zoom()
        self.limit_history()
        self.auto_path.unlink(missing_ok=True)
        self.format_changed()
        self.refresh_footer()
        self.save_preferences()
        self.translate()

    def info_window(self,title,text):
        win=tk.Toplevel(self.root)
        win.title(title)
        win.transient(self.root)
        scroll=ttk.Scrollbar(win)
        scroll.pack(side="right",fill="y")
        box=tk.Text(win,width=68,height=20,wrap="word",padx=18,pady=14,
            bg=self.c["entry"],fg=self.c["fg"],yscrollcommand=scroll.set)
        scroll.configure(command=box.yview)
        box.pack(fill="both",expand=True)
        box.insert("end",text)
        box.configure(state="disabled")
        win.bind("<Escape>",lambda e:win.destroy())

    def guarded(self,fn):
        try:
            fn()
        except (OSError,ValueError,ArithmeticError,tk.TclError,RecursionError) as exc:
            messagebox.showerror("UrbanMind Calculator",str(exc),parent=self.root)
        return "break"

    def update_recent(self):
        menu=self.recent_menu
        menu.delete(0,"end")
        for path in self.recent:
            menu.add_command(label=path,command=lambda p=path:self.guarded(lambda:self.open_session(p)))
        if not self.recent:
            menu.add_command(label="—",state="disabled")

    def menus(self):
        bar=self.menubar=tk.Menu(self.root,tearoff=False)
        self.root.configure(menu=bar)
        self.contexts=[]
        self.translations=[]
        self.keys=[]
        def label(m,s):
            self.translations.append((m,m.index("end"),s.split("|")))
        def section(m,s):
            sub=tk.Menu(m,tearoff=False)
            m.add_cascade(label=s.split("|")[0],menu=sub)
            label(m,s)
            return sub
        def cmd(m,s,fn,key="",modes=MODES,var=None):
            def go():
                if self.mode.get() in modes:
                    return self.guarded(fn)
                return "break"
            args=dict(label=s.split("|")[0],command=go,accelerator=key.replace("equal","+").replace("minus","−"))
            if var is None:
                m.add_command(**args)
            else:
                m.add_checkbutton(variable=var,**args)
            label(m,s)
            idx=m.index("end")
            self.contexts.append((m,idx,modes))
            if key:
                self.keys.append((key,s.split("|")[0]))
                if key not in ("Ctrl+X","Ctrl+C","Ctrl+V","Esc"):
                    seq=key.replace("Ctrl","Control").replace("+","-")
                    if seq[-1].isalpha() and "Shift" not in seq:
                        seq=seq[:-1]+seq[-1].lower()
                    if seq=="Control-0": seq="Control-Key-0"
                    def shortcut(e):
                        if self.mode.get() not in modes:
                            return
                        if var is not None:
                            var.set(not var.get())
                        return go()
                    self.root.bind("<"+seq+">",shortcut)
            return idx
        def options(m,title,name,items,fn=lambda:None):
            sub=section(m,title)
            for item in items:
                sub.add_radiobutton(label=str(item),value=item,variable=self.settings_vars[name],
                                    command=lambda:self.guarded(fn))
        def note(m,title,body):
            cmd(m,title,lambda:self.info_window(title.split("|")[0],body))
        keyboard=MODES[:2]
        data=MODES[3:]
        self.files=file=section(bar,"Arquivo|File|Archivo")
        cmd(file,"Nova operação|New calculation|Nueva operación",lambda:self.press("AC"),"Ctrl+N",keyboard)
        cmd(file,"Abrir sessão…|Open session…|Abrir sesión…",self.open_session,"Ctrl+O")
        self.recent_menu=section(file,"Abrir recentes|Open recent|Abrir recientes")
        self.update_recent()
        file.add_separator()
        cmd(file,"Salvar sessão|Save session|Guardar sesión",self.save_session,"Ctrl+S")
        cmd(file,"Salvar como…|Save as…|Guardar como…",lambda:self.save_session(True),"Ctrl+Shift+S")
        file.add_separator()
        cmd(file,"Importar CSV…|Import CSV…|Importar CSV…",lambda:self.workbench.import_csv(),"Ctrl+I",data)
        self.export_indices=[]
        cmd(file,"Exportar CSV…|Export CSV…|Exportar CSV…",lambda:self.export("csv"),"Ctrl+E")
        self.export_indices.append(file.index("end"))
        cmd(file,"Exportar gráfico SVG…|Export SVG…|Exportar SVG…",lambda:self.export("svg"),"",MODES[4:])
        self.export_indices.append(file.index("end"))
        cmd(file,"Imprimir ou salvar PDF…|Print or save PDF…|Imprimir o guardar PDF…",lambda:self.export("print"),"Ctrl+P")
        self.export_indices.append(file.index("end"))
        file.configure(postcommand=self.context)
        file.add_separator()
        cmd(file,"Sair|Quit|Salir",self.close,"Ctrl+Q")
        edit=section(bar,"Editar|Edit|Editar")
        for name,action,k in [("Desfazer|Undo|Deshacer","Undo","Z"),("Refazer|Redo|Rehacer","Redo","Y"),
            ("Recortar|Cut|Cortar","Cut","X"),("Copiar|Copy|Copiar","Copy","C"),
            ("Colar|Paste|Pegar","Paste","V"),("Selecionar tudo|Select all|Seleccionar todo","SelectAll","A")]:
            cmd(edit,name,lambda a=action:self.edit_field(a),"Ctrl+"+k,keyboard+(MODES[3],) if k in "ZY" else MODES)
        edit.add_separator()
        cmd(edit,"Copiar resultado|Copy result|Copiar resultado",lambda:self.export("copy"),"Ctrl+Shift+C",MODES[:4])
        cmd(edit,"Limpar operação|Clear calculation|Borrar operación",lambda:self.press("AC"),"Esc",keyboard)
        cmd(edit,"Limpar histórico|Clear history|Borrar historial",self.clear_history,"",keyboard)
        cmd(edit,"Limpar memória|Clear memory|Borrar memoria",lambda:self.press("MC"),"",keyboard)
        view=section(bar,"Exibir|View|Ver")
        for i,s in enumerate(["Padrão|Standard|Estándar","Científica|Scientific|Científica","Financeira|Financial|Financiera","Estatística|Statistics|Estadística","Gráficos|Graphs|Gráficos"]):
            view.add_radiobutton(label=s.split("|")[0],accelerator=f"Ctrl+{i+1}",variable=self.mode,value=MODES[i],command=self.switch_mode)
            label(view,s)
        view.add_separator()
        cmd(view,"Histórico|History|Historial",self.update_history,"Ctrl+H",keyboard,self.history_visible)
        cmd(view,"Memória|Memory|Memoria",self.refresh_footer,"Ctrl+M",keyboard,self.settings_vars["show_memory"])
        cmd(view,"Barra de status|Status bar|Barra de estado",self.refresh_footer,var=self.settings_vars["show_status"])
        view.add_separator()
        cmd(view,"Ampliar|Zoom in|Ampliar",lambda:self.apply_zoom(10),"Ctrl+equal")
        self.root.bind("<Control-plus>",lambda e:self.guarded(lambda:self.apply_zoom(10)))
        cmd(view,"Reduzir|Zoom out|Reducir",lambda:self.apply_zoom(-10),"Ctrl+minus")
        cmd(view,"Restaurar zoom|Reset zoom|Restablecer zoom",lambda:self.apply_zoom(100-self.opt("zoom")),"Ctrl+0")
        cmd(view,"Tela cheia|Full screen|Pantalla completa",lambda:self.toggle_window("-fullscreen",self.full),"F11",var=self.full)
        cmd(view,"Sempre visível|Always on top|Siempre visible",lambda:self.toggle_window("-topmost",self.topmost),var=self.topmost)
        tools=section(bar,"Ferramentas|Tools|Herramientas")
        for i in range(len(TOOLS)):
            en=["Units","Currency (manual)","Dates","Percentages","Proportions","Equations","Matrices","Random numbers"][i]
            es=["Unidades","Divisas (manual)","Fechas","Porcentajes","Regla de tres","Ecuaciones","Matrices","Números aleatorios"][i]
            cmd(tools,TOOLS[i][0]+"|"+en+"|"+es,lambda j=i:tool(self.root,j))
        tools.add_separator()
        note(tools,"Constantes matemáticas e físicas|Constants|Constantes",CONSTANTS)
        note(tools,"Tabela de fórmulas|Formulas|Fórmulas",FORMULAS)
        settings=section(bar,"Configurações|Settings|Configuración")
        options(settings,"Idioma dos menus|Menu language|Idioma del menú","language",["PT","EN","ES"],self.translate)
        options(settings,"Modo inicial|Startup mode|Modo inicial","start",["Última",*MODES])
        cmd(settings,"Restaurar sessão ao abrir|Restore session on startup|Restaurar sesión al iniciar",self.restore_option,var=self.settings_vars["restore"])
        options(settings,"Tema|Theme|Tema","theme",["Claro","Escuro","Sistema"],self.theme_changed)
        cmd(settings,"Alto contraste|High contrast|Alto contraste",self.render,var=self.settings_vars["contrast"])
        options(settings,"Resultado • exibição|Result format|Formato del resultado","format",["Auto","2 casas","4 casas","8 casas","Científica"],self.format_changed)
        options(settings,"Arredondamento • casas fixas|Rounding • fixed decimals|Redondeo • decimales fijos","rounding",["Par mais próximo","Meio para cima","Truncar"],self.format_changed)
        options(settings,"Separador decimal|Decimal separator|Separador decimal","separator",[".",","],self.format_changed)
        cmd(settings,"Agrupar milhares|Group thousands|Agrupar miles",self.format_changed,var=self.settings_vars["group"])
        options(settings,"Ângulos|Angles|Ángulos","angle",["DEG","RAD","GRAD"],self.set_angle)
        options(settings,"Limite do histórico|History limit|Límite del historial","limit",[25,50,100,250,500],self.limit_history)
        cmd(settings,"Guardar histórico no disco|Save history on disk|Guardar historial en disco",self.privacy,var=self.settings_vars["persist"])
        cmd(settings,"Confirmar saída|Confirm exit|Confirmar salida",lambda:None,var=self.settings_vars["confirm"])
        cmd(settings,"Limpar recentes|Clear recent files|Borrar recientes",self.clear_recent)
        cmd(settings,"Restaurar padrões…|Reset defaults…|Restaurar valores…",self.reset_options)
        help_menu=section(bar,"Ajuda|Help|Ayuda")
        cmd(help_menu,"Guia rápido|Quick start|Guía rápida",self.help_dialog,"F1")
        note(help_menu,"Manual do usuário|User guide|Manual de usuario",GUIDE)
        def shortcuts():
            self.info_window("Atalhos","Ctrl+1 a Ctrl+5    Modalidades\n"+"\n".join(k+"    "+n for k,n in self.keys))
        cmd(help_menu,"Atalhos de teclado|Keyboard shortcuts|Atajos",shortcuts,"Ctrl+slash")
        note(help_menu,"Funções e exemplos|Functions and examples|Funciones y ejemplos",REFERENCE)
        note(help_menu,"Novidades|What's new|Novedades","0.3.0-rc1 • Cinco áreas integradas, sessões, exportação e ferramentas.")
        cmd(help_menu,"Versões no GitHub…|GitHub releases…|Versiones en GitHub…",lambda:self.visit(REPO+"/releases"))
        cmd(help_menu,"Reportar problema…|Report issue…|Informar de un problema…",lambda:self.visit(REPO+"/issues"))
        note(help_menu,"Licença MIT|MIT License|Licencia MIT",LICENCE)
        note(help_menu,"Créditos|Credits|Créditos","UrbanMind AI Labs\nPython • Tcl/Tk • Tkinter\n"+REPO)
        cmd(help_menu,"Sobre a calculadora|About|Acerca de",self.about)
        self.translate()

    def translate(self):
        idx={"PT":0,"EN":1,"ES":2}.get(self.opt("language"),0)
        for menu,i,text in self.translations:
            menu.entryconfigure(i,label=text[idx])

    def context(self):
        for menu,i,modes in self.contexts:
            enabled = self.mode.get() in modes
            if menu is self.files and i in self.export_indices:
                mode=self.mode.get()
                enabled = enabled and bool(self.history if mode in MODES[:2] else
                    self.finance.data if mode==MODES[2] else
                    self.workbench.results if mode==MODES[3] else self.workbench.graph)
            menu.entryconfigure(i,state="normal" if enabled else "disabled")
        self.refresh_footer()

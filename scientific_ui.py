"""Statistical workbench and function plotter for Tk."""
import csv
import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from analytics import (parse_values,describe,bivariate,percentile,histogram,box_summary,read_csv,select_columns,display)
from engine import evaluate,CalcError

class Workbench:
    def __init__(self,parent,palette):
        self.c=palette
        self.win=tk.Frame(parent, bg=palette["bg"])
        self.x=[];self.y=[];self.results=[];self.graph=None
        self.comma=tk.BooleanVar(value=False)
        self.status=tk.StringVar(value="Insira dados ou abra um CSV.")
        self.data=tk.Frame(self.win,bg=self.c["bg"])
        self.plots=tk.Frame(self.win,bg=self.c["bg"])
        self.make_data()
        self.make_plots()
        self.label(self.win,variable=self.status).pack(side="bottom",fill="x",padx=14,pady=(0,8))
        self.apply_theme(palette)

    def show(self, plots):
        chosen, hidden = (self.plots,self.data) if plots else (self.data,self.plots)
        hidden.pack_forget()
        chosen.pack(fill="both",expand=True)
        if plots:
            self.canvas.after_idle(self.draw)

    def apply_theme(self, palette):
        self.c = palette
        def paint(w):
            if isinstance(w, (tk.Toplevel, ttk.Widget)):
                return
            if isinstance(w, (tk.Label, tk.Frame, tk.Checkbutton)):
                w.configure(bg=palette["bg"])
                if not isinstance(w,tk.Frame):
                    w.configure(fg=palette["fg"])
                if isinstance(w,tk.Checkbutton):
                    w.configure(selectcolor=palette["entry"],activebackground=palette["bg"],
                                activeforeground=palette["fg"])
            elif isinstance(w, tk.Button):
                accent = w.cget("fg") == "white"
                w.configure(bg=palette["accent" if accent else "key"],
                            fg="white" if accent else palette["fg"],
                            activebackground=palette["active"],activeforeground=palette["fg"])
            elif isinstance(w, (tk.Entry,tk.Text,tk.Canvas)):
                w.configure(bg=palette["entry"])
                if not isinstance(w,tk.Canvas):
                    w.configure(fg=palette["fg"],insertbackground=palette["fg"])
            for child in w.winfo_children():
                paint(child)
        paint(self.win)
        style = ttk.Style(self.win)
        style.configure("Stats.Treeview", background=palette["panel"],fieldbackground=palette["panel"],
                        foreground=palette["fg"],rowheight=25)
        self.table.configure(style="Stats.Treeview")
        self.draw()

    def label(self,parent,text=None,variable=None,**kw):
        return tk.Label(parent,text=text,textvariable=variable,bg=self.c["bg"],fg=self.c["fg"],anchor="w",**kw)
    def button(self,parent,text,command,accent=False):
        return tk.Button(parent,text=text,command=command,bg=self.c["accent"] if accent else self.c["key"],fg="white" if accent else self.c["fg"],activebackground=self.c["active"],activeforeground=self.c["fg"],relief="flat",padx=10,pady=6)
    def entry(self,parent,var,width=10):
        return tk.Entry(parent,textvariable=var,width=width,bg=self.c["entry"],fg=self.c["fg"],insertbackground=self.c["fg"],relief="flat")
    def txt(self,parent):
        return tk.Text(parent,height=5,wrap="word",bg=self.c["entry"],fg=self.c["fg"],insertbackground=self.c["fg"],relief="flat",undo=True)
    def make_data(self):
        top=tk.Frame(self.data,bg=self.c["bg"]);top.pack(fill="x",padx=12,pady=10)
        self.label(top,"Dados numéricos",font=("TkDefaultFont",15,"bold")).pack(side="left")
        self.button(top,"Exemplo",self.example).pack(side="right",padx=3)
        self.button(top,"Abrir CSV",self.import_csv).pack(side="right",padx=3)
        self.button(top,"Exportar resultados",self.export_csv).pack(side="right",padx=3)
        form=tk.Frame(self.data,bg=self.c["bg"]);form.pack(fill="x",padx=12)
        form.columnconfigure(0,weight=1);form.columnconfigure(1,weight=1)
        self.label(form,"Variável X").grid(row=0,column=0,sticky="w")
        self.label(form,"Variável Y (opcional, pares X/Y)").grid(row=0,column=1,sticky="w",padx=(8,0))
        self.tx=self.txt(form);self.ty=self.txt(form)
        self.tx.grid(row=1,column=0,sticky="ew",pady=4);self.ty.grid(row=1,column=1,sticky="ew",padx=(8,0),pady=4)
        opts=tk.Frame(self.data,bg=self.c["bg"]);opts.pack(fill="x",padx=12,pady=(4,8))
        tk.Checkbutton(opts,text="Vírgula decimal (use ; ou linhas para separar valores)",variable=self.comma,bg=self.c["bg"],fg=self.c["fg"],selectcolor=self.c["entry"],activebackground=self.c["bg"],activeforeground=self.c["fg"]).pack(anchor="w")
        self.label(opts,"Ponto decimal por padrão. Até 10.000 números por variável.").pack(anchor="w")
        controls=tk.Frame(self.data,bg=self.c["bg"]);controls.pack(fill="x",padx=12,pady=(0,10))
        self.button(controls,"Calcular estatísticas",self.calculate,True).pack(side="left")
        self.p=tk.StringVar(value="95")
        self.label(controls,"Percentil personalizado").pack(side="left",padx=(15,5))
        self.entry(controls,self.p,6).pack(side="left",ipady=5)
        self.button(controls,"Limpar",self.clear).pack(side="right")
        holder=tk.Frame(self.data,bg=self.c["bg"]);holder.pack(fill="both",expand=True,padx=12,pady=(0,12))
        self.table=ttk.Treeview(holder,columns=("metric","x","y"),show="headings")
        for col,title,w in [("metric","Indicador",270),("x","X / modelo",170),("y","Y",170)]:
            self.table.heading(col,text=title);self.table.column(col,width=w,minwidth=100,anchor="w")
        scroll=ttk.Scrollbar(holder,orient="vertical",command=self.table.yview);self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right",fill="y");self.table.pack(fill="both",expand=True)
    def values(self):
        comma=self.comma.get()
        x=parse_values(self.tx.get("1.0","end"),comma)
        ys=self.ty.get("1.0","end").strip()
        y=parse_values(ys,comma) if ys else []
        return x,y
    def calculate(self):
        try:
            x,y=self.values()
            p=float(self.p.get().replace(",","."))
            a=describe(x);b=describe(y) if y else {}
            a[f"P{p:g} (personalizado)"]=percentile(sorted(x),p)
            if y:b[f"P{p:g} (personalizado)"]=percentile(sorted(y),p)
            results=[(key,display(val),display(b[key]) if key in b else "") for key,val in a.items()]
            note=""
            if y:
                if len(x)==len(y) and len(x)>=2:
                    results += [(key,display(val),"") for key,val in bivariate(x,y).items()]
                else:note=" | Modelo X/Y indisponível: requer pares de mesmo tamanho (n ≥ 2)."
            self.x,self.y,self.results=x,y,results
            for item in self.table.get_children():self.table.delete(item)
            for row in results:self.table.insert("","end",values=row)
            self.status.set(f"Calculado: X={len(x)}; Y={len(y)}. Quartis por interpolação linear."+note)
        except (ValueError,ArithmeticError) as e:messagebox.showerror("Dados inválidos",str(e),parent=self.win.winfo_toplevel())
    def clear(self):
        for t in (self.tx,self.ty):t.delete("1.0","end")
        self.x=[];self.y=[];self.results=[]
        for item in self.table.get_children():self.table.delete(item)
        self.graph=None;self.canvas.delete("all");self.status.set("Dados limpos.")
    def set_data(self,x,y):
        self.comma.set(False)
        for t,vals in [(self.tx,x),(self.ty,y)]:
            t.delete("1.0","end");t.insert("1.0","\n".join(format(v,".17g") for v in vals))
        self.calculate()
    def example(self):
        self.set_data([10,12,15,18,20,25,30,32,36,40],[18,21,25,28,34,38,48,49,55,62])
    def import_csv(self):
        path=filedialog.askopenfilename(parent=self.win.winfo_toplevel(),filetypes=[("CSV","*.csv"),("Todos","*")])
        if not path:return
        dlg=tk.Toplevel(self.win);dlg.title("Importar CSV");dlg.transient(self.win.winfo_toplevel());dlg.grab_set()
        dlg.configure(bg=self.c["bg"]);dlg.geometry("520x290")
        sep=tk.StringVar(value=";");headers=tk.BooleanVar(value=True);comma=tk.BooleanVar(value=True)
        self.label(dlg,"Separador do CSV").pack(anchor="w",padx=14,pady=(12,4))
        ttk.Combobox(dlg,textvariable=sep,values=[";",",","TAB"],state="readonly").pack(fill="x",padx=14)
        for text,var in [("Primeira linha contém cabeçalhos",headers),("Vírgula decimal",comma)]:
            tk.Checkbutton(dlg,text=text,variable=var,bg=self.c["bg"],fg=self.c["fg"],selectcolor=self.c["entry"],activebackground=self.c["bg"],activeforeground=self.c["fg"]).pack(anchor="w",padx=10)
        row=tk.Frame(dlg,bg=self.c["bg"]);row.pack(fill="x",padx=14,pady=8)
        xsel=ttk.Combobox(row,state="readonly",width=25);ysel=ttk.Combobox(row,state="readonly",width=25)
        self.label(row,"X").grid(row=0,column=0,sticky="w");self.label(row,"Y (opcional)").grid(row=0,column=1,sticky="w")
        xsel.grid(row=1,column=0);ysel.grid(row=1,column=1,padx=4)
        state={}
        def load():
            try:
                names,rows=read_csv(path,"\t" if sep.get()=="TAB" else sep.get(),headers.get())
                opts=[f"{i+1}: {n}" for i,n in enumerate(names)]
                xsel.configure(values=opts);ysel.configure(values=["Nenhuma"]+opts)
                xsel.current(0);ysel.current(0)
                state.update(rows=rows,settings=(sep.get(),headers.get()))
            except (OSError,UnicodeError,csv.Error,ValueError) as e:messagebox.showerror("CSV",str(e),parent=dlg)
        def use():
            try:
                if not state or state["settings"]!=(sep.get(),headers.get()):raise ValueError("Clique em Ler colunas novamente.")
                if xsel.current()<0 or ysel.current()<0:raise ValueError("Escolha as colunas.")
                x,y=select_columns(state["rows"],xsel.current(),ysel.current()-1 if ysel.current()>0 else None,comma.get())
                dlg.destroy();self.set_data(x,y)
            except (ValueError,IndexError) as e:messagebox.showerror("CSV",str(e),parent=dlg)
        actions=tk.Frame(dlg,bg=self.c["bg"]);actions.pack(fill="x",padx=14)
        self.button(actions,"Ler colunas",load).pack(side="left")
        self.button(actions,"Importar dados",use,True).pack(side="right")
        load()
    def export_csv(self):
        if not self.results:messagebox.showinfo("Exportação","Calcule as estatísticas primeiro.",parent=self.win.winfo_toplevel());return
        path=filedialog.asksaveasfilename(parent=self.win.winfo_toplevel(),defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if path:
            try:
                with open(path,"w",encoding="utf-8-sig",newline="") as f:
                    w=csv.writer(f,delimiter=";");w.writerow(["Indicador","X / modelo","Y"]);w.writerows(self.results)
                self.status.set("Resultados exportados (último cálculo; separador ;, ponto decimal).")
            except OSError as e:messagebox.showerror("Exportação",str(e),parent=self.win.winfo_toplevel())
    def make_plots(self):
        top=tk.Frame(self.plots,bg=self.c["bg"]);top.pack(fill="x",padx=12,pady=10)
        self.label(top,"Gráficos exploratórios",font=("TkDefaultFont",15,"bold")).pack(anchor="w")
        opts=tk.Frame(self.plots,bg=self.c["bg"]);opts.pack(fill="x",padx=12,pady=4)
        self.kind=tk.StringVar(value="Histograma")
        self.plot_selector=ttk.Combobox(opts,textvariable=self.kind,values=["Histograma","Boxplot","Dispersão X/Y","Função matemática"],state="readonly",width=23)
        self.plot_selector.pack(side="left")
        self.bins=tk.StringVar(value="10")
        self.label(opts,"Classes").pack(side="left",padx=(12,4));self.entry(opts,self.bins,5).pack(side="left",ipady=5)
        self.button(opts,"Gerar gráfico",self.generate,True).pack(side="right")
        fn=tk.Frame(self.plots,bg=self.c["bg"]);fn.pack(fill="x",padx=12,pady=(4,8))
        self.function=tk.StringVar(value="x^2");self.xmin=tk.StringVar(value="-10");self.xmax=tk.StringVar(value="10")
        self.label(fn,"f(x) =").pack(side="left");self.entry(fn,self.function,20).pack(side="left",fill="x",expand=True,ipady=5)
        self.label(fn,"X mín.").pack(side="left",padx=(8,3));self.entry(fn,self.xmin,7).pack(side="left",ipady=5)
        self.label(fn,"X máx.").pack(side="left",padx=(8,3));self.entry(fn,self.xmax,7).pack(side="left",ipady=5)
        self.label(self.plots,"Insira X e Y em Estatística. Funções usam radianos.").pack(fill="x",padx=12)
        self.canvas=tk.Canvas(self.plots,bg=self.c["entry"],highlightthickness=0)
        self.canvas.pack(fill="both",expand=True,padx=12,pady=12)
        self.canvas.bind("<Configure>",lambda e:self.draw())
    def generate(self):
        kind=self.kind.get()
        try:
            if kind=="Função matemática":
                lo=float(self.xmin.get());hi=float(self.xmax.get())
                if not math.isfinite(lo) or not math.isfinite(hi) or not -1e100<=lo<hi<=1e100:raise ValueError("Intervalo X inválido.")
                points=[]
                expr=self.function.get()
                for i in range(501):
                    x=lo+(hi-lo)*i/500
                    try:
                        y=evaluate(expr,degrees=False,x=x)
                        points.append((x,y if abs(y)<=1e100 else None))
                    except CalcError:points.append((x,None))
                if not any(y is not None for _,y in points):raise ValueError("Nenhum valor real válido no intervalo.")
                self.graph=("function",points,expr)
            else:
                x,y=self.values()
                if kind=="Histograma":self.graph=("hist",*histogram(x,int(self.bins.get())))
                elif kind=="Boxplot":self.graph=("box",box_summary(x),len(x))
                else:
                    model=bivariate(x,y);self.graph=("scatter",list(zip(x,y)),model)
            self.draw();self.status.set("Gráfico gerado.")
        except (ValueError,ArithmeticError) as e:messagebox.showerror("Gráfico",str(e),parent=self.win.winfo_toplevel())
    def draw(self):
        if self.graph is None:return
        c=self.canvas;c.delete("all")
        w=c.winfo_width();h=c.winfo_height()
        if w<250 or h<180:return
        mode,a,b=self.graph
        fg=self.c["fg"];muted=self.c["muted"];line=self.c["active"];accent="#35a990"
        l,r,t,bot=75,w-24,55,h-55
        title={"hist":"Histograma de X","box":"Boxplot de X • regra 1,5 IQR","scatter":"Dispersão X/Y","function":"f(x) = "+str(b)}[mode]
        c.create_text(l,24,text=title,anchor="w",fill=fg,font=("TkDefaultFont",13,"bold"))
        def bounds(lo,hi):
            if lo==hi:
                pad=max(abs(lo)*.05,1);return lo-pad,hi+pad
            return lo,hi
        def sx(v):return l+(v-xl)/(xh-xl)*(r-l)
        def sy(v):return bot-(v-yl)/(yh-yl)*(bot-t)
        def axes(ylabels=True):
            for i in range(6):
                px=l+(r-l)*i/5;vx=xl+(xh-xl)*i/5
                c.create_line(px,t,px,bot,fill=line)
                c.create_text(px,bot+15,text=format(vx,".4g"),fill=muted,font=("TkDefaultFont",9))
                if ylabels:
                    py=bot-(bot-t)*i/5;vy=yl+(yh-yl)*i/5
                    c.create_line(l,py,r,py,fill=line)
                    c.create_text(l-7,py,text=format(vy,".4g"),anchor="e",fill=muted,font=("TkDefaultFont",9))
            c.create_line(l,bot,r,bot,fill=fg);c.create_line(l,t,l,bot,fill=fg)
        if mode=="hist":
            xl,xh=bounds(a[0],a[-1]);yl,yh=0,max(b);axes()
            for i,n in enumerate(b):
                x0,x1=(sx(a[i]),sx(a[i+1])) if a[0]!=a[-1] else (l+(r-l)*.25,l+(r-l)*.75)
                c.create_rectangle(x0+1,sy(n),x1-1,bot,fill=accent,outline="")
            c.create_text((l+r)/2,h-16,text="X • frequência absoluta (eixo Y)",fill=muted)
        elif mode=="box":
            low,q1,m,q3,high,out=a
            xl,xh=bounds(min([low]+out),max([high]+out));yl,yh=0,1;axes(False)
            y=(t+bot)/2
            c.create_line(sx(low),y,sx(high),y,fill=fg,width=2)
            for v in (low,high):c.create_line(sx(v),y-17,sx(v),y+17,fill=fg,width=2)
            c.create_rectangle(sx(q1),y-34,sx(q3),y+34,fill=accent,outline=fg)
            c.create_line(sx(m),y-34,sx(m),y+34,fill=fg,width=3)
            for v in out:c.create_oval(sx(v)-3,y-3,sx(v)+3,y+3,outline=fg)
            c.create_text((l+r)/2,h-16,text=f"n={b}  |  mediana={display(m)}  |  outliers={len(out)}",fill=muted)
        else:
            valid=[(x,y) for x,y in a if y is not None]
            xl,xh=bounds(min(x for x,_ in valid),max(x for x,_ in valid))
            yl,yh=bounds(min(y for _,y in valid),max(y for _,y in valid))
            if mode=="scatter":
                slope,intercept=b["Inclinação (b)"],b["Intercepto (a)"]
                if slope is not None:
                    y0=intercept+slope*xl;y1=intercept+slope*xh
                    yl,yh=bounds(min(yl,y0,y1),max(yh,y0,y1))
            axes()
            if mode=="scatter":
                if slope is not None:c.create_line(sx(xl),sy(y0),sx(xh),sy(y1),fill="#d7a853",width=2)
                for x,y in valid:c.create_oval(sx(x)-3,sy(y)-3,sx(x)+3,sy(y)+3,fill=accent,outline="")
                c.create_text((l+r)/2,h-16,text=f"X • Y  |  Pearson r = {display(b['Correlação de Pearson'])}  |  R² = {display(b['R²'])}",fill=muted)
            else:
                prev=None
                for x,y in a:
                    if y is None:prev=None;continue
                    pt=(sx(x),sy(y))
                    if prev and abs(pt[1]-prev[1])<(bot-t)*.65:c.create_line(*prev,*pt,fill=accent,width=2)
                    prev=pt
                c.create_text((l+r)/2,h-16,text="X • f(x)  |  amostragem de 501 pontos; descontinuidades aproximadas",fill=muted)

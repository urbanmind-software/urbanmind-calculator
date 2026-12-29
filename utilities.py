"""Numerical tools for the desktop calculator."""
import math
import random
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk

UNITS = {
    "Comprimento": {"m":1,"km":1000,"cm":.01,"mm":.001,"mi":1609.344,"ft":.3048,"in":.0254},
    "Massa": {"kg":1,"g":.001,"mg":1e-6,"t":1000,"lb":.45359237,"oz":.028349523125},
    "Temperatura": dict.fromkeys(["°C","°F","K"],1),
    "Volume": {"L":1,"mL":.001,"m³":1000,"gal (EUA)":3.785411784},
    "Área": {"m²":1,"km²":1e6,"ha":1e4,"cm²":1e-4,"acre":4046.8564224},
    "Velocidade": {"km/h":1,"m/s":3.6,"mph":1.609344,"nó":1.852},
    "Tempo": {"s":1,"min":60,"h":3600,"dia":86400,"semana":604800},
    "Energia": {"J":1,"kJ":1000,"kWh":3600000,"kcal":4184},
    "Potência": {"W":1,"kW":1000,"MW":1e6,"cv":735.49875},
    "Pressão": {"Pa":1,"kPa":1000,"bar":1e5,"atm":101325,"psi":6894.757293},
    "Dados": {"B":1,"bit":.125,"kB":1000,"MB":1e6,"GB":1e9,"KiB":1024,"MiB":2**20,"GiB":2**30},
    "Ângulo": {"°":1,"rad":180/math.pi,"grad":.9},
    "Combustível": {"km/L":1,"L/100 km":1,"mpg (EUA)":.42514370743},
}


def convert(kind, a, b, v):
    units = UNITS[kind]
    if kind == "Temperatura":
        c = {"°C":v,"°F":(v-32)*5/9,"K":v-273.15}[a]
        if c < -273.150000001:
            raise ValueError("Temperatura inferior ao zero absoluto.")
        return {"°C":c,"°F":c*1.8+32,"K":c+273.15}[b]
    if kind == "Combustível":
        if v <= 0:
            raise ValueError("O consumo deve ser positivo.")
        km = 100/v if a=="L/100 km" else v*units[a]
        return 100/km if b=="L/100 km" else km/units[b]
    return v*units[a]/units[b]


def number(s):
    n = float(s.strip().replace(",","."))
    if not math.isfinite(n):
        raise ValueError("Informe números finitos.")
    return n


def fmt(n):
    if not math.isfinite(n):
        raise ValueError("Fora do intervalo numérico.")
    return format(n,".12g").replace(".",",")


def matrix(text):
    rows = [[number(x) for x in r.split()] for r in text.split(";")]
    if not 1 <= len(rows) <= 10 or not 1 <= len(rows[0]) <= 10 or len(set(map(len,rows)))!=1:
        raise ValueError("Use até 10 × 10 valores, com linhas de mesmo tamanho.")
    return rows


def solve(index, raw):
    if index == 1:
        amount, rate = map(number, raw)
        if rate <= 0:
            raise ValueError("Cotação inválida.")
        return fmt(amount*rate)
    if index == 2:
        start = date.fromisoformat(raw[0])
        return (str((date.fromisoformat(raw[1])-start).days)+" dias" if raw[1]
                else (start+timedelta(days=int(raw[2]))).isoformat())
    if index == 3:
        a,b = map(number,raw)
        return f"{fmt(b)}% de {fmt(a)} = {fmt(a*b/100)}\nCom aumento = {fmt(a*(1+b/100))}\nCom desconto = {fmt(a*(1-b/100))}"
    if index == 4:
        result = number(raw[0])
        for pair in raw[1].split(";"):
            before,after = map(number,pair.split())
            result *= after/before
        return fmt(result)
    if index == 5:
        a,b,c = map(number,raw)
        if a==0:
            if b==0:
                return "Sem solução" if c else "Infinitas soluções"
            return "x = "+fmt(-c/b)
        d = b*b-4*a*c
        if d<0:
            return "Sem raízes reais."
        q = -.5*(b+math.copysign(math.sqrt(d),b))
        return "x = 0" if not q else f"x₁ = {fmt(q/a)}   x₂ = {fmt(c/q)}"
    if index == 6:
        a,op,b = matrix(raw[0]),raw[1],matrix(raw[2])
        if op=="*" and len(a[0])==len(b):
            out=[[sum(i*j for i,j in zip(r,col)) for col in zip(*b)] for r in a]
        elif op in ("+","-") and len(a)==len(b) and len(a[0])==len(b[0]):
            out=[[i+j if op=="+" else i-j for i,j in zip(r,s)] for r,s in zip(a,b)]
        else:
            raise ValueError("Dimensões incompatíveis ou operador inválido.")
        return "\n".join("   ".join(map(fmt,row)) for row in out)
    lo,hi,count = map(int,raw)
    if not (1<=count<=100 and lo<=hi):
        raise ValueError("Revise os limites e a quantidade (1 a 100).")
    return "  ".join(str(random.randint(lo,hi)) for _ in range(count))


TOOLS = [
    ("Conversor de unidades", []),
    ("Moedas • cotação manual", [("Valor na origem","100"),("Unidades de destino por unidade de origem","5,00")]),
    ("Datas", [("Início (AAAA-MM-DD)",date.today().isoformat()),("Fim para intervalo (deixe vazio para somar dias)",""),("Dias a somar ou subtrair","30")]),
    ("Porcentagens", [("Valor","1000"),("Percentual","10")]),
    ("Regra de três simples e composta", [("Resultado inicial","100"),("Pares inicial e final. Inverta os indiretos. Separe pares por ponto e vírgula.","2 4; 3 6")]),
    ("Equações • ax² + bx + c = 0", [("a (zero para primeiro grau)","1"),("b","-5"),("c","6")]),
    ("Matrizes", [("A • espaços entre números e ponto e vírgula entre linhas","1 2; 3 4"),("Operação (+, - ou *)","*"),("B","1 0; 0 1")]),
    ("Números aleatórios", [("Mínimo","1"),("Máximo","100"),("Quantidade","5")])
]


def tool(parent, index):
    title, fields = TOOLS[index]
    win = tk.Toplevel(parent)
    win.title(title)
    win.transient(parent)
    win.columnconfigure(0,weight=1)
    win.rowconfigure(2,weight=1)
    form=ttk.Frame(win,padding=14)
    form.grid(row=0,column=0,sticky="ew")
    variables=[]
    if index==0:
        def choose(label,values):
            ttk.Label(form,text=label).pack(anchor="w")
            combo=ttk.Combobox(form,values=list(values),state="readonly")
            combo.pack(fill="x",pady=3)
            return combo
        kind=choose("Grandeza",UNITS)
        src=choose("De",[])
        dst=choose("Para",[])
        def update(*_):
            for i,w in enumerate((src,dst)):
                w.configure(values=list(UNITS[kind.get()]))
                w.current(i)
        kind.current(0)
        update()
        kind.bind("<<ComboboxSelected>>",update)
        fields=[("Valor","1")]
    for label,default in fields:
        ttk.Label(form,text=label,wraplength=455).pack(anchor="w")
        var=tk.StringVar(win,value=default)
        variables.append(var)
        ttk.Entry(form,textvariable=var).pack(fill="x",pady=(3,7))
    out=tk.Text(win,height=7,width=56,wrap="word",padx=10,pady=10)
    out.grid(row=2,column=0,sticky="nsew",padx=14,pady=12)
    def run(*_):
        raw=[v.get().strip() for v in variables]
        try:
            if index==0:
                result=fmt(convert(kind.get(),src.get(),dst.get(),number(raw[0])))+" "+dst.get()
            else:
                result=solve(index,raw)
        except (ValueError,ArithmeticError) as exc:
            result="Verifique os valores e o formato. "+str(exc)
        out.configure(state="normal")
        out.delete("1.0","end")
        out.insert("end",result)
        out.configure(state="disabled")
    ttk.Button(win,text="Calcular",command=run).grid(row=1,column=0,sticky="ew",padx=14)
    win.bind("<Return>",run)
    run()

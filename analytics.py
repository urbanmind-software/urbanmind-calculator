"""Statistical operations with explicit sample/population conventions."""
import csv
import math
import re
import statistics as st
from pathlib import Path

LIMIT = 10000

def number(value, decimal_comma=False):
    value = str(value).strip()
    if decimal_comma:
        value = value.replace(",", ".")
    try:
        result = float(value)
    except ValueError:
        raise ValueError(f"Valor não numérico: {value[:60]!r}") from None
    if not math.isfinite(result) or abs(result) > 1e100:
        raise ValueError("Use números finitos com magnitude até 1e100.")
    return result

def parse_values(text, decimal_comma=False):
    sep = r"[;\s]+" if decimal_comma else r"[,;\s]+"
    vals = [number(v, decimal_comma) for v in re.split(sep, text.strip()) if v]
    if not vals:
        raise ValueError("Insira pelo menos um valor.")
    if len(vals) > LIMIT:
        raise ValueError(f"Limite de {LIMIT} observações por variável.")
    return vals

def percentile(sorted_values, p):
    if not sorted_values or not 0 <= p <= 100:
        raise ValueError("Percentil deve estar entre 0 e 100.")
    h = (len(sorted_values)-1) * p/100
    lower = int(h)
    upper = min(lower+1,len(sorted_values)-1)
    return sorted_values[lower] + (h-lower)*(sorted_values[upper]-sorted_values[lower])

def describe(values):
    if not values: raise ValueError("Insira dados.")
    n=len(values); s=sorted(values)
    modes=st.multimode(values)
    mode="; ".join(format(v,".8g") for v in modes[:8])
    if len(modes)==n and n>1: mode="Sem moda (todos únicos)"
    elif len(modes)>8: mode+="; …"
    return {
        "Observações (n)": n, "Soma": math.fsum(values),
        "Média": st.mean(values), "Mediana": st.median(values), "Moda": mode,
        "Mínimo": s[0], "Q1 (25%)": percentile(s,25), "Q3 (75%)": percentile(s,75),
        "Máximo":s[-1],"Amplitude":s[-1]-s[0],
        "IQR":percentile(s,75)-percentile(s,25),
        "Variância populacional":st.pvariance(values),
        "Desvio padrão populacional":st.pstdev(values),
        "Variância amostral": st.variance(values) if n>1 else None,
        "Desvio padrão amostral": st.stdev(values) if n>1 else None,
        "P10":percentile(s,10),"P90":percentile(s,90)
    }

def bivariate(x,y):
    if len(x)!=len(y) or len(x)<2: raise ValueError("X e Y devem ter o mesmo tamanho, com pelo menos dois pares.")
    mx,my=st.mean(x),st.mean(y)
    dx=[a-mx for a in x]; dy=[b-my for b in y]
    xx=math.fsum(a*a for a in dx); yy=math.fsum(b*b for b in dy)
    xy=math.fsum(a*b for a,b in zip(dx,dy))
    # Scale separately to avoid overflow in the denominator.
    r=max(-1,min(1,(xy/math.sqrt(xx))/math.sqrt(yy))) if xx and yy else None
    slope=xy/xx if xx else None
    intercept=my-slope*mx if slope is not None else None
    return {"Pares (n)":len(x),"Covariância amostral":xy/(len(x)-1),
        "Covariância populacional":xy/len(x),"Correlação de Pearson":r,
        "Inclinação (b)":slope,"Intercepto (a)":intercept,"R²":r*r if r is not None else None}

def histogram(values,bins=10):
    if not values or not 1<=bins<=100: raise ValueError("Intervalos: de 1 a 100.")
    lo,hi=min(values),max(values)
    if lo==hi:
        return [lo,hi],[len(values)]
    step=(hi-lo)/bins
    if step==0: return [lo,hi],[len(values)]
    counts=[0]*bins
    for v in values:
        counts[min(bins-1,max(0,int((v-lo)/step)))]+=1
    return [lo+i*step for i in range(bins)]+[hi],counts

def box_summary(values):
    s=sorted(values)
    q1,m,q3=[percentile(s,p) for p in (25,50,75)]
    iqr=q3-q1
    inside=[v for v in s if q1-1.5*iqr<=v<=q3+1.5*iqr]
    return min(inside),q1,m,q3,max(inside),[v for v in s if v<q1-1.5*iqr or v>q3+1.5*iqr]

def read_csv(path, delimiter=",", header=True):
    if Path(path).stat().st_size > 5_000_000: raise ValueError("Arquivo acima de 5 MB.")
    with open(path,encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f,delimiter=delimiter,strict=True)
        rows=[]
        for row in reader:
            if not row or all(not a.strip() for a in row): continue
            rows.append(row)
            if len(rows)>LIMIT+int(header): raise ValueError(f"Limite de {LIMIT} linhas de dados.")
    if not rows: raise ValueError("CSV vazio.")
    cols=len(rows[0])
    if cols>100: raise ValueError("Limite de 100 colunas.")
    if any(len(row)!=cols for row in rows): raise ValueError("CSV com linhas de tamanhos diferentes. Verifique o separador.")
    names=rows.pop(0) if header else [f"Coluna {i+1}" for i in range(cols)]
    if not rows: raise ValueError("CSV sem linhas de dados.")
    return names,rows

def select_columns(rows,xcol,ycol=None,decimal_comma=False):
    x=[];y=[]
    for idx,row in enumerate(rows,1):
        try:
            a=number(row[xcol],decimal_comma)
            b=number(row[ycol],decimal_comma) if ycol is not None else None
        except ValueError as exc:
            raise ValueError(f"Linha de dados {idx}: {exc}") from None
        x.append(a)
        if b is not None:y.append(b)
    return x,y

def display(v):
    if v is None:return "Indefinido"
    if isinstance(v,(int,float)):return format(v,".10g")
    return str(v)

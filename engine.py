"""Safe numeric evaluator for the desktop calculator (no eval/exec)."""
import ast
import math
import operator
import re

class CalcError(ValueError):
    pass

def evaluate(expression, degrees=True, ans=0.0, x=None):
    expression = expression.strip().replace("×", "*").replace("÷", "/").replace("−", "-").replace("π", "pi").replace("^", "**")
    if not expression or len(expression) > 240:
        raise CalcError("Expressão vazia ou demasiado longa.")
    # Python rejects decimal integers padded with zeros. Leave exponents intact.
    expression = re.sub(r"(?<![\w.])0+(?=[0-9])", "", expression)
    # Keep postfix percentages distinct from explicit division by 100.
    if "__pct" in expression:
        raise CalcError("Expressão inválida.")
    while "%" in expression:
        end=expression.index("%")
        prefix=expression[:end].rstrip()
        if prefix.endswith(")"):
            depth=0
            start=None
            for i in range(len(prefix)-1,-1,-1):
                if prefix[i]==")": depth+=1
                elif prefix[i]=="(":
                    depth-=1
                    if depth==0:
                        start=i
                        break
            if start is None:
                raise CalcError("Percentual inválido.")
            fn=re.search(r"[A-Za-z_][A-Za-z_0-9]*$",prefix[:start])
            if fn: start=fn.start()
        else:
            num=re.search(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$|(?:pi|Ans|ans|e|x)$",prefix)
            if not num: raise CalcError("Percentual inválido.")
            start=num.start()
        expression=prefix[:start]+"(__pct("+prefix[start:]+"))"+expression[end+1:]
        if len(expression)>1000: raise CalcError("Expressão demasiado complexa.")
    def fact(x):
        if x < 0 or x > 170 or int(x) != x:
            raise CalcError("Fatorial: inteiro de 0 a 170.")
        return math.factorial(int(x))
    def radians(x):
        return x*math.pi/200 if degrees=="grad" else math.radians(x) if degrees else x
    def outward(x):
        return x*200/math.pi if degrees=="grad" else math.degrees(x) if degrees else x
    def tan(x):
        angle = radians(x)
        if abs(math.cos(angle)) < 1e-14:
            raise CalcError("Tangente indefinida.")
        return math.tan(angle)
    fns = {
        "__pct": lambda v: v / 100,
        "sin": lambda x: math.sin(radians(x)),
        "cos": lambda x: math.cos(radians(x)),
        "tan": tan,
        "asin": lambda x: outward(math.asin(x)),
        "acos": lambda x: outward(math.acos(x)),
        "atan": lambda x: outward(math.atan(x)),
        "sqrt": math.sqrt, "log": math.log10, "ln": math.log, "exp": math.exp,
        "abs": abs, "fact": fact, "inv": lambda x: 1/x
    }
    ops = {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}
    names = {"pi":math.pi,"e":math.e,"Ans":ans,"ans":ans}
    if x is not None: names["x"]=x
    def checked(x):
        if type(x) not in (int,float) or not math.isfinite(x):
            raise CalcError("Resultado fora do intervalo real.")
        return float(x)
    def percentage(node):
        while isinstance(node, ast.UnaryOp):
            node = node.operand
        return (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "__pct")

    def walk(n, depth=0):
        if depth > 32:
            raise CalcError("Expressão demasiado complexa.")
        if isinstance(n, ast.Constant) and type(n.value) in (int,float):
            return checked(n.value)
        if isinstance(n, ast.Name) and n.id in names:
            return checked(names[n.id])
        if isinstance(n, ast.UnaryOp) and type(n.op) in (ast.UAdd,ast.USub):
            return checked((1 if isinstance(n.op,ast.UAdd) else -1)*walk(n.operand,depth+1))
        if isinstance(n,ast.BinOp) and type(n.op) in ops:
            a,b=walk(n.left,depth+1),walk(n.right,depth+1)
            if isinstance(n.op, (ast.Add, ast.Sub)) and percentage(n.right):
                b = checked(a * b)
            return checked(ops[type(n.op)](a,b))
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in fns and len(n.args)==1 and not n.keywords:
            return checked(fns[n.func.id](walk(n.args[0],depth+1)))
        raise CalcError("Expressão ou função não permitida.")
    try:
        return walk(ast.parse(expression,mode="eval").body)
    except CalcError:
        raise
    except ZeroDivisionError:
        raise CalcError("Divisão por zero.") from None
    except (ValueError, OverflowError, TypeError, SyntaxError, RecursionError):
        raise CalcError("Expressão inválida ou fora do domínio.") from None

def format_result(value):
    return format(value, ".15g")

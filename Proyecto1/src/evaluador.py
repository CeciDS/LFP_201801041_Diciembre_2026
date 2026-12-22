import math


class ErrorEjecucion(Exception):
    def __init__(self, nodo, descripcion):
        self.lexema = nodo["operacion"]
        self.descripcion = descripcion
        self.fila = nodo["fila"]
        self.columna = nodo["columna"]


class RegistroError:
    def __init__(self, numero, lexema, descripcion, fila, columna):
        self.numero = numero
        self.categoria = "Ejecución"
        self.lexema = lexema
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna


def evaluar(nodo):
    """Evalúa primero los operandos (anidados) y guarda el resultado en el nodo."""
    if not isinstance(nodo, dict):
        return nodo                                  # es un número

    v = [evaluar(o) for o in nodo["operandos"]]     # primero lo de adentro
    op = nodo["operacion"]

    if op == "SUMA":
        r = v[0] + v[1]
    elif op == "RESTA":
        r = v[0] - v[1]
    elif op == "MULTIPLICACION":
        r = v[0] * v[1]
    elif op == "DIVISION":
        if v[1] == 0:
            raise ErrorEjecucion(nodo, "División entre cero")
        r = v[0] / v[1]
    elif op == "POTENCIA":
        try:
            r = v[0] ** v[1]
        except (ZeroDivisionError, OverflowError):
            raise ErrorEjecucion(nodo, "Potencia no calculable")
        if isinstance(r, complex):
            raise ErrorEjecucion(nodo, "La potencia no produce un resultado real")
    elif op == "RAIZ":
        if v[1] != int(v[1]) or v[1] <= 0:
            raise ErrorEjecucion(nodo, "El índice de la raíz debe ser un entero positivo")
        n = int(v[1])
        if v[0] < 0 and n % 2 == 0:
            raise ErrorEjecucion(nodo, "Raíz de índice par de un número negativo")
        r = -((-v[0]) ** (1 / n)) if v[0] < 0 else v[0] ** (1 / n)
    elif op == "MOD":
        if v[1] == 0:
            raise ErrorEjecucion(nodo, "Módulo entre cero")
        r = math.fmod(v[0], v[1])
    elif op == "INVERSO":
        if v[0] == 0:
            raise ErrorEjecucion(nodo, "Inverso de cero")
        r = 1 / v[0]
    elif op == "SENO":
        r = math.sin(math.radians(v[0]))
    elif op == "COSENO":
        r = math.cos(math.radians(v[0]))
    elif op == "TANGENTE":
        if (v[0] - 90) % 180 == 0:
            raise ErrorEjecucion(nodo, "Tangente indefinida (90 + 180k grados)")
        r = math.tan(math.radians(v[0]))

    r = round(r, 10)                                 # evita 0.5000000000000001
    nodo["resultado"] = r
    return r


def expresion(nodo):
    """Texto legible: SUMA(RESTA(10.5, -2.5), 0.25)"""
    if not isinstance(nodo, dict):
        return str(nodo)
    return nodo["operacion"] + "(" + ", ".join(expresion(o) for o in nodo["operandos"]) + ")"


def ejecutar(operaciones, errores):
    """Devuelve las filas de la tabla de operaciones y agrega los errores a la lista."""
    filas = []
    for i, op in enumerate(operaciones, 1):
        try:
            resultado = evaluar(op)
            estado = "Correcta"
        except ErrorEjecucion as e:
            resultado = "-"
            estado = "Error: " + e.descripcion
            errores.append(RegistroError(len(errores) + 1, e.lexema,
                                         e.descripcion, e.fila, e.columna))
        filas.append((i, op["operacion"], expresion(op), resultado, estado))
    return filas
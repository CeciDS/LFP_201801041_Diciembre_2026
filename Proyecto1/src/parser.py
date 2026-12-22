OPERACIONES = {            # nombre -> cantidad de operandos
    "SUMA": 2, "RESTA": 2, "MULTIPLICACION": 2, "DIVISION": 2,
    "POTENCIA": 2, "RAIZ": 2, "MOD": 2,
    "INVERSO": 1, "SENO": 1, "COSENO": 1, "TANGENTE": 1,
}
CLAVES_RAIZ = ("Texto", "Color-Fondo-Nodo", "Color-Fuente-Nodo", "Forma-Nodo")


def texto(token):
    """Lexema de una CADENA sin las comillas."""
    return token.lexema[1:-1]


class ErrorEstructura:
    def __init__(self, numero, lexema, descripcion, fila, columna):
        self.numero = numero
        self.categoria = "Estructura"
        self.lexema = lexema
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna


class ErrorSintactico(Exception):
    """Error grave: no se puede seguir leyendo este elemento."""


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errores = []

    # ---------- utilidades ----------
    def actual(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def error(self, descripcion, token=None):
        if token is not None:
            lexema, fila, col = token.lexema, token.fila, token.columna
        elif self.tokens:
            ult = self.tokens[-1]
            lexema, fila, col = "EOF", ult.fila, ult.columna + len(ult.lexema)
        else:
            lexema, fila, col = "EOF", 1, 1
        self.errores.append(
            ErrorEstructura(len(self.errores) + 1, lexema, descripcion, fila, col))

    def esperar(self, tipo, simbolo):
        t = self.actual()
        if t is not None and t.tipo == tipo:
            self.pos += 1
            return t
        self.error(f"Se esperaba {simbolo}", t)
        raise ErrorSintactico()

    def parse_pares(self, parse_valor):
        """clave : valor (; clave : valor)*  -> lista de (clave, valor)"""
        pares = []
        while True:
            clave = self.esperar("CADENA", "una clave entre comillas")
            self.esperar("DOS_PUNTOS", "':'")
            pares.append((clave, parse_valor(clave)))

            t = self.actual()
            if t is not None and t.tipo == "PUNTO_COMA":
                self.pos += 1
            elif t is None or t.tipo == "LLAVE_CIERRA":
                return pares
            elif t.tipo == "CADENA":                 # llegó otra clave sin ';'
                self.error(f"Falta ';' antes de {t.lexema}", t)
            else:
                self.error(f"Token inesperado {t.lexema}", t)
                raise ErrorSintactico()

    # ---------- objeto raíz ----------
    def analizar(self):
        datos, fatal = {}, False
        try:
            self.esperar("LLAVE_ABRE", "'{' al inicio del archivo")
            pares = self.parse_pares(self.parse_valor_raiz)
            self.esperar("LLAVE_CIERRA", "'}' al final del archivo")
            for clave, valor in pares:
                datos[texto(clave)] = valor
            if self.actual() is not None:
                self.error("Contenido después de la llave final", self.actual())
        except ErrorSintactico:
            fatal = True

        if not fatal and "Operaciones" not in datos:
            self.error("Falta la clave obligatoria 'Operaciones'",
                       self.tokens[0] if self.tokens else None)
        return datos

    def parse_valor_raiz(self, clave):
        nombre = texto(clave)
        if nombre == "Operaciones":
            return self.parse_lista()
        if nombre in CLAVES_RAIZ:
            return texto(self.esperar("CADENA", "un texto entre comillas"))
        self.error(f"Clave '{nombre}' no válida en el objeto raíz", clave)
        raise ErrorSintactico()

    # ---------- lista de operaciones ----------
    def parse_lista(self):
        self.esperar("CORCHETE_ABRE", "'['")
        operaciones = []
        while True:
            inicio = self.pos
            try:
                operaciones.append(self.parse_operacion())
            except ErrorSintactico:                  # recuperación: saltar este objeto
                self.saltar_objeto(inicio)
                operaciones.append(None)

            t = self.actual()
            if t is not None and t.tipo == "PUNTO_COMA":
                self.pos += 1
            elif t is not None and t.tipo == "LLAVE_ABRE":
                self.error("Falta ';' entre operaciones", t)
            else:
                break
        self.esperar("CORCHETE_CIERRA", "']'")
        return [op for op in operaciones if op is not None]

    def saltar_objeto(self, inicio):
        self.pos = inicio
        profundidad = 0
        while self.pos < len(self.tokens):
            tipo = self.tokens[self.pos].tipo
            if tipo == "LLAVE_ABRE":
                profundidad += 1
            elif tipo == "LLAVE_CIERRA":
                profundidad -= 1
            self.pos += 1
            if profundidad <= 0:
                break

    # ---------- una operación (puede anidarse) ----------
    def parse_operacion(self):
        n_errores = len(self.errores)
        inicio = self.esperar("LLAVE_ABRE", "'{' al inicio de la operación")
        pares = self.parse_pares(self.parse_valor_operacion)
        self.esperar("LLAVE_CIERRA", "'}' al final de la operación")
        nodo = self.construir_nodo(inicio, pares)
        if len(self.errores) > n_errores:            # hubo algún error adentro
            return None
        return nodo

    def parse_valor_operacion(self, clave):
        nombre = texto(clave)
        if nombre == "Operacion":
            return self.esperar("CADENA", "el nombre de la operación entre comillas")
        if nombre in ("Valor1", "Valor2"):
            t = self.actual()
            if t is not None and t.tipo == "NUMERO":
                self.pos += 1
                return t
            if t is not None and t.tipo == "LLAVE_ABRE":
                return self.parse_operacion()        # <- aquí está la recursión
            self.error("Se esperaba un número o una operación anidada", t)
            raise ErrorSintactico()
        self.error(f"Clave '{nombre}' no válida dentro de una operación", clave)
        raise ErrorSintactico()

    def construir_nodo(self, inicio, pares):
        datos = {}
        for clave, valor in pares:
            nombre = texto(clave)
            if nombre in datos:
                self.error(f"Clave '{nombre}' repetida", clave)
            else:
                datos[nombre] = valor
        if "Operacion" not in datos:
            self.error("Falta la clave 'Operacion'", inicio)
            return None

        nombre_op = texto(datos["Operacion"])
        if nombre_op not in OPERACIONES:
            self.error(f"Operación '{nombre_op}' no existe", datos["Operacion"])
            return None

        aridad = OPERACIONES[nombre_op]
        operandos = []
        for clave in ("Valor1", "Valor2")[:aridad]:
            if clave not in datos:
                self.error(f"Falta '{clave}' en la operación {nombre_op}", inicio)
                return None
            v = datos[clave]
            if v is None:                            # la operación anidada ya falló
                return None
            operandos.append(v if isinstance(v, dict) else float(v.lexema))

        if aridad == 1 and "Valor2" in datos:
            self.error(f"{nombre_op} recibe un solo operando", inicio)
            return None

        return {"operacion": nombre_op, "operandos": operandos,
                "fila": inicio.fila, "columna": inicio.columna}
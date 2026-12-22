DIGITOS = "0123456789"

class Token:
    def __init__(self, numero, lexema, tipo, fila, columna):
        self.numero = numero
        self.lexema = lexema
        self.tipo = tipo
        self.fila = fila
        self.columna = columna


class ErrorLexico:
    def __init__(self, numero, lexema, descripcion, fila, columna):
        self.numero = numero
        self.categoria = "Léxico"
        self.lexema = lexema
        self.descripcion = descripcion
        self.fila = fila
        self.columna = columna


SIMBOLOS = {
    "{": "LLAVE_ABRE",
    "}": "LLAVE_CIERRA",
    "[": "CORCHETE_ABRE",
    "]": "CORCHETE_CIERRA",
    ":": "DOS_PUNTOS",
    ";": "PUNTO_COMA",
}


class Lexer:
    def __init__(self, texto):
        self.texto = texto
        self.pos = 0
        self.fila = 1
        self.columna = 1
        self.tokens = []
        self.errores = []

    def avanzar(self):
        """Consume un carácter y actualiza fila y columna."""
        if self.texto[self.pos] == "\n":
            self.fila += 1
            self.columna = 1
        else:
            self.columna += 1
        self.pos += 1

    def agregar_token(self, lexema, tipo, fila, columna):
        self.tokens.append(Token(len(self.tokens) + 1, lexema, tipo, fila, columna))

    def agregar_error(self, lexema, descripcion, fila, columna):
        self.errores.append(ErrorLexico(len(self.errores) + 1, lexema, descripcion, fila, columna))

    def analizar(self):
        while self.pos < len(self.texto):
            c = self.texto[self.pos]

            if c in " \t\r\n":                      # se ignoran, pero se cuentan
                self.avanzar()
            elif c in SIMBOLOS:                     # símbolos de un solo carácter
                self.agregar_token(c, SIMBOLOS[c], self.fila, self.columna)
                self.avanzar()
            elif c == '"':
                self.leer_cadena()
            elif c == "-" or c in DIGITOS:
                self.leer_numero() 
            elif c == "-" or c in DIGITOS:
                self.leer_numero()   

            else:                                   # por ahora todo lo demás es error
                self.agregar_error(c, "Carácter no reconocido", self.fila, self.columna)
                self.avanzar()

        return self.tokens, self.errores
    
    def leer_cadena(self):
        fila, columna = self.fila, self.columna   # dónde empieza la cadena
        lexema = '"'
        self.avanzar()                            # consume la comilla de apertura

        while self.pos < len(self.texto):
            c = self.texto[self.pos]
            if c == '"':                          # q1 -> q2: cadena completa
                lexema += c
                self.avanzar()
                self.agregar_token(lexema, "CADENA", fila, columna)
                return
            if c == "\n":                         # no se permiten saltos de línea
                break
            lexema += c                           # q1 -> q1
            self.avanzar()

        self.agregar_error(lexema, "Cadena sin cerrar", fila, columna)

    def leer_numero(self):
        fila, columna = self.fila, self.columna
        lexema = ""
        estado = 0

        while self.pos < len(self.texto):
            c = self.texto[self.pos]

            if estado == 0:
                if c == "-":
                    estado = 1
                else:                      # el que llama garantiza que es dígito
                    estado = 2
            elif estado == 1:
                if c in DIGITOS:
                    estado = 2
                else:
                    break
            elif estado == 2:
                if c in DIGITOS:
                    estado = 2
                elif c == ".":
                    estado = 3
                else:
                    break
            elif estado == 3:
                if c in DIGITOS:
                    estado = 4
                else:
                    break
            elif estado == 4:
                if c in DIGITOS:
                    estado = 4
                else:
                    break

            lexema += c
            self.avanzar()

        if estado in (2, 4):               # estados finales
            self.agregar_token(lexema, "NUMERO", fila, columna)
        else:
            self.agregar_error(lexema, "Número mal formado", fila, columna)
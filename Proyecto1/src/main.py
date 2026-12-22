import os
from lexer import Lexer
from parser import Parser
from evaluador import ejecutar
from interfaz import App

if __name__ == "__main__":
    App().mainloop()


def leer_archivo(ruta):
    with open(ruta, "r", encoding="utf-8-sig") as f:
        return f.read()


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(base, "..", "pruebas", "03_complejo.lson")

    lexer = Lexer(leer_archivo(ruta))
    tokens, errores_lex = lexer.analizar()

    parser = Parser(tokens)
    datos = parser.analizar()

    todos = errores_lex + parser.errores
    filas = ejecutar(datos.get("Operaciones", []), todos)

    for f in filas:
        print(f)
    for e in todos:
        print(f"ERROR [{e.categoria}] {e.lexema} - {e.descripcion} ({e.fila}, {e.columna})")


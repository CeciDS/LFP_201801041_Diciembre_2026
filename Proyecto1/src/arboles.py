import subprocess
from reportes import CARNET, SALIDA

COLORES = {
    "amarillo": "yellow", "rojo": "red", "azul": "blue", "verde": "green",
    "negro": "black", "blanco": "white", "gris": "gray", "naranja": "orange",
    "morado": "purple", "celeste": "lightblue", "rosado": "pink", "cafe": "brown",
}
FORMAS = {
    "circulo": "circle", "rectangulo": "box", "rombo": "diamond",
    "elipse": "ellipse", "triangulo": "triangle", "hexagono": "hexagon",
}


def normalizar(texto):
    """Minúsculas y sin tildes, para comparar 'Círculo' con 'circulo'."""
    return texto.lower().translate(str.maketrans("áéíóú", "aeiou")).strip()


def fmt(numero):
    """20.0 se muestra como 20, y 9.75 como 9.75."""
    return str(int(numero)) if numero == int(numero) else str(numero)


def construir_dot(operacion, estilo):
    lineas = []
    contador = [0]

    def visitar(nodo):
        contador[0] += 1
        id_nodo = f"n{contador[0]}"
        if isinstance(nodo, dict):
            etiqueta = f'{nodo["operacion"]}\\n{fmt(nodo["resultado"])}'
            lineas.append(f'  {id_nodo} [label="{etiqueta}"];')
            for i, hijo in enumerate(nodo["operandos"], 1):
                id_hijo = visitar(hijo)
                lineas.append(f'  {id_nodo} -> {id_hijo} [label="Valor{i}"];')
        else:
            lineas.append(f'  {id_nodo} [label="{fmt(nodo)}"];')
        return id_nodo

    visitar(operacion)
    titulo = estilo["texto"].replace('"', '\\"')
    return (
        "digraph Arbol {\n"
        f'  label="{titulo}"; labelloc="t"; fontsize=18;\n'
        f'  node [shape={estilo["forma"]}, style=filled, '
        f'fillcolor="{estilo["fondo"]}", fontcolor="{estilo["fuente"]}"];\n'
        + "\n".join(lineas) + "\n}\n"
    )


def generar_arboles(datos):
    """Crea un .dot y un .png por cada operación válida. Devuelve las rutas de los .png."""
    SALIDA.mkdir(exist_ok=True)
    estilo = {
        "texto": datos.get("Texto", ""),
        "fondo": COLORES.get(normalizar(datos.get("Color-Fondo-Nodo", "")), "white"),
        "fuente": COLORES.get(normalizar(datos.get("Color-Fuente-Nodo", "")), "black"),
        "forma": FORMAS.get(normalizar(datos.get("Forma-Nodo", "")), "ellipse"),
    }

    rutas = []
    for i, op in enumerate(datos.get("Operaciones", []), 1):
        if "resultado" not in op:            # la operación falló al ejecutarse
            continue
        ruta_dot = SALIDA / f"ARBOL_{CARNET}_{i}.dot"
        ruta_png = SALIDA / f"ARBOL_{CARNET}_{i}.png"
        ruta_dot.write_text(construir_dot(op, estilo), encoding="utf-8")
        try:
            subprocess.run(["dot", "-Tpng", str(ruta_dot), "-o", str(ruta_png)],
                           check=True, capture_output=True)
            rutas.append(ruta_png)
        except (FileNotFoundError, subprocess.CalledProcessError):
            pass                              # Graphviz no disponible: queda el .dot
    return rutas
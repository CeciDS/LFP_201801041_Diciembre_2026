import json
from html import escape
from pathlib import Path

CARNET = "201801041"          
SALIDA = Path(__file__).resolve().parent.parent / "salida"


def tabla_html(titulo, encabezados, filas):
    cabecera = "".join(f"<th>{escape(h)}</th>" for h in encabezados)
    cuerpo = ""
    for fila in filas:
        celdas = "".join(f"<td>{escape(str(c))}</td>" for c in fila)
        cuerpo += f"<tr>{celdas}</tr>\n"
    return (f"<h2>{escape(titulo)}</h2>\n"
            f"<table>\n<tr>{cabecera}</tr>\n{cuerpo}</table>\n")


def generar_html(tokens, errores, filas_ops):
    SALIDA.mkdir(exist_ok=True)

    lexemas = [(t.numero, t.lexema, t.tipo, t.fila, t.columna) for t in tokens]
    errs = [(e.numero, e.categoria, e.lexema, e.descripcion, e.fila, e.columna)
            for e in errores]

    pagina = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>RESULTADOS_{CARNET}</title>
<style>
  body {{ font-family: Arial, sans-serif; margin: 30px; }}
  table {{ border-collapse: collapse; margin-bottom: 30px; }}
  th, td {{ border: 1px solid #999; padding: 6px 12px; text-align: left; }}
  th {{ background: #1f4e9c; color: white; }}
  tr:nth-child(even) {{ background: #f2f2f2; }}
</style>
</head>
<body>
<h1>Resultados del análisis LSON</h1>
{tabla_html("Tabla de lexemas", ("No.", "Lexema", "Tipo de token", "Fila", "Columna"), lexemas)}
{tabla_html("Tabla de errores", ("No.", "Categoría", "Lexema", "Descripción", "Fila", "Columna"), errs)}
{tabla_html("Tabla de operaciones", ("No.", "Operación", "Operandos", "Resultado", "Estado"), filas_ops)}
</body>
</html>
"""
    ruta = SALIDA / f"RESULTADOS_{CARNET}.html"
    ruta.write_text(pagina, encoding="utf-8")
    return ruta


def generar_json_errores(errores):
    SALIDA.mkdir(exist_ok=True)
    datos = {"errores": [
        {"numero": e.numero, "categoria": e.categoria, "lexema": e.lexema,
         "descripcion": e.descripcion, "fila": e.fila, "columna": e.columna}
        for e in errores
    ]}
    ruta = SALIDA / f"ERRORES_{CARNET}.json"
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return ruta
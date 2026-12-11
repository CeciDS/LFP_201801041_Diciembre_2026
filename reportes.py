
import os
from datetime import datetime
from html import escape

# La carpeta Reportes queda junto a este archivo (dentro de Practica1),
# sin importar desde dónde se ejecute el programa.

CARPETA_REPORTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Reportes")

ESTILO = """
body { font-family: Arial, sans-serif; margin: 2rem; color: #222; }
h1 { color: #1f4e9c; }
p.fecha { color: #666; font-size: 0.9rem; }
table { border-collapse: collapse; width: 100%; }
th { background: #1f4e9c; color: #fff; padding: 8px; text-align: left; }
td { padding: 8px; border-bottom: 1px solid #ddd; }
tr:nth-child(even) { background: #f3f6fb; }
td.num { text-align: right; }
td.vacio { text-align: center; color: #888; }
"""


# ------------------------------------------------------------- formato
def _decimal(valor):
    """Número con 2 decimales; None se muestra como guion."""
    if valor is None:
        return "-"
    return "{:.2f}".format(valor)


def _porcentaje(valor):
    return "{:.2f}%".format(valor)


def _celda(valor, numerica=False):
    """Una celda <td>. El texto siempre se escapa para no romper el HTML."""
    clase = ' class="num"' if numerica else ""
    return "<td" + clase + ">" + escape(str(valor)) + "</td>"


def _construir_pagina(titulo, encabezados, filas_html):
    """Arma el documento HTML completo."""
    partes = []
    partes.append("<!DOCTYPE html>")
    partes.append('<html lang="es">')
    partes.append("<head>")
    partes.append('<meta charset="UTF-8">')
    partes.append("<title>" + escape(titulo) + "</title>")
    partes.append("<style>" + ESTILO + "</style>")
    partes.append("</head>")
    partes.append("<body>")
    partes.append("<h1>" + escape(titulo) + "</h1>")
    ahora = datetime.now().strftime("%d/%m/%Y %H:%M")
    partes.append('<p class="fecha">Generado el ' + ahora + "</p>")
    partes.append("<table>")
    partes.append("<tr>")
    for encabezado in encabezados:
        partes.append("<th>" + escape(encabezado) + "</th>")
    partes.append("</tr>")
    if len(filas_html) == 0:
        partes.append(
            '<tr><td class="vacio" colspan="' + str(len(encabezados)) + '">Sin datos para mostrar</td></tr>'
        )
    for fila in filas_html:
        partes.append("<tr>" + fila + "</tr>")
    partes.append("</table>")
    partes.append("</body>")
    partes.append("</html>")
    return "\n".join(partes)


def _guardar(nombre_archivo, contenido, carpeta):
    """Crea la carpeta si no existe y escribe el archivo en UTF-8."""
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, nombre_archivo)
    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(contenido)
    return ruta


# ------------------------------------------------------------- reportes
def generar_reporte_estadisticas(filas, carpeta=CARPETA_REPORTES):
    """Reporte 1: estadísticas generales por curso."""
    encabezados = ["Código", "Curso", "Estudiantes", "Promedio", "Máxima",
                   "Mínima", "Desv. estándar", "Mediana"]
    filas_html = []
    for f in filas:
        filas_html.append(
            _celda(f["codigo"]) + _celda(f["nombre"])
            + _celda(f["cantidad"], True)
            + _celda(_decimal(f["promedio"]), True)
            + _celda(_decimal(f["maxima"]), True)
            + _celda(_decimal(f["minima"]), True)
            + _celda(_decimal(f["desviacion"]), True)
            + _celda(_decimal(f["mediana"]), True)
        )
    pagina = _construir_pagina("Reporte 1: Estadísticas generales por curso",
                               encabezados, filas_html)
    return _guardar("reporte1_estadisticas_curso.html", pagina, carpeta)


def generar_reporte_rendimiento(filas, carpeta=CARPETA_REPORTES):
    """Reporte 2: rendimiento por estudiante."""
    encabezados = ["Carnet", "Nombre completo", "Promedio general",
                   "Aprobados", "Reprobados", "Créditos acumulados"]
    filas_html = []
    for f in filas:
        filas_html.append(
            _celda(f["carnet"]) + _celda(f["nombre_completo"])
            + _celda(_decimal(f["promedio"]), True)
            + _celda(f["aprobados"], True)
            + _celda(f["reprobados"], True)
            + _celda(f["creditos"], True)
        )
    pagina = _construir_pagina("Reporte 2: Rendimiento por estudiante",
                               encabezados, filas_html)
    return _guardar("reporte2_rendimiento_estudiante.html", pagina, carpeta)


def generar_reporte_top_cursos(filas, carpeta=CARPETA_REPORTES):
    """Reporte 3: top 10 cursos con mayor cantidad de estudiantes."""
    encabezados = ["Posición", "Código", "Curso", "Estudiantes"]
    filas_html = []
    for f in filas:
        filas_html.append(
            _celda(f["posicion"], True) + _celda(f["codigo"])
            + _celda(f["nombre"]) + _celda(f["cantidad"], True)
        )
    pagina = _construir_pagina("Reporte 3: Top 10 cursos con mayor cantidad de estudiantes",
                               encabezados, filas_html)
    return _guardar("reporte3_top10_cursos.html", pagina, carpeta)


def generar_reporte_reprobacion(filas, carpeta=CARPETA_REPORTES):
    """Reporte 4: cursos con mayor índice de reprobación."""
    encabezados = ["Código", "Curso", "Total estudiantes", "Aprobados",
                   "Reprobados", "% reprobación"]
    filas_html = []
    for f in filas:
        filas_html.append(
            _celda(f["codigo"]) + _celda(f["nombre"])
            + _celda(f["total"], True)
            + _celda(f["aprobados"], True)
            + _celda(f["reprobados"], True)
            + _celda(_porcentaje(f["porcentaje"]), True)
        )
    pagina = _construir_pagina("Reporte 4: Cursos con mayor índice de reprobación",
                               encabezados, filas_html)
    return _guardar("reporte4_reprobacion.html", pagina, carpeta)
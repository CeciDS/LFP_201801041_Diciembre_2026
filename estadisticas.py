
import math

NOTA_APROBACION = 61


# ---------------------------------------------------------------- básicas
def promedio(valores):
    """Promedio aritmético. Lista vacía -> None."""
    if len(valores) == 0:
        return None
    total = 0.0
    for valor in valores:
        total += valor
    return total / len(valores)


def mediana(valores):
    """Mediana. Lista vacía -> None."""
    if len(valores) == 0:
        return None
    ordenados = sorted(valores)
    n = len(ordenados)
    medio = n // 2
    if n % 2 == 1:
        return ordenados[medio]
    return (ordenados[medio - 1] + ordenados[medio]) / 2


def desviacion(valores, muestral=False):
    """Desviación estándar. Poblacional por defecto (divide entre n)."""
    n = len(valores)
    if n == 0:
        return None
    if muestral and n < 2:
        return None
    media = promedio(valores)
    suma = 0.0
    for valor in valores:
        suma += (valor - media) ** 2
    divisor = (n - 1) if muestral else n
    return math.sqrt(suma / divisor)


# ------------------------------------------------------------- agrupación
def _notas_por_curso(notas):
    """{codigo: [nota, nota, ...]} usando todas las notas."""
    grupos = {}
    for registro in notas:
        codigo = registro["codigo"]
        if codigo not in grupos:
            grupos[codigo] = []
        grupos[codigo].append(registro["nota"])
    return grupos


def _notas_por_curso_y_estudiante(notas):
    """{codigo: {carnet: [notas]}} para contar estudiantes una sola vez."""
    grupos = {}
    for registro in notas:
        codigo = registro["codigo"]
        carnet = registro["carnet"]
        if codigo not in grupos:
            grupos[codigo] = {}
        if carnet not in grupos[codigo]:
            grupos[codigo][carnet] = []
        grupos[codigo][carnet].append(registro["nota"])
    return grupos


def _aprobo(lista_notas):
    """True si alguna de las notas es aprobatoria."""
    for nota in lista_notas:
        if nota >= NOTA_APROBACION:
            return True
    return False


# --------------------------------------------------------------- reportes
def estadisticas_por_curso(cursos, notas):
    """Reporte 1. Una fila por curso (los cursos sin notas salen con cantidad 0)."""
    todas = _notas_por_curso(notas)
    por_estudiante = _notas_por_curso_y_estudiante(notas)
    filas = []
    for codigo in cursos:
        valores = todas.get(codigo, [])
        fila = {
            "codigo": codigo,
            "nombre": cursos[codigo]["nombre"],
            "cantidad": len(por_estudiante.get(codigo, {})),
            "promedio": promedio(valores),
            "maxima": max(valores) if valores else None,
            "minima": min(valores) if valores else None,
            "desviacion": desviacion(valores),
            "mediana": mediana(valores),
        }
        filas.append(fila)
    return filas


def rendimiento_por_estudiante(estudiantes, cursos, notas):
    """Reporte 2. Una fila por estudiante (sin notas: promedio None y ceros)."""
    por_estudiante = {}
    for registro in notas:
        carnet = registro["carnet"]
        codigo = registro["codigo"]
        if carnet not in por_estudiante:
            por_estudiante[carnet] = {}
        if codigo not in por_estudiante[carnet]:
            por_estudiante[carnet][codigo] = []
        por_estudiante[carnet][codigo].append(registro["nota"])

    filas = []
    for carnet in estudiantes:
        datos = estudiantes[carnet]
        cursos_est = por_estudiante.get(carnet, {})
        todas = []
        aprobados = 0
        reprobados = 0
        creditos = 0
        for codigo in cursos_est:
            lista = cursos_est[codigo]
            for nota in lista:
                todas.append(nota)
            if _aprobo(lista):
                aprobados += 1
                creditos += cursos[codigo]["creditos"]
            else:
                reprobados += 1
        filas.append({
            "carnet": carnet,
            "nombre_completo": datos["nombre"] + " " + datos["apellido"],
            "promedio": promedio(todas),
            "aprobados": aprobados,
            "reprobados": reprobados,
            "creditos": creditos,
        })
    return filas


def top_cursos_por_estudiantes(cursos, notas, limite=10):
    """Reporte 3. Hasta `limite` cursos con más estudiantes distintos."""
    por_estudiante = _notas_por_curso_y_estudiante(notas)
    filas = []
    for codigo in por_estudiante:
        filas.append({
            "codigo": codigo,
            "nombre": cursos[codigo]["nombre"],
            "cantidad": len(por_estudiante[codigo]),
        })
    # mayor cantidad primero; en empate, por código para que sea estable
    filas.sort(key=lambda fila: (-fila["cantidad"], fila["codigo"]))
    filas = filas[:limite]
    for posicion in range(len(filas)):
        filas[posicion]["posicion"] = posicion + 1
    return filas


def reprobacion_por_curso(cursos, notas):
    """Reporte 4. Cursos con notas, ordenados por % de reprobación descendente."""
    por_estudiante = _notas_por_curso_y_estudiante(notas)
    filas = []
    for codigo in por_estudiante:
        aprobados = 0
        reprobados = 0
        for carnet in por_estudiante[codigo]:
            if _aprobo(por_estudiante[codigo][carnet]):
                aprobados += 1
            else:
                reprobados += 1
        total = aprobados + reprobados
        filas.append({
            "codigo": codigo,
            "nombre": cursos[codigo]["nombre"],
            "total": total,
            "aprobados": aprobados,
            "reprobados": reprobados,
            "porcentaje": reprobados * 100.0 / total,
        })
    filas.sort(key=lambda fila: (-fila["porcentaje"], fila["codigo"]))
    return filas
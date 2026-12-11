
import cargador
import estadisticas
import reportes
from excepciones import ErrorLFP

MAX_ERRORES_MOSTRADOS = 20 


def mostrar_menu():
    print()
    print("========== ANÁLISIS DE RENDIMIENTO ACADÉMICO ==========")
    print("1. Cargar archivo de estudiantes")
    print("2. Cargar archivo de cursos")
    print("3. Cargar archivo de notas")
    print("4. Generar Reporte: Estadísticas por Curso")
    print("5. Generar Reporte: Rendimiento por Estudiante")
    print("6. Generar Reporte: Top 10 cursos con mayor cantidad de estudiantes")
    print("7. Generar Reporte: Cursos con Mayor Reprobación")
    print("8. Salir")


def pedir_ruta(nombre):
    """Pide la ruta de un archivo; quita comillas por si se arrastró el archivo."""
    ruta = input("Ruta del archivo de " + nombre + ": ").strip()
    if len(ruta) >= 2 and ruta[0] == ruta[-1] and ruta[0] in ("'", '"'):
        ruta = ruta[1:-1]
    return ruta


def mostrar_errores(errores):
    """Muestra las líneas ignoradas (con un tope para no inundar la consola)."""
    if len(errores) == 0:
        return
    print("Se ignoraron " + str(len(errores)) + " línea(s):")
    for mensaje in errores[:MAX_ERRORES_MOSTRADOS]:
        print("  - " + mensaje)
    if len(errores) > MAX_ERRORES_MOSTRADOS:
        print("  ... y " + str(len(errores) - MAX_ERRORES_MOSTRADOS) + " más.")


def opcion_cargar_estudiantes(datos):
    ruta = pedir_ruta("estudiantes")
    try:
        estudiantes, errores = cargador.cargar_estudiantes(ruta)
    except ErrorLFP as error:
        print("Error: " + str(error))
        return
    datos["estudiantes"] = estudiantes
    if len(datos["notas"]) > 0:
        # las notas ya cargadas se validaron contra los estudiantes anteriores
        datos["notas"] = []
        print("Aviso: se descartaron las notas cargadas; vuelve a cargar notas.lfp (opción 3).")
    print("Estudiantes cargados: " + str(len(estudiantes)))
    mostrar_errores(errores)


def opcion_cargar_cursos(datos):
    ruta = pedir_ruta("cursos")
    try:
        cursos, errores = cargador.cargar_cursos(ruta)
    except ErrorLFP as error:
        print("Error: " + str(error))
        return
    datos["cursos"] = cursos
    if len(datos["notas"]) > 0:
        datos["notas"] = []
        print("Aviso: se descartaron las notas cargadas; vuelve a cargar notas.lfp (opción 3).")
    print("Cursos cargados: " + str(len(cursos)))
    mostrar_errores(errores)


def opcion_cargar_notas(datos):
    if len(datos["estudiantes"]) == 0 or len(datos["cursos"]) == 0:
        print("Primero carga los estudiantes (1) y los cursos (2).")
        return
    ruta = pedir_ruta("notas")
    try:
        notas, errores = cargador.cargar_notas(ruta, datos["estudiantes"], datos["cursos"])
    except ErrorLFP as error:
        print("Error: " + str(error))
        return
    datos["notas"] = notas
    print("Notas cargadas: " + str(len(notas)))
    mostrar_errores(errores)


def datos_completos(datos):
    """Los reportes necesitan los tres archivos cargados."""
    if len(datos["estudiantes"]) == 0:
        print("Falta cargar el archivo de estudiantes (opción 1).")
        return False
    if len(datos["cursos"]) == 0:
        print("Falta cargar el archivo de cursos (opción 2).")
        return False
    if len(datos["notas"]) == 0:
        print("Falta cargar el archivo de notas (opción 3), o no tiene notas válidas.")
        return False
    return True


def generar(datos, opcion):
    """Calcula y genera el reporte de las opciones 4 a 7."""
    if not datos_completos(datos):
        return
    estudiantes = datos["estudiantes"]
    cursos = datos["cursos"]
    notas = datos["notas"]
    try:
        if opcion == "4":
            filas = estadisticas.estadisticas_por_curso(cursos, notas)
            ruta = reportes.generar_reporte_estadisticas(filas)
        elif opcion == "5":
            filas = estadisticas.rendimiento_por_estudiante(estudiantes, cursos, notas)
            ruta = reportes.generar_reporte_rendimiento(filas)
        elif opcion == "6":
            filas = estadisticas.top_cursos_por_estudiantes(cursos, notas)
            ruta = reportes.generar_reporte_top_cursos(filas)
        else:
            filas = estadisticas.reprobacion_por_curso(cursos, notas)
            ruta = reportes.generar_reporte_reprobacion(filas)
    except OSError as error:
        print("No se pudo escribir el reporte: " + str(error))
        return
    print("Reporte generado: " + ruta)


def main():
    datos = {"estudiantes": {}, "cursos": {}, "notas": []}
    while True:
        mostrar_menu()
        try:
            opcion = input("Elige una opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if opcion == "1":
            opcion_cargar_estudiantes(datos)
        elif opcion == "2":
            opcion_cargar_cursos(datos)
        elif opcion == "3":
            opcion_cargar_notas(datos)
        elif opcion in ("4", "5", "6", "7"):
            generar(datos, opcion)
        elif opcion == "8":
            break
        else:
            print("Opción inválida. Escribe un número del 1 al 8.")
    print("Hasta luego.")


if __name__ == "__main__":
    main()
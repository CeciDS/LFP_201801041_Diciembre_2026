
from excepciones import ArchivoNoEncontrado, DatoFaltante, FormatoInvalido


def _leer_lineas(ruta):
    """Devuelve todas las líneas del archivo. Prueba UTF-8 y luego Latin-1."""
    try:
        with open(ruta, "r", encoding="utf-8-sig") as archivo:
            return archivo.readlines()
    except FileNotFoundError:
        raise ArchivoNoEncontrado("No se encontró el archivo: " + ruta)
    except UnicodeDecodeError:
        with open(ruta, "r", encoding="latin-1") as archivo:
            return archivo.readlines()
    except OSError:
        raise ArchivoNoEncontrado("No se pudo abrir el archivo: " + ruta)


def _separar(linea, cantidad, minimo=None):
    """Separa una línea por comas y limpia espacios de cada campo.

    Acepta entre `minimo` y `cantidad` campos (si no se indica `minimo`,
    exige exactamente `cantidad`). Lanza FormatoInvalido si la cantidad no
    es válida y DatoFaltante si algún campo viene vacío.
    """
    if minimo is None:
        minimo = cantidad
    campos = []
    for campo in linea.split(","):
        campos.append(campo.strip())
    if len(campos) < minimo or len(campos) > cantidad:
        if minimo == cantidad:
            esperado = str(cantidad)
        else:
            esperado = str(minimo) + " o " + str(cantidad)
        raise FormatoInvalido(
            "se esperaban " + esperado + " campos y llegaron " + str(len(campos))
        )
    for campo in campos:
        if campo == "":
            raise DatoFaltante("hay un campo vacío")
    return campos


def _a_entero(texto, nombre):
    """Convierte a int validando con isdigit() (solo enteros positivos)."""
    if not texto.isdigit():
        raise FormatoInvalido(nombre + " debe ser un entero positivo, llegó '" + texto + "'")
    return int(texto)


def _a_nota(texto):
    """Convierte la nota a float y valida que esté entre 0 y 100."""
    try:
        nota = float(texto)
    except ValueError:
        raise FormatoInvalido("la nota '" + texto + "' no es numérica")
    if not (0 <= nota <= 100):  # también descarta nan e inf
        raise FormatoInvalido("la nota " + texto + " está fuera del rango 0-100")
    return nota


def cargar_estudiantes(ruta):
    """Lee estudiantes.lfp -> dict {carnet: {...}}."""
    estudiantes = {}
    errores = []
    numero = 0
    for linea in _leer_lineas(ruta):
        numero += 1
        if linea.strip() == "":
            continue
        try:
            # El semestre es opcional: el archivo real trae solo 3 campos.
            campos = _separar(linea, 4, 3)
            carnet, nombre, apellido = campos[0], campos[1], campos[2]
            semestre = None
            if len(campos) == 4:
                semestre = _a_entero(campos[3], "semestre")
            if carnet in estudiantes:
                raise FormatoInvalido("carnet repetido " + carnet)
            estudiantes[carnet] = {
                "carnet": carnet,
                "nombre": nombre,
                "apellido": apellido,
                "semestre": semestre,
            }
        except (FormatoInvalido, DatoFaltante) as error:
            errores.append("estudiantes línea " + str(numero) + ": " + str(error))
    return estudiantes, errores


def cargar_cursos(ruta):
    """Lee cursos.lfp -> dict {codigo: {...}}."""
    cursos = {}
    errores = []
    numero = 0
    for linea in _leer_lineas(ruta):
        numero += 1
        if linea.strip() == "":
            continue
        try:
            codigo, nombre, creditos, semestre = _separar(linea, 4)
            creditos = _a_entero(creditos, "creditos")
            semestre = _a_entero(semestre, "semestre")
            if codigo in cursos:
                raise FormatoInvalido("código repetido " + codigo)
            cursos[codigo] = {
                "codigo": codigo,
                "nombre": nombre,
                "creditos": creditos,
                "semestre": semestre,
            }
        except (FormatoInvalido, DatoFaltante) as error:
            errores.append("cursos línea " + str(numero) + ": " + str(error))
    return cursos, errores


def cargar_notas(ruta, estudiantes, cursos):
    """Lee notas.lfp -> lista de dicts. Requiere estudiantes y cursos ya cargados.

    Acepta los dos órdenes de las primeras columnas:
      codigo_curso,carnet,...   (como dice el enunciado)
      carnet,codigo_curso,...   (como venía en el archivo de ejemplo)
    Se decide mirando cuál de los dos campos existe en `cursos`.
    Las notas con carnet o curso inexistente se ignoran y se reportan.
    """
    notas = []
    errores = []
    numero = 0
    for linea in _leer_lineas(ruta):
        numero += 1
        if linea.strip() == "":
            continue
        try:
            campo1, campo2, texto_nota, ciclo, anio = _separar(linea, 5)

            if campo1 in cursos and campo2 in estudiantes:
                codigo, carnet = campo1, campo2
            elif campo2 in cursos and campo1 in estudiantes:
                codigo, carnet = campo2, campo1
            else:
                raise FormatoInvalido(
                    "curso o carnet no encontrado (" + campo1 + ", " + campo2 + ")"
                )

            nota = _a_nota(texto_nota)
            anio = _a_entero(anio, "anio")
            notas.append({
                "codigo": codigo,
                "carnet": carnet,
                "nota": nota,
                "ciclo": ciclo,
                "anio": anio,
            })
        except (FormatoInvalido, DatoFaltante) as error:
            errores.append("notas línea " + str(numero) + " ignorada: " + str(error))
    return notas, errores

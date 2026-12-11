# Manual técnico

**Práctica 1 – Lenguajes Formales y de Programación**
Estudiante: [Cecilia Judith Dieguez Solis] – Carnet [201801041]

## 1. Requerimientos técnicos

- Python 3.8 o superior, ejecutado en consola (VS Code, PyCharm o terminal).
- Solo biblioteca estándar: `os` (crear carpeta y rutas), `math` (raíz cuadrada), `datetime` (fecha del reporte) y `html` (escapar texto).

- **No se usa el módulo `re`** ni ninguna librería de patrones. La lectura y validación se hacen con `split()`, `strip()`, `isdigit()`, ciclos y condicionales.

## 2. Estructura del programa

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Menú de consola y coordinación entre módulos. Guarda los datos cargados en un diccionario. |
| `cargador.py` | Lee los archivos, separa campos con `split`, valida y devuelve los datos y los errores. |
| `estadisticas.py` | Cálculos (promedio, mediana, desviación) y agrupaciones para cada reporte. |
| `reportes.py` | Construye y guarda los 4 archivos HTML en `Reportes/`. |
| `excepciones.py` | Excepciones personalizadas: `ErrorLFP`, `ArchivoNoEncontrado`, `FormatoInvalido`, `DatoFaltante`. |

## 3. Estructuras de datos

- `estudiantes`: diccionario `{carnet: {"carnet", "nombre", "apellido", "semestre"}}`. El semestre es `None` si el archivo no lo trae.
- `cursos`: diccionario `{codigo: {"codigo", "nombre", "creditos", "semestre"}}`.
- `notas`: lista de diccionarios `{"codigo", "carnet", "nota", "ciclo", "anio"}`.
- Los carnets se guardan como texto (`str`) para no perder ceros ni depender del largo.
- Las notas se guardan como `float`.

Los diccionarios permiten relacionar los registros en tiempo constante: dado un registro de nota, se busca su curso y su estudiante por llave.

## 4. Lectura y validación (`cargador.py`)

| Función | Descripción |
|---|---|
| `_leer_lineas(ruta)` | Abre el archivo en UTF-8 (si falla, Latin-1). Lanza `ArchivoNoEncontrado` si no existe. |
| `_separar(linea, cantidad, minimo)` | `split(",")` y `strip()` a cada campo. Valida cantidad de campos y campos vacíos. |
| `_a_entero(texto, nombre)` | Valida con `isdigit()` y convierte a `int`. |
| `_a_nota(texto)` | Convierte con `float()` y valida el rango 0–100. |
| `cargar_estudiantes(ruta)` | Devuelve `(dict, errores)`. Acepta 3 o 4 campos. Rechaza carnets repetidos. |
| `cargar_cursos(ruta)` | Devuelve `(dict, errores)`. Rechaza códigos repetidos. |
| `cargar_notas(ruta, estudiantes, cursos)` | Devuelve `(lista, errores)`. Ignora notas cuyo carnet o curso no existe. |

Principios:

- Una línea inválida **no detiene** la carga: se guarda un mensaje con su número de línea y se continúa.
- Las líneas vacías se omiten sin error.
- En `notas` se aceptan los dos órdenes de las primeras columnas (`codigo,carnet` o `carnet,codigo`). Se decide mirando cuál campo existe en `cursos`.
- Nada está "quemado": las rutas se piden con `input()` y todo se calcula de lo leído.

## 5. Cálculos (`estadisticas.py`)

- **Promedio:** suma de valores entre la cantidad.
- **Mediana:** se ordena la lista; si la cantidad es impar es el valor central, si es par es el promedio de los dos centrales.
- **Desviación estándar poblacional:** `sqrt( Σ(x − media)² / n )`. Se eligió poblacional porque se analiza el total de notas registradas, no una muestra. Existe el parámetro `muestral=True` que divide entre `n − 1`.
- **Aprobado:** nota >= 61. **Reprobado:** nota < 61.
- **% de reprobación:** `reprobados * 100 / total de estudiantes del curso`.

### Criterio para notas repetidas

Un estudiante puede tener más de una nota en el mismo curso (distinto ciclo o año):

- Reporte 1 usa **todas** las notas para promedio, máxima, mínima, desviación y mediana.
- La cantidad de estudiantes cuenta a cada estudiante **una sola vez** por curso.
- Un curso cuenta como **aprobado** si el estudiante tiene al menos una nota >= 61; si no, cuenta como reprobado.
- Los **créditos acumulados** suman los créditos de los cursos aprobados, sin repetir un curso.

### Funciones por reporte

| Función | Reporte |
|---|---|
| `estadisticas_por_curso(cursos, notas)` | 1: estadísticas por curso (los cursos sin notas salen con cantidad 0 y `-`) |
| `rendimiento_por_estudiante(estudiantes, cursos, notas)` | 2: promedio, aprobados, reprobados, créditos |
| `top_cursos_por_estudiantes(cursos, notas, limite=10)` | 3: ordena por cantidad descendente (empate: por código) |
| `reprobacion_por_curso(cursos, notas)` | 4: ordena por % de reprobación descendente (empate: por código) |

## 6. Generación de HTML (`reportes.py`)

- `_construir_pagina` arma el documento con encabezados, estilo CSS y tabla.
- `_celda` escapa el texto con `html.escape` para que símbolos como `<` o `&` no rompan la página.
- `_guardar` crea `Reportes/` con `os.makedirs(..., exist_ok=True)` y escribe en UTF-8.
- La carpeta `Reportes` queda dentro de `Practica1`, sin importar desde dónde se ejecute.

## 7. Diagramas

Ver [diagrama_flujo.md](diagrama_flujo.md): proceso general, lectura con `split` y relación de registros.

## 8. Observaciones

- El archivo real de estudiantes trae 3 campos (sin semestre), aunque el enunciado indica 4. Se aceptan ambos.
- El archivo real de notas trae `carnet,codigo_curso`, al revés del enunciado. Se aceptan ambos órdenes.
- Los cursos sin notas no aparecen en los reportes 3 y 4.

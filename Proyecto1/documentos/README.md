# Proyecto 1: Analizador Léxico en LSON

**Universidad de San Carlos de Guatemala**
Facultad de Ingeniería · Ingeniería en Ciencias y Sistemas
Lenguajes Formales y de Programación

- **Estudiante:** [Cecilia Judith Dieguez Solis]
- **Carnet:** 201801041

## Descripción

Aplicación de escritorio en Python que lee archivos en **LSON** (un formato propio inspirado en JSON), reconoce sus lexemas con un **autómata finito determinista implementado manualmente**, valida su estructura, ejecuta las operaciones matemáticas que contiene (incluyendo operaciones anidadas) y muestra los resultados en tablas y árboles.

Detecta tres tipos de error, siempre con fila y columna:

| Categoría | Ejemplo |
|---|---|
| Léxico | Un símbolo no reconocido como `@`, una cadena sin cerrar, un número como `7.` |
| Estructura | Punto y coma faltante, falta la clave `Operaciones`, operación inexistente |
| Ejecución matemática | División entre cero, raíz par de un negativo, tangente de 90 grados |

## Requisitos

| Recurso | Versión usada | Nota |
|---|---|---|
| Python | 3.14 | Cualquier versión reciente de Python 3 debería funcionar |
| Tkinter | Incluido con Python | Se verifica con `python -m tkinter` |
| Graphviz | 14.1.0 | Necesario para dibujar los árboles. Se verifica con `dot -V` |

No se necesita instalar paquetes con `pip`. Funciona en Windows y en sistemas operativos libres que tengan Python, Tkinter y Graphviz.

## Cómo ejecutar

1. Clona el repositorio:

   ```
   git clone <URL-del-repositorio>
   cd <carpeta-del-repositorio>/Proyecto1
   ```

2. Ejecuta la aplicación:

   ```
   python src/main.py
   ```

   En Linux puede ser `python3 src/main.py`.

3. Carnet de los archivos de salida: se define en la constante `CARNET` de `src/reportes.py`.

## Uso rápido

1. **Archivo, Abrir** y elige un archivo `.lson` (por ejemplo, de la carpeta `pruebas`).
2. Edita el texto si quieres y guarda con **Archivo, Guardar** o **Guardar como**.
3. **Archivo, Analizar** para ejecutar el análisis. Se llenan las pestañas **Lexemas**, **Errores**, **Operaciones** y **Árboles**.
4. **Archivo, Errores** lleva directamente a la tabla de errores del último análisis.
5. El menú **Ayuda** abre el Manual de Usuario y el Manual Técnico, y muestra los datos del estudiante.

Más detalle en el Manual de Usuario (`docs/manual_usuario.pdf`).

## Archivos de salida

Cada análisis escribe en la carpeta `salida/`:

| Archivo | Contenido |
|---|---|
| `RESULTADOS_201801041.html` | Tablas de lexemas, errores y operaciones |
| `ERRORES_201801041.json` | Errores con categoría, lexema, descripción, fila y columna |
| `ARBOL_201801041_N.png` | Árbol de cada operación correcta (N es el número de la tabla de operaciones) |
| `ARBOL_201801041_N.dot` | El mismo árbol en formato Graphviz |

Los archivos se sobrescriben en cada análisis. En `salida/ejemplo_04/` se conservan los resultados de `04_errores.lson` como ejemplo.

## Estructura del repositorio

```
Proyecto1/
├── README.md
├── src/
│   ├── main.py          punto de entrada
│   ├── lexer.py         AFD y analizador léxico
│   ├── parser.py        validación de estructura
│   ├── evaluador.py     ejecución de operaciones
│   ├── reportes.py      tablas HTML y JSON de errores
│   ├── arboles.py       árboles con Graphviz
│   └── interfaz.py      interfaz gráfica (Tkinter)
├── pruebas/             archivos .lson válidos e inválidos
├── docs/                manuales y diagrama del AFD
└── salida/              reportes y árboles generados
```

## Archivos de prueba

| Archivo | Contenido | Resultado esperado |
|---|---|---|
| `01_sencillo.lson` | Operaciones básicas | 0 errores, 4 operaciones |
| `02_intermedio.lson` | Anidamiento de un nivel | 0 errores, 4 operaciones |
| `03_complejo.lson` | Anidamiento de tres niveles, trigonometría, INVERSO y MOD | 0 errores, 5 operaciones |
| `04_errores.lson` | Errores léxico, de estructura y de ejecución | 7 errores (1 léxico, 1 de estructura, 5 de ejecución) |

## Operaciones soportadas

`SUMA`, `RESTA`, `MULTIPLICACION`, `DIVISION`, `POTENCIA`, `RAIZ`, `MOD` (dos valores) e `INVERSO`, `SENO`, `COSENO`, `TANGENTE` (un valor, ángulos en grados).

## Restricciones cumplidas

- No se usa el módulo `re` ni librerías de análisis léxico o sintáctico.
- El archivo LSON se recorre carácter por carácter con un AFD propio; no se usa `json.load()`.
- El módulo `json` se usa únicamente para escribir `ERRORES_<CARNET>.json`.
- Interfaz con Tkinter y árboles con Graphviz, ambos permitidos.

## Documentación

- [Manual de Usuario](manual_usuario.pdf)
- [Manual Técnico](manual_tecnico.pdf) 

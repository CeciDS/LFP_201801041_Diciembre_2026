# Manual de usuario

Estudiante: [Cecilia Judith Dieguez Solis] – Carnet [20801041]

## 1. Requisitos

- Tener Python 3.8 o superior instalado. Para comprobarlo: `python --version`.
- Tener los tres archivos de datos: `estudiantes.lfp`, `cursos.lfp` y `notas.lfp` 

## 2. Cómo iniciar el programa

1. Abrir una consola (o la terminal de VS Code).
2. Entrar a la carpeta del proyecto: `cd Practica1`
3. Ejecutar: `python main.py`

![Menú principal](capturas/menu.png)

## 3. Menú principal

| Opción | Qué hace |
|---|---|
| 1 | Cargar archivo de estudiantes |
| 2 | Cargar archivo de cursos |
| 3 | Cargar archivo de notas |
| 4 | Generar reporte de estadísticas por curso |
| 5 | Generar reporte de rendimiento por estudiante |
| 6 | Generar reporte Top 10 de cursos con más estudiantes |
| 7 | Generar reporte de cursos con mayor reprobación |
| 8 | Salir |

## 4. Cargar los archivos

Hay que cargarlos **en este orden**: primero 1 y 2, después 3.

1. Escribir `1` y Enter. Escribir la ruta, por ejemplo `datos/estudiantes.lfp`.
2. Escribir `2` y Enter. Escribir la ruta, por ejemplo `datos/cursos.lfp`.
3. Escribir `3` y Enter. Escribir la ruta, por ejemplo `datos/notas.lfp`.

Si todo está bien, el programa muestra la cantidad de registros leídos:

```
Estudiantes cargados: 10
Cursos cargados: 50
Notas cargadas: 55
```

Si alguna línea tiene un problema, el programa la ignora y lo avisa, por ejemplo:

```
Se ignoraron 1 línea(s):
  - notas línea 3 ignorada: la nota 'abc' no es numérica
```

> **[CAPTURA 2: carga de los tres archivos]**

También se puede arrastrar el archivo a la consola para pegar su ruta.

## 5. Generar los reportes

Con los tres archivos cargados, elegir 4, 5, 6 o 7. El programa muestra la ruta del archivo creado:

```
Reporte generado: .../Practica1/Reportes/reporte1_estadisticas_curso.html
```

Los reportes quedan en la carpeta `Reportes`. Se abren con doble clic o arrastrándolos al navegador.

| Archivo | Contenido |
|---|---|
| `reporte1_estadisticas_curso.html` | Por curso: estudiantes, promedio, máxima, mínima, desviación, mediana |
| `reporte2_rendimiento_estudiante.html` | Por estudiante: promedio, aprobados, reprobados, créditos |
| `reporte3_top10_cursos.html` | Cursos con más estudiantes |
| `reporte4_reprobacion.html` | Cursos ordenados por % de reprobación |

> **[CAPTURA 3: menú generando los 4 reportes]**
> **[CAPTURA 4: reporte 1 abierto en el navegador]**
> **[CAPTURA 5: reporte 2 abierto en el navegador]**
> **[CAPTURA 6: reporte 3 abierto en el navegador]**
> **[CAPTURA 7: reporte 4 abierto en el navegador]**

## 6. Mensajes y problemas comunes

| Mensaje | Causa | Solución |
|---|---|---|
| `No se encontró el archivo` | La ruta está mal escrita | Revisar la ruta o arrastrar el archivo |
| `Primero carga los estudiantes (1) y los cursos (2)` | Se intentó cargar notas antes | Cargar 1 y 2 primero |
| `Falta cargar el archivo de ...` | Se pidió un reporte sin datos | Cargar el archivo indicado |
| `Opción inválida` | Se escribió algo distinto de 1 a 8 | Escribir un número del menú |
| Se descartaron las notas | Se recargaron estudiantes o cursos | Volver a cargar notas (opción 3) |

## 7. Salir

Escribir `8` y Enter.

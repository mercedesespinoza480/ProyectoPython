# Proceso de consulta de causas en Python

Este documento describe el algoritmo del proyecto `ConsultaPython`: qué entra, qué se calcula, qué decisiones toma y qué muestra. Sirve para entender el programa y para armar el mismo flujo dentro de RAPTOR.

El programa no modifica el API en C# ni el front Angular. Todo este proceso vive en:

- `main.py`: página, validaciones, decisiones y diccionarios
- `api_judicial.py`: llamadas a la API de la Función Judicial
- `templates`: pantallas de búsqueda, causas, incidentes y actuaciones

## Qué resuelve

El usuario busca una causa judicial. Si la API responde, el programa guarda el resultado en diccionarios y permite bajar un nivel: de la causa a sus incidentes, y del incidente a sus actuaciones.

## Diccionarios

Los tres diccionarios empiezan vacíos al abrir la página. Solo reciben datos cuando la API responde bien.

| Diccionario | Clave | Qué guarda | Cuándo se llena | Función |
| --- | --- | --- | --- | --- |
| `causas` | número de juicio | delito, estado, fecha y materia | después de buscar | `llenar_causas` |
| `incidentes` | número de juicio | judicatura, incidente y litigantes | al elegir una causa | `llenar_incidentes` |
| `actuaciones` | id del incidente | fecha, tipo, actividad y archivo | al elegir un incidente | `llenar_actuaciones` |

Antes de guardar causas, el programa vacía ese diccionario. Así cada búsqueda reemplaza el resultado anterior.

## Entrada de datos

La pantalla de búsqueda lee estos campos:

- Número de causa
- Provincia
- Número de fiscalía
- Tipo de acción
- Cédula y nombre del actor
- Cédula y nombre del demandado
- Página (empieza en 1)
- Tamaño de página (de 1 a 100)

El número de causa puede escribirse con guiones, por ejemplo `17203-2020-00640`. `api_judicial.py` quita los guiones antes de consultar, porque la API busca el juicio solo con dígitos.

## Proceso, en el orden en que ocurre

1. Abrir la página de búsqueda. Los diccionarios están vacíos.
2. Leer los filtros del formulario.
3. Decidir si hay al menos un criterio. Página y tamaño no cuentan como criterio.
4. Si no hay criterio, mostrar "Ingrese al menos un criterio de búsqueda" y volver al formulario.
5. Decidir si la página y el tamaño son válidos.
6. Si no lo son, mostrar el aviso y volver al formulario.
7. Consultar la API `buscarCausas` y llenar el diccionario `causas`.
8. Si la API no responde, mostrar el error y quedarse en la búsqueda. `causas` no se llena.
9. Si `causas` queda vacío, mostrar "No se encontraron causas con los filtros indicados".
10. Si hay causas, mostrar la lista: juicio, delito o materia, fecha y estado.
11. El usuario elige una causa o vuelve a buscar.
12. Si vuelve, regresar al paso 1.
13. Si elige una causa que no está en el diccionario, pedir que busque de nuevo.
14. Consultar la API de incidentes y llenar `incidentes` con la clave de ese juicio.
15. Si la API de incidentes falla, mostrar el error y regresar a la lista de causas.
16. Si no hay incidentes, mostrar el aviso y permanecer en esa pantalla.
17. Si hay incidentes, mostrar judicatura, ciudad, número de incidente, actor y demandado.
18. El usuario elige un incidente.
19. Consultar la API de actuaciones y llenar `actuaciones` con la clave de ese incidente.
20. Si la API de actuaciones falla, mostrar el error y volver a los incidentes.
21. Si no hay actuaciones, mostrar el aviso.
22. Si hay actuaciones, mostrar fecha, tipo, actividad, código y archivo.
23. Preguntar si desea otra consulta. Si sí, volver al paso 1. Si no, terminar.

## Decisiones

| Pregunta | Sí | No |
| --- | --- | --- |
| ¿Hay al menos un criterio? | Seguir a validar página | Pedir datos de nuevo |
| ¿La página y el tamaño son válidos? | Consultar causas | Pedir datos de nuevo |
| ¿La API de causas respondió bien? | Revisar si hay causas | Mostrar el error |
| ¿El diccionario causas tiene elementos? | Mostrar la lista | Avisar que no hay causas |
| ¿El usuario vuelve a la búsqueda? | Abrir el formulario | Consultar incidentes |
| ¿La causa elegida está en el diccionario? | Consultar incidentes | Volver al inicio |
| ¿La API de incidentes respondió bien? | Revisar si hay incidentes | Mostrar el error y volver a causas |
| ¿Hay incidentes? | Mostrar la lista | Avisar que la causa no tiene incidentes |
| ¿La API de actuaciones respondió bien? | Revisar si hay actuaciones | Mostrar el error y volver a incidentes |
| ¿Hay actuaciones? | Mostrar la lista | Avisar que no hay actuaciones |
| ¿Desea otra consulta? | Volver a la búsqueda | Fin |

## Salidas

- Mensaje cuando faltan criterios o la página no es válida
- Mensaje cuando la API falla
- Lista de causas guardadas en el diccionario
- Lista de incidentes de la causa elegida
- Lista de actuaciones del incidente elegido
- Aviso cuando una lista llega vacía

## Relación con el código

| Paso del proceso | Dónde está |
| --- | --- |
| Leer filtros y decidir si hay criterio | `leer_filtros` y `hay_criterio` en `main.py` |
| Validar página y tamaño | `pagina_valida` en `main.py` |
| Consultar y llenar causas | `buscar` en `main.py` y `buscar_causas` en `api_judicial.py` |
| Consultar y llenar incidentes | `ver_incidentes` y `obtener_incidentes` |
| Consultar y llenar actuaciones | `ver_actuaciones` y `obtener_actuaciones` |
| Mostrar cada resultado | `templates\busqueda.html`, `causas.html`, `incidentes.html`, `actuaciones.html` |

# Cómo pasarlo a RAPTOR

No se puede exportar un archivo que RAPTOR abra y convierta solo en el diagrama.

RAPTOR guarda el flujo en un archivo `.rap`. Ese formato es interno del programa: las versiones antiguas usan un archivo binario y la versión nueva usa un XML propio. No hay una opción para importar Python, Word, Markdown ni un dibujo. Un `.rap` escrito a mano, sin conocer la versión exacta instalada en el computador, puede no abrir. La materia además pide que el diagrama se elabore y se guarde desde RAPTOR.

Lo que sí queda listo es el texto de cada símbolo. En RAPTOR se inserta el símbolo, se pega el texto y se conecta la flecha indicada.

Símbolos:

- Óvalo: inicio o fin
- Paralelogramo: entrada o salida
- Rectángulo: proceso
- Rombo: decisión, con una flecha Sí y una flecha No

## Símbolos para dibujar

1. Óvalo: `Inicio`
2. Rectángulo: `Crear los diccionarios causas, incidentes y actuaciones. Empiezan vacíos y solo se llenan al consultar la API`
3. Paralelogramo de entrada: `Leer número de causa, provincia, fiscalía, tipo de acción, cédula, nombre, página y tamaño`
4. Rombo: `¿Hay al menos un criterio?`
   - No: paralelogramo de salida `Pedir al menos un criterio`, y volver al símbolo 3
   - Sí: continuar
5. Rombo: `¿La página y el tamaño son válidos?`
   - No: paralelogramo de salida `Pedir página y tamaño válidos`, y volver al símbolo 3
   - Sí: continuar
6. Rectángulo: `Consultar la API de la Función Judicial y guardar la respuesta en el diccionario causas`
7. Rombo: `¿La consulta a la API respondió bien?`
   - No: paralelogramo de salida `Mostrar el error de la API`, y saltar al símbolo 20
   - Sí: continuar
8. Rombo: `¿El diccionario causas recibió datos de la API?`
   - No: paralelogramo de salida `No se encontraron causas`, y saltar al símbolo 20
   - Sí: continuar
9. Paralelogramo de salida: `Mostrar la lista de causas`
10. Paralelogramo de entrada: `Elegir una causa o volver a buscar`
11. Rombo: `¿Volver a la búsqueda?`
    - Sí: volver al símbolo 2
    - No: continuar
12. Rectángulo: `Consultar la API y guardar los incidentes en el diccionario incidentes`
13. Rombo: `¿La consulta a la API trajo incidentes para el diccionario?`
    - No: paralelogramo de salida `Mostrar el error o el aviso de incidentes`, y volver al símbolo 9
    - Sí: continuar
14. Paralelogramo de salida: `Mostrar la lista de incidentes`
15. Paralelogramo de entrada: `Elegir un incidente`
16. Rectángulo: `Consultar la API y guardar el resultado en el diccionario actuaciones`
17. Rombo: `¿La consulta a la API trajo actuaciones para el diccionario?`
    - No: paralelogramo de salida `Mostrar el error o el aviso de actuaciones`, y continuar al símbolo 20
    - Sí: continuar
18. Paralelogramo de salida: `Mostrar la lista de actuaciones`
19. Continuar al símbolo 20
20. Rombo: `¿Desea otra consulta?`
    - Sí: volver al símbolo 2
    - No: óvalo `Fin`

En RAPTOR, el rectángulo "Consultar la API y llenar el diccionario" es un proceso. RAPTOR no llama a la API de la Función Judicial. Esa llamada existe solo en Python.

Guarde el archivo desde RAPTOR con File, Save As, y déjelo en esta carpeta `diagrama`, por ejemplo `consulta_causas.rap`. Ese archivo guardado por RAPTOR es la entrega de la materia. Este documento no la reemplaza.

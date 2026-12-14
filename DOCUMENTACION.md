# Documentación de ConsultaPython

ConsultaPython es una página local que busca causas en la API pública de la Función Judicial y guarda la respuesta en diccionarios. No modifica el proyecto C# ni el front Angular.

Se ejecuta con `py main.py` y se abre en http://127.0.0.1:5000. Al cerrar el programa, los diccionarios se pierden: viven solo en memoria.

## Archivos y qué hace cada uno

| Archivo | Función |
| --- | --- |
| `main.py` | Arranca la página, valida la entrada, llena los diccionarios y elige qué pantalla mostrar |
| `api_judicial.py` | Arma y envía las tres consultas a la API. No guarda diccionarios |
| `templates\base.html` | Marco común: título, pasos y mensajes |
| `templates\busqueda.html` | Formulario de filtros |
| `templates\causas.html` | Tabla de causas guardadas |
| `templates\incidentes.html` | Judicaturas, incidentes y litigantes |
| `templates\actuaciones.html` | Lista de actuaciones del incidente |
| `static\estilos.css` | Presentación de las pantallas |
| `requirements.txt` | Librerías: Flask, requests y truststore |
| `diagrama\PROCESO_PYTHON.md` | Algoritmo en pasos y símbolos para armarlo en RAPTOR |

## Diccionarios

Están declarados al inicio de `main.py`.

`causas` usa como clave el `idJuicio`. El valor es el diccionario que devolvió la API: delito, materia, fecha de ingreso y estado. Cada búsqueda nueva vacía este diccionario y lo vuelve a llenar.

`incidentes` usa como clave el mismo `idJuicio`. El valor es una lista de grupos. Cada grupo tiene judicatura, ciudad y la lista `lstIncidenteJudicatura`. Consultar otro juicio no borra los incidentes ya guardados.

`actuaciones` usa como clave el id del incidente, guardado como texto. El valor es la lista de actuaciones: fecha, tipo, actividad, código, archivo y si es visible.

## Pantallas y rutas

`GET /`, función `inicio`. Muestra el formulario vacío. No llama a la API.

`POST /buscar`, función `buscar`. Lee el formulario. Si no hay al menos un criterio, o si la página o el tamaño no son válidos, muestra el aviso y no consulta. Si la API responde, llama a `llenar_causas` y muestra la tabla. Si la API falla, muestra el error y no reemplaza `causas`.

`GET /incidentes/<id_juicio>`, función `ver_incidentes`. Solo continúa si ese juicio ya está en `causas`. Consulta los incidentes, los guarda con `llenar_incidentes` y muestra los grupos. Si la API falla, regresa a la lista de causas.

`GET /actuaciones/<id_juicio>/<id_incidente>`, función `ver_actuaciones`. Exige que el juicio siga en `causas`. Toma de la dirección la judicatura, el movimiento y el número de incidente. Consulta las actuaciones, las guarda con `llenar_actuaciones` y las muestra. Si los números no son válidos o la API falla, regresa a los incidentes.

Cada método de `main.py` y `api_judicial.py` tiene un comentario con uso, funcionalidad y llamadas. El detalle para entregar está en `manuales\DOCUMENTACION_FUNCIONES.docx`.

## Funciones de main.py

`filtros_vacios` arma el formulario inicial: criterios en blanco, página 1 y tamaño 10.

`leer_filtros` toma lo escrito en el formulario y le quita espacios. El texto `"string"` queda vacío.

`hay_criterio` revisa número de causa, provincia, fiscalía, tipo de acción, cédula y nombre del actor, y cédula y nombre del demandado. Página y tamaño no cuentan como criterio.

`pagina_valida` exige página mayor o igual a 1 y tamaño entre 1 y 100. Si pasa, deja esos dos valores como enteros. Si no pasa, devuelve `None`.

`llenar_causas` borra `causas` y guarda cada fila con clave `idJuicio`. Si el mismo juicio viene dos veces, agrega el id a la clave para no perder la fila.

`llenar_incidentes` guarda los grupos de un juicio. Ignora lo que no sea un diccionario.

`llenar_actuaciones` guarda la lista de un incidente. La clave queda en texto.

`formatear_fecha` muestra la fecha como `AAAA-MM-DD HH:MM`. Sin fecha, muestra un guion. La plantilla lo usa como `|fecha`.

`texto_plano` quita las etiquetas HTML de la actividad para mostrarla como texto. La plantilla lo usa como `|plano`.

`nombres_litigantes` junta los nombres de actor o demandado, separados por coma. La plantilla lo usa como `|litigantes`.

`contadores` publica en todas las pantallas cuántas causas hay guardadas. El paso "2. Causas" usa ese número.

## Funciones de api_judicial.py

`texto` convierte un valor a texto sin espacios. `None` y `"string"` quedan vacíos.

`numero_causa` quita guiones y espacios del número de causa. `17203-2020-00640` se envía como `17203202000640`.

`buscar_causas` hace POST a `informacion/buscarCausas`. Envía actor, demandado, provincia, fiscalía, tipo de acción, página y tamaño. El campo `recaptcha` va con el valor `verdad`, igual que el portal. Devuelve `(lista, None)` o `([], mensaje)`.

`obtener_incidentes` hace GET a `getIncidenteJudicatura` con el número de juicio. Si la API manda un solo objeto, lo convierte en una lista de un elemento.

`obtener_actuaciones` hace POST a `actuacionesJudiciales` con el id del incidente, la judicatura, el juicio, el movimiento y el nombre de la judicatura.

`_pedir_json` es la llamada común. Espera hasta 120 segundos. Si el certificado no se puede verificar, si no hay conexión o si la API responde con error, devuelve el mensaje para la página. Si la API incluye un campo `message`, se muestra ese texto. Un cuerpo vacío se trata como lista vacía, no como fallo.

`truststore.inject_into_ssl()` se ejecuta al cargar el módulo para que Python use los certificados de Windows.

## Qué muestra cada plantilla

`busqueda.html` muestra los diez campos y el botón Buscar causas. El formulario se envía a `/buscar`.

`causas.html` recorre el diccionario `causas` y muestra juicio, delito o materia, fecha y estado. El enlace Ver incidentes abre `/incidentes/<idJuicio>`.

`incidentes.html` recorre los grupos y, dentro de cada uno, `lstIncidenteJudicatura`. Muestra judicatura, ciudad, número de incidente, movimiento, actor, demandado y fecha. El enlace Ver actuaciones lleva los identificadores que la API de actuaciones necesita.

`actuaciones.html` recorre la lista guardada y muestra fecha, tipo, origen, actividad en texto plano, código, archivo y visibilidad. Volver a incidentes no vuelve a consultar: usa el juicio que ya está en `causas` y consulta de nuevo los incidentes al entrar.

`base.html` pinta el encabezado, los cuatro pasos y los mensajes `flash`. Un mensaje de categoría `error` se ve en rojo y uno de categoría `aviso` en amarillo.

## Mensajes que puede ver el usuario

- "Ingrese al menos un criterio de búsqueda."
- "La página debe ser 1 o más y el tamaño entre 1 y 100."
- "No se encontraron causas con los filtros indicados."
- "Primero busque una causa y elíjala de la lista."
- "La causa no tiene incidentes de judicatura registrados."
- "El incidente seleccionado no tiene datos válidos."
- "No hay actuaciones para el incidente seleccionado."
- El texto que devuelva la API, por ejemplo cuando un nombre no trae información suficiente.
- "No se pudo contactar la API de la Función Judicial. Revise la conexión."
- "No se pudo verificar el certificado de la API de la Función Judicial."

## Qué no hace este programa

No tiene usuarios ni contraseñas. No guarda las consultas en una base de datos. No descarga el PDF de una actuación. No consulta provincias, materias ni judicaturas como catálogos. No copia el front Angular.

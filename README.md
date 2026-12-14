# ConsultaPython

Versión en Python de la consulta de causas. Vive en esta carpeta y no modifica el API en C# ni el front Angular.

La página local consulta la API de la Función Judicial. Tres diccionarios empiezan vacíos y se llenan solo cuando esa API responde:

| Diccionario | Clave | Cuándo se llena |
| --- | --- | --- |
| `causas` | `idJuicio` | Al buscar con al menos un filtro |
| `incidentes` | `idJuicio` | Al elegir una causa de la lista |
| `actuaciones` | `idIncidenteJudicatura` | Al elegir un incidente |

## Ejecutar

Desde esta carpeta:

```powershell
py -m pip install -r requirements.txt
py main.py
```

`truststore` hace que Python use los certificados de Windows, los mismos que ya acepta el navegador al consultar la Función Judicial.

Abra http://127.0.0.1:5000

1. Escriba al menos un criterio y pulse **Buscar causas**. El número de causa acepta guiones (`17203-2020-00640`); la consulta los quita antes de llamar a la API. Un nombre necesita más de una palabra.
2. Si la API responde, el diccionario `causas` se llena y aparece la lista.
3. **Ver incidentes** consulta la API y llena `incidentes`.
4. **Ver actuaciones** consulta la API y llena `actuaciones`.

Si no hay criterios, si la API falla o si una lista llega vacía, la página muestra el mensaje y permite buscar de nuevo.

## Manuales y exposición

En la carpeta [manuales](manuales) están el manual de usuario, el manual técnico, la documentación de funciones, la guía de instalación en otra máquina y las diapositivas de la exposición.

## Documentación del código

Qué hace cada archivo, cada función y cada pantalla está en [DOCUMENTACION.md](DOCUMENTACION.md).

## Diagrama de la materia

El proceso completo, con entradas, decisiones, diccionarios y la lista de símbolos para RAPTOR, está en [diagrama/PROCESO_PYTHON.md](diagrama/PROCESO_PYTHON.md).

RAPTOR no importa Python ni Markdown. El archivo de la entrega se crea dentro de RAPTOR y se guarda como `.rap`.

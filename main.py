"""Página local de consulta de causas judiciales.

Arranca un servidor en http://127.0.0.1:5000 y recorre cuatro pantallas:
búsqueda, causas, incidentes y actuaciones.

Los diccionarios causas, incidentes y actuaciones viven en memoria mientras
el programa está abierto. Empiezan vacíos y se llenan solo cuando la API
de la Función Judicial responde. Al cerrar el programa, esos datos se pierden.
"""

import re
from html import unescape

from flask import Flask, flash, redirect, render_template, request, url_for

import api_judicial

app = Flask(__name__)
# Clave local para los mensajes flash. No es una contraseña de usuario.
app.secret_key = "consulta-python-local"

# causas: clave idJuicio, valor con delito, estado, fecha y materia.
# Se vacía y se vuelve a llenar en cada búsqueda.
causas = {}
# incidentes: clave idJuicio, valor lista de grupos de judicatura.
incidentes = {}
# actuaciones: clave id del incidente, valor lista de actuaciones.
actuaciones = {}

# Campos que cuentan como criterio. Página y tamaño no bastan para buscar.
CRITERIOS = (
    "numeroCausa",
    "provincia",
    "numeroFiscalia",
    "tipoAccion",
    "cedulaActor",
    "nombreActor",
    "cedulaDemandado",
    "nombreDemandado",
)


def filtros_vacios():
    """Arma el diccionario del formulario vacío.

    Uso: lo llama inicio() al abrir la página, leer_filtros() como base
    de lo que llega del formulario, y ver_incidentes() si hay que volver
    a la lista de causas.
    Funcionalidad: deja todos los criterios en blanco, página 1 y tamaño 10.
    Llamadas: no llama a la API ni a otras funciones del proyecto.
    """
    return {campo: "" for campo in CRITERIOS} | {"page": "1", "pageSize": "10"}


def leer_filtros():
    """Lee y limpia los filtros enviados por el formulario.

    Uso: lo llama buscar() cuando el usuario pulsa Buscar causas.
    Funcionalidad: copia cada campo del POST y quita espacios. El valor
    "string" queda vacío.
    Llamadas: filtros_vacios() y api_judicial.texto().
    """
    datos = filtros_vacios()
    for campo in datos:
        datos[campo] = api_judicial.texto(request.form.get(campo, ""))
    return datos


def hay_criterio(filtros):
    """Decide si hay al menos un criterio de búsqueda.

    Uso: lo llama buscar() antes de consultar la API.
    Funcionalidad: revisa número de causa, provincia, fiscalía, tipo de
    acción, cédulas y nombres. Página y tamaño no cuentan.
    Llamadas: no llama a otras funciones.
    """
    return any(filtros[campo] for campo in CRITERIOS)


def pagina_valida(filtros):
    """Valida página y tamaño y los deja como enteros.

    Uso: lo llama buscar() después de hay_criterio().
    Funcionalidad: la página debe ser 1 o más y el tamaño entre 1 y 100.
    Si pasa, escribe esos enteros en filtros. Si no, devuelve None.
    Llamadas: no llama a otras funciones.
    """
    try:
        pagina = int(filtros["page"] or "1")
        tamano = int(filtros["pageSize"] or "10")
    except ValueError:
        return None
    if pagina < 1 or tamano < 1 or tamano > 100:
        return None
    filtros["page"] = pagina
    filtros["pageSize"] = tamano
    return filtros


def llenar_causas(lista):
    """Guarda en el diccionario causas la lista que devolvió la API.

    Uso: lo llama buscar() cuando la consulta de causas responde bien.
    Funcionalidad: vacía causas y vuelve a llenarlo. La clave es idJuicio.
    Si el mismo juicio viene dos veces, agrega el id a la clave. Ignora
    lo que no sea un diccionario o no traiga juicio.
    Llamadas: api_judicial.texto() para armar la clave.
    """
    causas.clear()
    for item in lista:
        if not isinstance(item, dict):
            continue
        clave = api_judicial.texto(item.get("idJuicio")) or api_judicial.texto(item.get("id"))
        if not clave:
            continue
        if clave in causas:
            clave = f"{clave}-{item.get('id', len(causas))}"
        causas[clave] = item


def llenar_incidentes(id_juicio, grupos):
    """Guarda en el diccionario incidentes los grupos de un juicio.

    Uso: lo llama ver_incidentes() después de consultar la API CLEX.
    Funcionalidad: la clave es idJuicio. El valor es la lista de grupos.
    No borra incidentes de otros juicios ya consultados.
    Llamadas: no llama a la API.
    """
    incidentes[id_juicio] = [grupo for grupo in grupos if isinstance(grupo, dict)]


def llenar_actuaciones(id_incidente, lista):
    """Guarda en el diccionario actuaciones la lista de un incidente.

    Uso: lo llama ver_actuaciones() cuando la API de actuaciones responde.
    Funcionalidad: la clave es el id del incidente en texto. El valor es
    la lista de actuaciones.
    Llamadas: no llama a la API.
    """
    actuaciones[str(id_incidente)] = [item for item in lista if isinstance(item, dict)]


def formatear_fecha(valor):
    """Da formato de fecha para las plantillas (filtro |fecha).

    Uso: lo usan causas.html, incidentes.html y actuaciones.html.
    Funcionalidad: deja AAAA-MM-DD HH:MM. Si no hay fecha, muestra un
    guion.
    Llamadas: no llama a otras funciones del proyecto.
    """
    if not valor:
        return "—"
    return str(valor).replace("T", " ")[:16]


def texto_plano(valor):
    """Quita HTML del texto de una actuación (filtro |plano).

    Uso: lo usa actuaciones.html para mostrar la actividad.
    Funcionalidad: borra etiquetas HTML y deja texto corrido. La API
    envía la actividad con marcas HTML y la página no las interpreta.
    Llamadas: re.sub() y html.unescape().
    """
    if not valor:
        return ""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", str(valor))
    return re.sub(r"\s+", " ", unescape(sin_etiquetas)).strip()


def nombres_litigantes(lista):
    """Junta los nombres de actor o demandado (filtro |litigantes).

    Uso: lo usa incidentes.html para las partes procesales.
    Funcionalidad: recorre la lista de litigantes y une los nombres con
    coma. Si no hay nombres, muestra un guion.
    Llamadas: api_judicial.texto().
    """
    if not isinstance(lista, list) or not lista:
        return "—"
    nombres = []
    for persona in lista:
        if isinstance(persona, dict):
            nombre = api_judicial.texto(persona.get("nombresLitigante"))
            if nombre:
                nombres.append(nombre)
    return ", ".join(nombres) if nombres else "—"


app.jinja_env.filters["fecha"] = formatear_fecha
app.jinja_env.filters["plano"] = texto_plano
app.jinja_env.filters["litigantes"] = nombres_litigantes


@app.context_processor
def contadores():
    """Pasa a todas las plantillas el número de causas guardadas.

    Uso: Flask lo llama al dibujar cada pantalla. El paso 2. Causas
    muestra total_causas.
    Funcionalidad: cuenta las claves del diccionario causas.
    Llamadas: no llama a la API.
    """
    return {"total_causas": len(causas)}


@app.get("/")
def inicio():
    """Pantalla inicial: formulario de búsqueda vacío.

    Uso: GET http://127.0.0.1:5000/ y también cuando falta elegir una
    causa antes de ver incidentes o actuaciones.
    Funcionalidad: no consulta la API. Los diccionarios no cambian.
    Llamadas: filtros_vacios() y render_template(busqueda.html).
    """
    return render_template("busqueda.html", filtros=filtros_vacios(), paso="busqueda")


@app.post("/buscar")
def buscar():
    """Valida el formulario, consulta causas y muestra la tabla.

    Uso: POST /buscar, al pulsar Buscar causas.
    Funcionalidad: si falta criterio o la página no es válida, muestra
    el aviso y no llama a la API. Si la API falla, causas no cambia. Si
    responde, reemplaza causas aunque la lista venga vacía.
    Llamadas: leer_filtros(), hay_criterio(), pagina_valida(),
    api_judicial.buscar_causas() y llenar_causas().
    """
    filtros = leer_filtros()
    if not hay_criterio(filtros):
        flash("Ingrese al menos un criterio de búsqueda.", "error")
        return render_template("busqueda.html", filtros=filtros, paso="busqueda")

    if pagina_valida(filtros) is None:
        flash("La página debe ser 1 o más y el tamaño entre 1 y 100.", "error")
        return render_template("busqueda.html", filtros=filtros, paso="busqueda")

    lista, error = api_judicial.buscar_causas(filtros)
    if error:
        flash(error, "error")
        return render_template("busqueda.html", filtros=filtros, paso="busqueda")

    llenar_causas(lista)
    if not causas:
        flash("No se encontraron causas con los filtros indicados.", "aviso")
    return render_template(
        "causas.html",
        filtros=filtros,
        causas=causas,
        paso="causas",
    )


@app.get("/incidentes/<id_juicio>")
def ver_incidentes(id_juicio):
    """Consulta y muestra los incidentes de una causa ya buscada.

    Uso: GET /incidentes/<id_juicio>, al pulsar Ver incidentes.
    Funcionalidad: si el juicio no está en causas, vuelve al formulario.
    Si la API falla, vuelve a la lista de causas. Si responde, guarda
    el resultado en el diccionario incidentes.
    Llamadas: api_judicial.obtener_incidentes() y llenar_incidentes().
    """
    if id_juicio not in causas:
        flash("Primero busque una causa y elíjala de la lista.", "error")
        return redirect(url_for("inicio"))

    grupos, error = api_judicial.obtener_incidentes(id_juicio)
    if error:
        flash(error, "error")
        return render_template(
            "causas.html",
            filtros=filtros_vacios(),
            causas=causas,
            paso="causas",
        )

    llenar_incidentes(id_juicio, grupos)
    if not incidentes.get(id_juicio):
        flash("La causa no tiene incidentes de judicatura registrados.", "aviso")

    return render_template(
        "incidentes.html",
        causa=causas[id_juicio],
        id_juicio=id_juicio,
        grupos=incidentes.get(id_juicio, []),
        paso="incidentes",
    )


@app.get("/actuaciones/<id_juicio>/<int:id_incidente>")
def ver_actuaciones(id_juicio, id_incidente):
    """Consulta y muestra las actuaciones del incidente elegido.

    Uso: GET /actuaciones/<id_juicio>/<id_incidente>, al pulsar Ver
    actuaciones. La judicatura, el movimiento y el número de incidente
    llegan como parámetros de la dirección.
    Funcionalidad: exige que el juicio esté en causas. Si los números no
    son válidos o la API falla, vuelve a incidentes. Si responde, guarda
    el resultado en el diccionario actuaciones.
    Llamadas: api_judicial.obtener_actuaciones() y llenar_actuaciones().
    """
    if id_juicio not in causas:
        flash("Primero busque una causa y elíjala de la lista.", "error")
        return redirect(url_for("inicio"))

    try:
        id_movimiento = int(request.args.get("idMovimiento", "0") or "0")
        numero_incidente = int(request.args.get("incidente", "1") or "1")
    except ValueError:
        flash("El incidente seleccionado no tiene datos válidos.", "error")
        return redirect(url_for("ver_incidentes", id_juicio=id_juicio))

    datos = {
        "idIncidenteJudicatura": id_incidente,
        "idJudicatura": request.args.get("idJudicatura", ""),
        "idJuicio": id_juicio,
        "idMovimientoJuicioIncidente": id_movimiento,
        "incidente": numero_incidente if numero_incidente > 0 else 1,
        "nombreJudicatura": request.args.get("nombreJudicatura", ""),
    }
    lista, error = api_judicial.obtener_actuaciones(datos)
    if error:
        flash(error, "error")
        return redirect(url_for("ver_incidentes", id_juicio=id_juicio))

    llenar_actuaciones(id_incidente, lista)
    if not actuaciones.get(str(id_incidente)):
        flash("No hay actuaciones para el incidente seleccionado.", "aviso")

    return render_template(
        "actuaciones.html",
        causa=causas[id_juicio],
        id_juicio=id_juicio,
        id_incidente=id_incidente,
        nombre_judicatura=datos["nombreJudicatura"],
        actuaciones=actuaciones.get(str(id_incidente), []),
        paso="actuaciones",
    )


if __name__ == "__main__":
    # Solo atiende en esta máquina. debug queda apagado para no recargar solo.
    app.run(host="127.0.0.1", port=5000, debug=False)

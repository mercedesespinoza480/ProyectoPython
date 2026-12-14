"""Consultas HTTP a la API pública de causas de la Función Judicial (EXPEL).

Este módulo no guarda diccionarios ni dibuja pantallas. Solo arma el cuerpo
de cada consulta, llama al servicio y devuelve los datos o un mensaje de error.
Quien llena los diccionarios es main.py.

Cada función pública devuelve una pareja (datos, error):
- Si la llamada sale bien, error es None.
- Si falla la red, el certificado o la API, datos es una lista vacía y error
  es el texto que se muestra en la página.
"""

import truststore

# Usa los certificados de Windows. Sin esto, Python rechaza la cadena
# del sitio de la Función Judicial aunque el navegador la acepte.
truststore.inject_into_ssl()

import requests

# Búsqueda de causas y actuaciones.
CONSULTA_CAUSAS_URL = (
    "https://api.funcionjudicial.gob.ec/"
    "EXPEL-CONSULTA-CAUSAS-SERVICE/api/consulta-causas"
)
# Incidentes de judicatura de un juicio.
CONSULTA_CLEX_URL = (
    "https://api.funcionjudicial.gob.ec/"
    "EXPEL-CONSULTA-CAUSAS-CLEX-SERVICE/api/consulta-causas-clex"
)

# La API espera las mismas cabeceras que envía el portal público.
CABECERAS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "es-EC,es;q=0.9",
    "Origin": "https://procesosjudiciales.funcionjudicial.gob.ec",
    "Referer": "https://procesosjudiciales.funcionjudicial.gob.ec/busqueda-filtros",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
    ),
}

# Segundos máximos de espera por cada llamada.
TIEMPO_ESPERA = 120


def texto(valor):
    """Convierte un valor a texto limpio para filtros y claves.

    Uso: lo llaman numero_causa(), obtener_incidentes(),
    obtener_actuaciones(), leer_filtros(), llenar_causas() y
    nombres_litigantes().
    Funcionalidad: quita espacios. None y el marcador "string" quedan
    como cadena vacía, para no enviar ese valor de ejemplo a la API.
    Llamadas: no llama a la API.
    """
    if valor is None:
        return ""
    limpio = str(valor).strip()
    if limpio.lower() == "string":
        return ""
    return limpio


def numero_causa(valor):
    """Quita guiones y espacios del número de causa.

    Uso: lo llama buscar_causas() al armar el cuerpo del POST.
    Funcionalidad: 17203-2020-00640 se envía como 17203202000640, que es
    el formato que busca la API.
    Llamadas: texto().
    """
    return texto(valor).replace("-", "").replace(" ", "")


def buscar_causas(filtros):
    """Consulta la API de búsqueda de causas.

    Uso: lo llama main.buscar() después de validar el formulario.
    Funcionalidad: arma el JSON con actor, demandado, provincia, fiscalía,
    tipo de acción, página y tamaño. El recaptcha va con el valor "verdad".
    Devuelve (lista, None) o ([], mensaje de error).
    Llamadas: numero_causa() y _pedir_json() con POST
    informacion/buscarCausas.
    """
    pagina = filtros["page"]
    tamano = filtros["pageSize"]
    cuerpo = {
        "numeroCausa": numero_causa(filtros["numeroCausa"]),
        "actor": {
            "cedulaActor": filtros["cedulaActor"],
            "nombreActor": filtros["nombreActor"],
        },
        "demandado": {
            "cedulaDemandado": filtros["cedulaDemandado"],
            "nombreDemandado": filtros["nombreDemandado"],
        },
        "first": pagina,
        "numeroFiscalia": filtros["numeroFiscalia"],
        "pageSize": tamano,
        "provincia": filtros["provincia"],
        "tipoAccion": filtros["tipoAccion"],
        "recaptcha": "verdad",
    }
    url = f"{CONSULTA_CAUSAS_URL}/informacion/buscarCausas?page={pagina}&size={tamano}"
    return _pedir_json("POST", url, cuerpo)


def obtener_incidentes(id_juicio):
    """Consulta los incidentes de judicatura de un juicio.

    Uso: lo llama main.ver_incidentes() al pulsar Ver incidentes.
    Funcionalidad: pide getIncidenteJudicatura. Si la API manda un objeto,
    lo convierte en una lista de un elemento. Cada grupo trae judicatura,
    ciudad e incidentes.
    Devuelve (lista de grupos, None) o ([], mensaje de error).
    Llamadas: texto() y _pedir_json() con GET
    informacion/getIncidenteJudicatura/{idJuicio}.
    """
    juicio = texto(id_juicio)
    url = f"{CONSULTA_CLEX_URL}/informacion/getIncidenteJudicatura/{juicio}"
    datos, error = _pedir_json("GET", url, None)
    if error:
        return [], error
    if isinstance(datos, list):
        return datos, None
    if isinstance(datos, dict):
        return [datos], None
    return [], None


def obtener_actuaciones(datos_incidente):
    """Consulta las actuaciones de un incidente.

    Uso: lo llama main.ver_actuaciones() al pulsar Ver actuaciones.
    Funcionalidad: necesita idIncidenteJudicatura, idJudicatura, idJuicio,
    idMovimientoJuicioIncidente, incidente y nombreJudicatura, tomados
    del incidente que devolvió obtener_incidentes.
    Devuelve (lista de actuaciones, None) o ([], mensaje de error).
    Llamadas: texto() y _pedir_json() con POST
    informacion/actuacionesJudiciales.
    """
    cuerpo = {
        "aplicativo": "web",
        "idIncidenteJudicatura": int(datos_incidente["idIncidenteJudicatura"]),
        "idJudicatura": texto(datos_incidente["idJudicatura"]),
        "idJuicio": texto(datos_incidente["idJuicio"]),
        "idMovimientoJuicioIncidente": int(datos_incidente["idMovimientoJuicioIncidente"]),
        "incidente": int(datos_incidente["incidente"] or 1),
        "nombreJudicatura": texto(datos_incidente["nombreJudicatura"]),
    }
    url = f"{CONSULTA_CAUSAS_URL}/informacion/actuacionesJudiciales"
    return _pedir_json("POST", url, cuerpo)


def _pedir_json(metodo, url, cuerpo):
    """Hace la llamada HTTP a la Función Judicial y lee el JSON.

    Uso: lo llaman buscar_causas(), obtener_incidentes() y
    obtener_actuaciones(). No se usa desde las pantallas.
    Funcionalidad: metodo es GET o POST. cuerpo es el JSON o None.
    Espera hasta 120 segundos. Si falla la red o el certificado, o si
    la API manda error, devuelve ([], mensaje). Un cuerpo vacío se trata
    como lista vacía, no como fallo.
    Llamadas: requests.request() hacia las URLs de EXPEL.
    """
    try:
        respuesta = requests.request(
            metodo,
            url,
            json=cuerpo,
            headers=CABECERAS,
            timeout=TIEMPO_ESPERA,
        )
    except requests.exceptions.SSLError:
        return [], "No se pudo verificar el certificado de la API de la Función Judicial."
    except requests.RequestException:
        return [], "No se pudo contactar la API de la Función Judicial. Revise la conexión."

    if not respuesta.ok:
        mensaje = f"La API respondió con error {respuesta.status_code}."
        try:
            cuerpo_error = respuesta.json()
        except ValueError:
            cuerpo_error = None
        if isinstance(cuerpo_error, dict) and cuerpo_error.get("message"):
            mensaje = str(cuerpo_error["message"])
        return [], mensaje

    if not respuesta.content:
        return [], None

    try:
        datos = respuesta.json()
    except ValueError:
        return [], "La API no devolvió JSON."

    if datos is None:
        return [], None
    if isinstance(datos, list):
        return datos, None
    return datos, None

import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


class HaydatoError(Exception):
    """A safe error message for the operator."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def lookup_ruc(ruc, api_key):
    return _lookup("ruc", ruc, 11, api_key)


def lookup_dni(dni, api_key):
    return _lookup("dni", dni, 8, api_key)


PADRON_TYPES = frozenset({
    "buen-contribuyente", "agente-retencion", "agente-percepcion",
    "entidades-exceptuadas-percepcion",
})


def lookup_padron(ruc, kind, api_key):
    if kind not in PADRON_TYPES:
        raise HaydatoError("Padrón de Haydato no soportado.")
    return _lookup("ruc", ruc, 11, api_key, kind)


def _lookup(kind, number, digits, api_key, padron=None):
    label = kind.upper()
    if not isinstance(number, str) or not re.fullmatch(r"[0-9]{%d}" % digits, number):
        raise HaydatoError(f"Ingresa un {label} de {digits} dígitos.")
    if not api_key:
        raise HaydatoError("Configura HAYDATO_API_KEY en el servidor.")
    endpoint = f"https://haydato.com/api/{kind}/{number}"
    if padron:
        endpoint += "/detalle?" + urlencode({"tipo": padron})
    request = Request(
        endpoint,
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Haydato-Odoo-PE/20.0 (+https://github.com/haydato/haydato-odoo)",
        },
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=10) as response:
            payload = response.read(65537)
        if len(payload) > 65536:
            raise HaydatoError("La respuesta de Haydato supera el tamaño permitido.")
        body = json.loads(payload)
    except HTTPError as error:
        messages = {
            401: "Revisa la clave de API configurada en el servidor.",
            402: "Revisa el saldo y la vigencia del plan de Haydato.",
            403: "La clave o el plan de Haydato no permite esta consulta.",
            404: f"{label} no encontrado.",
            429: "Haydato recibió demasiadas consultas. Intenta más tarde.",
        }
        message = messages.get(error.code, f"Haydato respondió HTTP {error.code}.")
        raise HaydatoError(message) from None
    except (URLError, OSError, ValueError):
        raise HaydatoError("No se pudo leer la respuesta de Haydato.") from None

    data = body.get("data") if isinstance(body, dict) else None
    if padron and isinstance(data, dict) and body.get("success") is True:
        if data.get("success") is False:
            raise HaydatoError("Haydato no confirmó el resultado del padrón.")
        if data.get("success") is not True:
            raise HaydatoError("Haydato devolvió un padrón sin estado verificable.")
    if not isinstance(data, dict) or body.get("success") is not True or data.get(kind) != number:
        raise HaydatoError("Haydato devolvió una respuesta que no se pudo verificar.")
    if not padron and kind == "ruc" and not text_value(data, "razon_social"):
        raise HaydatoError("Haydato no devolvió la razón social del RUC consultado.")
    if kind == "dni" and not text_value(data, "nombre_completo"):
        raise HaydatoError("Haydato no devolvió el nombre completo del DNI consultado.")
    return data


def text_value(data, key):
    value = data.get(key)
    return value.strip() if isinstance(value, str) and value.strip() else False

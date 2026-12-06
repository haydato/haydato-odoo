import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


class HaydatoError(Exception):
    """A safe error message for the operator."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def lookup_ruc(ruc, api_key):
    if not isinstance(ruc, str) or not re.fullmatch(r"[0-9]{11}", ruc):
        raise HaydatoError("Ingresa un RUC de 11 dígitos.")
    if not api_key:
        raise HaydatoError("Configura HAYDATO_API_KEY en el servidor.")
    request = Request(
        "https://haydato.com/api/ruc/" + ruc,
        headers={
            "x-api-key": api_key,
            "Accept": "application/json",
            "User-Agent": "Haydato-Odoo/18.0 (+https://github.com/haydato/haydato-odoo)",
        },
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=10) as response:
            body = json.loads(response.read(65537))
    except HTTPError as error:
        message = "RUC no encontrado." if error.code == 404 else f"Haydato respondió HTTP {error.code}."
        raise HaydatoError(message) from None
    except (URLError, TimeoutError, ValueError):
        raise HaydatoError("No se pudo leer la respuesta de Haydato.") from None

    data = body.get("data") if isinstance(body, dict) else None
    if not isinstance(data, dict) or body.get("success") is not True or data.get("ruc") != ruc:
        raise HaydatoError("Haydato devolvió una respuesta que no se pudo verificar.")
    return data

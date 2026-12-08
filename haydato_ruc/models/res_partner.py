import json
import os
from functools import lru_cache
from pathlib import Path

from odoo import _, fields, models
from odoo.exceptions import UserError

from ..client import HaydatoError, lookup_dni, lookup_ruc, text_value


@lru_cache(maxsize=1)
def _postal_by_district():
    return json.loads(
        (Path(__file__).resolve().parents[1] / "data" / "postal_defaults.json").read_text(encoding="utf-8")
    )


class ResPartner(models.Model):
    _inherit = "res.partner"

    haydato_razon_social = fields.Char(string="Razón social consultada", readonly=True, copy=False)
    haydato_estado = fields.Char(string="Estado consultado", readonly=True, copy=False)
    haydato_condicion = fields.Char(string="Condición consultada", readonly=True, copy=False)
    haydato_documento = fields.Char(string="Documento consultado", readonly=True, copy=False)
    haydato_domicilio = fields.Char(string="Domicilio fiscal consultado", readonly=True, copy=False)
    haydato_ubigeo = fields.Char(string="Ubigeo consultado", readonly=True, copy=False)
    haydato_codigo_postal = fields.Char(string="Código postal referencial", readonly=True, copy=False)
    haydato_nombre_completo = fields.Char(string="Nombre completo consultado", readonly=True, copy=False)

    def _haydato_check_write(self):
        self.ensure_one()
        self.check_access_rights("write")
        self.check_access_rule("write")

    def _haydato_lookup(self, lookup):
        self._haydato_check_write()
        number = (self.vat or "").strip()
        try:
            data = lookup(number, os.getenv("HAYDATO_API_KEY", "").strip())
        except HaydatoError as error:
            raise UserError(str(error)) from None
        return number, data

    def action_haydato_lookup_ruc(self):
        number, data = self._haydato_lookup(lookup_ruc)
        ubigeo = text_value(data, "ubigeo")
        self.write({
            "haydato_documento": number,
            "haydato_razon_social": text_value(data, "razon_social"),
            "haydato_estado": text_value(data, "estado"),
            "haydato_condicion": text_value(data, "condicion"),
            "haydato_domicilio": text_value(data, "direccion"),
            "haydato_ubigeo": ubigeo,
            "haydato_codigo_postal": _postal_by_district().get(ubigeo, False),
            "haydato_nombre_completo": False,
        })
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_haydato_lookup_dni(self):
        number, data = self._haydato_lookup(lookup_dni)
        self.write({
            "haydato_documento": number,
            "haydato_nombre_completo": text_value(data, "nombre_completo"),
            "haydato_razon_social": False,
            "haydato_estado": False,
            "haydato_condicion": False,
            "haydato_domicilio": False,
            "haydato_ubigeo": False,
            "haydato_codigo_postal": False,
        })
        return {"type": "ir.actions.client", "tag": "reload"}

    def action_haydato_apply_name(self):
        self._haydato_check_write()
        if not self.haydato_documento or self.haydato_documento != (self.vat or "").strip():
            raise UserError(_("Vuelve a consultar el documento actual antes de usar el nombre."))
        name = self.haydato_razon_social or self.haydato_nombre_completo
        if not name:
            raise UserError(_("Haydato no devolvió un nombre para este documento."))
        self.write({"name": name})
        return {"type": "ir.actions.client", "tag": "reload"}

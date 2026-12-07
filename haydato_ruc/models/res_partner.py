import os

from odoo import _, fields, models
from odoo.exceptions import UserError

from ..client import HaydatoError, lookup_ruc


class ResPartner(models.Model):
    _inherit = "res.partner"

    haydato_razon_social = fields.Char(string="Razón social consultada", readonly=True, copy=False)
    haydato_estado = fields.Char(string="Estado consultado", readonly=True, copy=False)
    haydato_condicion = fields.Char(string="Condición consultada", readonly=True, copy=False)

    def action_haydato_lookup_ruc(self):
        self.ensure_one()
        self.check_access_rights("write")
        self.check_access_rule("write")
        try:
            data = lookup_ruc((self.vat or "").strip(), os.getenv("HAYDATO_API_KEY", "").strip())
        except HaydatoError as error:
            raise UserError(str(error)) from None
        self.write({
            field: data[key] if isinstance(data.get(key), str) else False
            for field, key in (
                ("haydato_razon_social", "razon_social"),
                ("haydato_estado", "estado"),
                ("haydato_condicion", "condicion"),
            )
        })
        return {"type": "ir.actions.client", "tag": "reload"}

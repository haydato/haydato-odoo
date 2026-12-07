import os
from unittest.mock import patch

from odoo.exceptions import AccessError, UserError
from odoo.tests.common import TransactionCase, new_test_user, tagged

from ..models import res_partner


@tagged("post_install", "-at_install")
class TestHaydatoPartnerLookup(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({
            "name": "Contacto de prueba",
            "is_company": True,
            "vat": "20000000000",
        })
        cls.portal_user = new_test_user(
            cls.env, login="haydato_portal_test", groups="base.group_portal"
        )

    def test_updates_fiscal_fields_without_overwriting_partner(self):
        result = {"razon_social": "Empresa ficticia", "estado": "ACTIVO", "condicion": "HABIDO"}
        with patch.dict(os.environ, {"HAYDATO_API_KEY": "fixture"}):
            with patch.object(res_partner, "lookup_ruc", return_value=result) as lookup:
                action = self.partner.action_haydato_lookup_ruc()
        lookup.assert_called_once_with("20000000000", "fixture")
        self.assertEqual(action["tag"], "reload")
        self.assertEqual(self.partner.haydato_razon_social, "Empresa ficticia")
        self.assertEqual(self.partner.haydato_estado, "ACTIVO")
        self.assertEqual(self.partner.haydato_condicion, "HABIDO")
        self.assertEqual(self.partner.name, "Contacto de prueba")
        self.assertEqual(self.partner.vat, "20000000000")

    def test_provider_error_preserves_existing_result(self):
        self.partner.haydato_razon_social = "Resultado previo"
        with patch.object(res_partner, "lookup_ruc", side_effect=res_partner.HaydatoError("Sin respuesta")):
            with self.assertRaises(UserError):
                self.partner.action_haydato_lookup_ruc()
        self.assertEqual(self.partner.haydato_razon_social, "Resultado previo")

    def test_write_access_is_verified_before_querying_haydato(self):
        with patch.object(res_partner, "lookup_ruc") as lookup:
            with self.assertRaises(AccessError):
                self.partner.with_user(self.portal_user).action_haydato_lookup_ruc()
        lookup.assert_not_called()

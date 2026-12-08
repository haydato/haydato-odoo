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

    def test_ruc_stores_location_without_changing_address(self):
        result = {"razon_social": "Empresa ficticia", "direccion": "Calle de prueba", "ubigeo": "010101"}
        with patch.object(res_partner, "lookup_ruc", return_value=result):
            self.partner.action_haydato_lookup_ruc()
        self.assertEqual(self.partner.haydato_domicilio, "Calle de prueba")
        self.assertEqual(self.partner.haydato_ubigeo, "010101")
        self.assertEqual(self.partner.haydato_codigo_postal, "01000")
        self.assertFalse(self.partner.street)
        self.assertFalse(self.partner.zip)

    def test_dni_requires_explicit_apply_and_rejects_stale_document(self):
        self.partner.write({"vat": "00001234", "haydato_razon_social": "Resultado anterior"})
        with patch.object(res_partner, "lookup_dni", return_value={"nombre_completo": "Persona ficticia"}):
            self.partner.action_haydato_lookup_dni()
        self.assertFalse(self.partner.haydato_razon_social)
        self.assertEqual(self.partner.name, "Contacto de prueba")
        self.partner.action_haydato_apply_name()
        self.assertEqual(self.partner.name, "Persona ficticia")
        self.partner.vat = "00005678"
        with self.assertRaises(UserError):
            self.partner.action_haydato_apply_name()

    def test_write_access_is_verified_before_querying_haydato(self):
        with patch.object(res_partner, "lookup_ruc") as lookup:
            with self.assertRaises(AccessError):
                self.partner.with_user(self.portal_user).action_haydato_lookup_ruc()
        lookup.assert_not_called()

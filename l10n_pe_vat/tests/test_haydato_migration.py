from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged

from ..client import HaydatoError
from ..models import res_partner


@tagged("post_install", "-at_install")
class TestHaydatoMigration(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.country = cls.env.ref("base.pe")
        cls.partner = cls.env["res.partner"].create({
            "name": "Proveedor ficticio",
            "country_id": cls.country.id,
            "vat": "20131312955",
            "l10n_latam_identification_type_id": cls.env.ref("l10n_pe.it_RUC").id,
        })

    def test_ruc_updates_native_address_and_postal_code(self):
        data = {"ruc": self.partner.vat, "razon_social": "Empresa ficticia",
                "estado": "ACTIVO", "condicion": "HABIDO", "direccion": "Calle de ejemplo", "ubigeo": "010101"}
        with patch.object(res_partner, "lookup_ruc", return_value=data):
            self.partner.update_document()
        self.assertEqual(self.partner.name, "Empresa ficticia")
        self.assertEqual(self.partner.condition, "HABIDO")
        self.assertEqual(self.partner.street, "Calle de ejemplo")
        self.assertEqual(self.partner.l10n_pe_ubigeo, "010101")
        self.assertEqual(self.partner.zip, "01000")

    def test_dni_updates_name_from_haydato(self):
        dni = self.env["l10n_latam.identification.type"].search([
            ("l10n_pe_vat_code", "=", "1"), ("country_id", "=", self.country.id),
        ], limit=1)
        self.partner.write({"vat": "00001234", "l10n_latam_identification_type_id": dni.id})
        with patch.object(res_partner, "lookup_dni", return_value={"nombre_completo": "Persona ficticia"}):
            self.partner.update_document()
        self.assertEqual(self.partner.name, "Persona ficticia")
        self.assertEqual(self.partner.full_name, "Persona ficticia")

    def test_padrons_keep_unconfirmed_results_for_same_ruc(self):
        self.partner.write({"haydato_padrones_ruc": self.partner.vat, "withholding_agent": True})
        def provider(ruc, kind, key):
            if kind != "buen-contribuyente":
                raise HaydatoError("Sin confirmación")
            return {"ruc": ruc, "nombre_o_razon_social": "Proveedor ficticio", "resolucion": "ABC"}
        with patch.object(res_partner.ResPartner, "_haydato_key", return_value="fixture"):
            with patch.object(res_partner, "lookup_padron", side_effect=provider) as lookup:
                result = self.partner.action_haydato_padrones()
        self.assertEqual(lookup.call_count, 4)
        self.assertEqual(result["params"]["type"], "warning")
        self.assertTrue(self.partner.good_taxpayer)
        self.assertTrue(self.partner.withholding_agent)

    def test_error_preserves_partner_and_document_change_clears_tax_data(self):
        self.partner.write({"condition": "HABIDO", "is_retention_agent": True})
        with patch.object(res_partner, "lookup_ruc", side_effect=HaydatoError("Sin respuesta")):
            with self.assertRaises(UserError):
                self.partner.update_document()
        self.assertEqual(self.partner.condition, "HABIDO")
        self.partner.vat = "20100070970"
        self.assertFalse(self.partner.condition)
        self.assertFalse(self.partner.is_retention_agent)

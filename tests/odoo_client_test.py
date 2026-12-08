import importlib.util
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

source = Path(__file__).resolve().parents[1] / "haydato_ruc/client.py"
spec = importlib.util.spec_from_file_location("client", source)
client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client)


class HaydatoClientTest(unittest.TestCase):
    @patch.object(client, "build_opener")
    def test_lookup_sends_key_and_returns_matching_result(self, opener):
        data = {"ruc": "20000000000", "razon_social": "Ejemplo"}
        opener.return_value.open.return_value = io.BytesIO(json.dumps({"success": True, "data": data}).encode())
        self.assertEqual(client.lookup_ruc("20000000000", "mock-key"), data)
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://haydato.com/api/ruc/20000000000")
        self.assertEqual(request.get_header("X-api-key"), "mock-key")
        self.assertTrue(request.get_header("User-agent").startswith("Haydato-Odoo/17.0"))

    @patch.object(client, "build_opener")
    def test_rejects_mismatched_ruc_and_http_errors(self, opener):
        opener.return_value.open.return_value = io.BytesIO(b'{"success":true,"data":{"ruc":"1"}}')
        with self.assertRaisesRegex(client.HaydatoError, "verificar"):
            client.lookup_ruc("20000000000", "mock-key")
        opener.return_value.open.side_effect = HTTPError("", 404, "", None, None)
        with self.assertRaisesRegex(client.HaydatoError, "no encontrado"):
            client.lookup_ruc("20000000000", "mock-key")

    @patch.object(client, "build_opener")
    def test_invalid_input_does_not_use_network(self, opener):
        for ruc, key in [("123", "mock-key"), ("20000000000", "")]:
            with self.assertRaises(client.HaydatoError):
                client.lookup_ruc(ruc, key)
        opener.assert_not_called()

    @patch.object(client, "build_opener")
    def test_dni_uses_its_endpoint_and_ignores_mismatched_data(self, opener):
        data = {"dni": "00001234", "nombre_completo": "Persona ficticia"}
        responder = opener.return_value.open
        responder.return_value = io.BytesIO(json.dumps({"success": True, "data": data}).encode())
        self.assertEqual(client.lookup_dni("00001234", "fixture"), data)
        self.assertEqual(responder.call_args.args[0].full_url, "https://haydato.com/api/dni/00001234")
        responder.return_value = io.BytesIO(b'{"success":true,"data":{"dni":"00001235","nombre_completo":"Otro"}}')
        with self.assertRaisesRegex(client.HaydatoError, "verificar"):
            client.lookup_dni("00001234", "fixture")

    @patch.object(client, "build_opener")
    def test_dni_rejects_missing_name_and_oversized_body(self, opener):
        responder = opener.return_value.open
        responder.return_value = io.BytesIO(b'{"success":true,"data":{"dni":"00001234"}}')
        with self.assertRaisesRegex(client.HaydatoError, "nombre completo"):
            client.lookup_dni("00001234", "fixture")
        responder.return_value = io.BytesIO(b" " * 65537)
        with self.assertRaisesRegex(client.HaydatoError, "tamaño permitido"):
            client.lookup_dni("00001234", "fixture")


if __name__ == "__main__":
    unittest.main()

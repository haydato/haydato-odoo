import importlib.util
import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / "l10n_pe_vat/client.py"
spec = importlib.util.spec_from_file_location("haydato_local_client", source)
client = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client)


class TestTransport(unittest.TestCase):
    @patch.object(client, "build_opener")
    def test_all_document_and_padron_calls_use_haydato(self, opener):
        send = opener.return_value.open
        ruc, dni = "20131312955", "00001234"
        for number, key, path, lookup in (
            (ruc, "ruc", f"ruc/{ruc}", lambda: client.lookup_ruc(ruc, "fixture")),
            (dni, "dni", f"dni/{dni}", lambda: client.lookup_dni(dni, "fixture")),
            *((ruc, "ruc", f"ruc/{ruc}/detalle?tipo={kind}",
               lambda kind=kind: client.lookup_padron(ruc, kind, "fixture")) for kind in sorted(client.PADRON_TYPES)),
        ):
            payload = {key: number, "success": True, "nombre_completo": "Persona ficticia",
                       "razon_social": "Organización ficticia"}
            send.return_value = io.BytesIO(json.dumps({"success": True, "data": payload}).encode())
            self.assertEqual(lookup(), payload)
            request = send.call_args.args[0]
            self.assertEqual(request.full_url, f"https://haydato.com/api/{path}")
            self.assertEqual(request.get_header("X-api-key"), "fixture")

    @patch.object(client, "build_opener")
    def test_ambiguous_padron_is_not_a_negative_result(self, opener):
        opener.return_value.open.return_value = io.BytesIO(b'{"success":true,"data":{"success":false}}')
        with self.assertRaisesRegex(client.HaydatoError, "no confirmó"):
            client.lookup_padron("20131312955", "agente-retencion", "fixture")

    @patch.object(client, "build_opener")
    def test_untrusted_padron_kind_and_invalid_dni_do_not_call_api(self, opener):
        with self.assertRaises(client.HaydatoError):
            client.lookup_padron("20131312955", "externo", "fixture")
        with self.assertRaises(client.HaydatoError):
            client.lookup_dni("123", "fixture")
        opener.assert_not_called()


if __name__ == "__main__":
    unittest.main()

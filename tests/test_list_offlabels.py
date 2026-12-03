import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch

SRC_DIR = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

from commands import list_offlabels
from services.solum_core import SolumAPIError


class FakeDB:
    def __init__(self, responses):
        self.responses = list(responses)
        self.queries = []

    def ejecutar_consulta(self, query, params=None):
        self.queries.append((query, params))
        if not self.responses:
            return []
        return self.responses.pop(0)


class ListOffLabelsCommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patches = [
            patch("commands.list_offlabels.image_dir", return_value=Path(self.tmp.name)),
            patch("commands.list_offlabels.serve_http_root", return_value=8765),
            patch("commands.list_offlabels.public_base_url", return_value="http://localhost:8765"),
        ]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.tmp.cleanup()

    def _assert_read_only(self, db):
        for query, _params in db.queries:
            verb = query.strip().split()[0].upper()
            self.assertEqual(verb, "SELECT", query)

    def test_store_list_success_is_the_only_skip(self):
        self.assertEqual(list_offlabels._status_from_update("SUCCESS"), "ON")
        self.assertEqual(list_offlabels._status_from_update("TIMEOUT"), "TIMEOUT")
        self.assertEqual(list_offlabels._status_from_update("PROCESSING"), "OFF")
        self.assertEqual(list_offlabels._status_from_update("FAILED"), "ERROR")

    def test_missing_args_prints_usage(self):
        db = FakeDB([])
        buf = io.StringIO()
        with redirect_stdout(buf):
            list_offlabels.execute(db, "cli-test", [])
        out = buf.getvalue()
        self.assertIn("Error: Missing database name.", out)
        self.assertIn("Usage: list-offlabels <database_name|*>", out)
        self.assertIn("READ ONLY", out)
        self.assertIn("common/labels", out)
        self.assertIn("LABEL NAME", out)
        self.assertEqual(db.queries, [])

    def test_bulk_lists_only_off_and_timeout_labels(self):
        db = FakeDB([
            [{"labels_user": "TWI", "labels_password": "1024"}],
            [
                {"id": 116, "etiqueta": "BE5", "mac": "AA:01", "activo": 1},
                {"id": 113, "etiqueta": "BE2", "mac": "AA:02", "activo": 1},
                {"id": 19, "etiqueta": "BE8", "mac": "AA:03", "activo": 1},
                {"id": 162, "etiqueta": "C11", "mac": "AA:04", "activo": 1},
            ],
        ])

        def request(method, endpoint, company=None):
            self.assertIn("common/labels?", endpoint)
            self.assertNotIn("labels/detail", endpoint)
            return {
                "status": "SUCCESS",
                "raw_data": {
                    "labelList": [
                        {"labelCode": "AA01", "updateStatus": "TIMEOUT", "lastResponseTime": "2026-10-21 22:42:39"},
                        {"labelCode": "AA02", "updateStatus": "SUCCESS", "lastResponseTime": "2026-10-21 22:42:40"},
                        {"labelCode": "AA03", "updateStatus": "PROCESSING", "lastResponseTime": "2026-10-21 22:00:00"},
                        {"labelCode": "AA04", "updateStatus": "FAILED", "lastResponseTime": "2026-10-21 21:00:00"},
                    ]
                },
            }

        def details(label_mac, company, store):
            flat = label_mac.replace(":", "").upper()
            # La lista dice TIMEOUT, pero labels/detail trae PROCESSING → OFF, como list-labels.
            if flat == "AA01":
                return {"status": "SUCCESS", "status_at": "OFF", "last_connection": "2026-10-21 22:42:39"}
            if flat == "AA03":
                return {"status": "SUCCESS", "status_at": "OFF", "last_connection": "2026-10-21 22:00:00"}
            if flat == "AA04":
                return {"status": "SUCCESS", "status_at": "TIMEOUT", "last_connection": "2026-10-21 21:00:00"}
            return {"status": "SUCCESS", "status_at": "ON", "last_connection": "N/A"}

        service = MagicMock()
        service.core.request.side_effect = request
        service.get_details.side_effect = details
        service.get_type_info.return_value = {
            "status": "SUCCESS",
            "totalPage": "7",
            "nfc": "YES",
            "responseMessage": "SUCCESS",
        }

        buf = io.StringIO()
        with patch("commands.list_offlabels.SolumLabelService", return_value=service):
            with redirect_stdout(buf):
                list_offlabels.execute(db, "cli-test", ["riu_meloneras"])

        out = buf.getvalue()
        self._assert_read_only(db)
        labels_sql = next(query for query, _params in db.queries if "dispositivos_etiquetas" in query)
        self.assertIn("`bd_feeltourist_riu_meloneras`.dispositivos_etiquetas", labels_sql)
        self.assertIn("WHERE activo = %s", labels_sql)
        self.assertNotIn("etiquetas_aps", labels_sql)
        self.assertEqual(service.get_details.call_count, 3)
        self.assertEqual(service.get_type_info.call_count, 3)
        self.assertIn("BE5", out)
        self.assertIn("BE8", out)
        self.assertIn("C11", out)
        self.assertIn("🔴 OFF", out)
        self.assertIn("🟡 TIMEOUT", out)
        self.assertIn("22:42:39", out)
        self.assertIn("TOTAL PAGE", out)
        self.assertIn("SUCCESS", out)
        self.assertNotIn("BE2", out)
        self.assertIn("Total labels found: 3", out)
        self.assertIn("Completed in", out)
        self.assertIn("http://localhost:8765/offlabels-latest.html", out)
        self.assertIn("Download CSV", out)
        report = Path(self.tmp.name) / "offlabels-latest.html"
        csv_file = next(Path(self.tmp.name).glob("offlabels-*.csv"))
        self.assertIn("BE5", report.read_text(encoding="utf-8"))
        self.assertIn("Descargar CSV", report.read_text(encoding="utf-8"))
        self.assertIn('id="from-date"', report.read_text(encoding="utf-8"))
        self.assertIn("Última conexión desde", report.read_text(encoding="utf-8"))
        self.assertIn("BE5", csv_file.read_text(encoding="utf-8-sig"))
        csv_text = csv_file.read_text(encoding="utf-8-sig")
        self.assertNotIn("BE2", csv_text)
        self.assertIn("OFF", csv_text)
        self.assertIn("TIMEOUT", csv_text)

    def test_bulk_failure_falls_back_to_label_detail(self):
        db = FakeDB([
            [{"labels_user": "TWI", "labels_password": "1"}],
            [{"id": 1, "etiqueta": "P9", "mac": "AA:BB", "activo": 1}],
        ])
        service = MagicMock()
        service.core.request.side_effect = SolumAPIError("404 no list")
        service.get_details.return_value = {
            "status": "SUCCESS",
            "status_at": "OFF",
            "last_connection": "2026-10-21 22:42:39",
        }
        service.get_type_info.return_value = {"status": "EMPTY"}
        buf = io.StringIO()
        with patch("commands.list_offlabels.SolumLabelService", return_value=service):
            with redirect_stdout(buf):
                list_offlabels.execute(db, "cli-test", ["madrid"])
        self.assertIn("P9", buf.getvalue())
        self.assertIn("🔴 OFF", buf.getvalue())
        service.get_details.assert_called_once()

    def test_wildcard_uses_same_prefix_as_list_labels(self):
        db = FakeDB([
            [{"schema_name": "bd_feeltourist_madrid"}],
            [{"labels_user": "TWI", "labels_password": "1"}],
            [],
        ])
        buf = io.StringIO()
        with redirect_stdout(buf):
            list_offlabels.execute(db, "cli-test", ["*"])
        self._assert_read_only(db)
        self.assertEqual(db.queries[0][1], ("bd_feeltourist_%",))
        self.assertIn("No labels found matching the criteria.", buf.getvalue())
        self.assertIn("Completed in", buf.getvalue())

    def test_quoted_database_skips_prefix(self):
        db = FakeDB([
            [{"labels_user": "962", "labels_password": "9"}],
            [{"id": 3, "etiqueta": "P9", "mac": "AA", "activo": 1}],
        ])
        service = MagicMock()
        service.core.request.return_value = {
            "status": "SUCCESS",
            "raw_data": {"labelList": [{"labelCode": "AA", "updateStatus": "TIMEOUT", "lastResponseTime": "N/A"}]},
        }
        service.get_type_info.return_value = {
            "status": "SUCCESS", "totalPage": "2", "nfc": "NO", "responseMessage": "SUCCESS",
        }
        with patch("commands.list_offlabels.SolumLabelService", return_value=service):
            with redirect_stdout(io.StringIO()):
                list_offlabels.execute(db, "cli-test", ['"bd_twistic_demo"'])
        self._assert_read_only(db)
        self.assertIn("`bd_twistic_demo`.dispositivos_etiquetas", db.queries[1][0])
        self.assertNotIn("bd_feeltourist_bd_twistic_demo", db.queries[1][0])

    def test_missing_solum_config_is_not_listed(self):
        db = FakeDB([
            [],
            [{"id": 1, "etiqueta": "SinCfg", "mac": "AA", "activo": 1}],
        ])
        buf = io.StringIO()
        with patch("commands.list_offlabels.SolumLabelService") as service_cls:
            with redirect_stdout(buf):
                list_offlabels.execute(db, "cli-test", ["madrid"])
        service_cls.assert_not_called()
        out = buf.getvalue()
        self._assert_read_only(db)
        self.assertNotIn("SinCfg", out)
        self.assertIn("No labels found matching the criteria.", out)
        self.assertIn("could not be checked", out)
        self.assertNotIn("Completed in", out)
        self.assertNotIn("REPORT LINK", out)


if __name__ == "__main__":
    unittest.main()

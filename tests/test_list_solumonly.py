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

from commands import list_solumonly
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


class ListSolumOnlyCommandTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patches = [
            patch("commands.list_solumonly.image_dir", return_value=Path(self.tmp.name)),
            patch("commands.list_solumonly.serve_http_root", return_value=8765),
            patch("commands.list_solumonly.public_base_url", return_value="http://localhost:8765"),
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

    def _service(self, pages):
        def request(method, endpoint, company=None):
            self.assertEqual(method, "GET")
            self.assertIn("common/labels?", endpoint)
            self.assertNotIn("labels/detail", endpoint)
            for marker, payload in pages.items():
                if f"page={marker}" in endpoint:
                    return payload
            return {"status": "SUCCESS", "raw_data": {"labelList": []}}

        service = MagicMock()
        service.core.request.side_effect = request
        return service

    def test_missing_args_prints_usage(self):
        db = FakeDB([])
        buf = io.StringIO()
        with redirect_stdout(buf):
            list_solumonly.execute(db, "cli-test", [])
        out = buf.getvalue()
        self.assertIn("Error: Missing database name.", out)
        self.assertIn("Usage: list-solumonly <database_name|*>", out)
        self.assertIn("READ ONLY", out)
        self.assertIn("common/labels", out)
        self.assertIn("dispositivos_etiquetas", out)
        self.assertEqual(db.queries, [])

    def test_lists_solum_labels_missing_from_the_hotel_table(self):
        db = FakeDB([
            [{"labels_user": "TWI", "labels_password": "1024"}],
            [
                {"mac": "AA:01"},
                {"mac": "aa-02"},
                {"mac": "AA03", "activo": 0},
            ],
        ])
        service = self._service({
            0: {
                "status": "SUCCESS",
                "raw_data": {
                    "labelList": [
                        {
                            "labelCode": "AA01",
                            "updateStatus": "SUCCESS",
                            "type": "NEWTON_GRAPHIC_4_2_RED_NFC",
                            "gateway": {"name": "D02544FFFE1F6B0C"},
                            "battery": "GOOD",
                            "signal": "EXCELLENT",
                            "lastResponseTime": "2026-10-25 18:23:23.189322",
                        },
                        {
                            "labelCode": "AA02",
                            "updateStatus": "TIMEOUT",
                            "type": "NEWTON",
                            "gateway": {"name": "GW2"},
                            "battery": "LOW",
                            "signal": "BAD",
                            "lastResponseTime": "2026-10-25 10:00:00",
                        },
                        {
                            "labelCode": "AA03",
                            "updateStatus": "PROCESSING",
                            "type": "NEWTON",
                            "battery": "GOOD",
                            "signal": "GOOD",
                            "lastResponseTime": "2026-10-25 11:00:00",
                        },
                        {
                            "labelCode": "AA04",
                            "updateStatus": "FAILED",
                            "networkStatus": True,
                            "type": "NEWTON_GRAPHIC_1_6",
                            "gateway": "GW4",
                            "battery": "BAD",
                            "signal": "POOR",
                            "lastResponseTime": "2026-10-25 12:00:00",
                        },
                        {
                            "labelCode": "AA05",
                            "updateStatus": "SUCCESS",
                            "networkStatus": False,
                            "type": "NEWTON",
                            "lastResponseTime": "2026-10-19 14:24:49",
                        },
                    ]
                },
            }
        })
        buf = io.StringIO()
        with patch("commands.list_solumonly.SolumLabelService", return_value=service):
            with redirect_stdout(buf):
                list_solumonly.execute(db, "cli-test", ["riu_meloneras"])

        out = buf.getvalue()
        self._assert_read_only(db)
        labels_sql = next(query for query, _params in db.queries if "dispositivos_etiquetas" in query)
        self.assertIn("`bd_feeltourist_riu_meloneras`.dispositivos_etiquetas", labels_sql)
        self.assertNotIn("activo", labels_sql.lower())
        self.assertNotIn("etiquetas_aps", labels_sql)
        self.assertNotIn("AA01", out)
        self.assertNotIn("AA02", out)
        self.assertNotIn("AA03", out)
        self.assertIn("AA04", out)
        self.assertIn("AA05", out)
        self.assertLess(out.index("EN RED"), out.index("AA04"))
        self.assertLess(out.index("AA04"), out.index("SIN RED"))
        self.assertLess(out.index("SIN RED"), out.index("AA05"))
        self.assertIn("🔴 FAILED", out)
        self.assertIn("GW4", out)
        self.assertIn("NEWTON_GRAPHIC_1_6", out)
        self.assertIn("2026-10-25 12:00:00", out)
        self.assertIn("Total labels found: 2", out)
        self.assertIn("Completed in", out)
        self.assertIn("http://localhost:8765/solumonly-latest.html", out)
        self.assertIn("Download CSV", out)
        report = (Path(self.tmp.name) / "solumonly-latest.html").read_text(encoding="utf-8")
        csv_text = next(Path(self.tmp.name).glob("solumonly-*.csv")).read_text(encoding="utf-8-sig")
        self.assertIn("AA04", report)
        self.assertIn("EN RED (1)", report)
        self.assertIn("SIN RED (1)", report)
        self.assertIn("Descargar CSV", report)
        self.assertIn('id="from-date"', report)
        self.assertIn("Última conexión desde", report)
        self.assertIn('data-last="2026-10-25 12:00:00"', report)
        self.assertNotIn("AA01", report)
        self.assertIn("AA04", csv_text)
        self.assertIn("FAILED", csv_text)
        self.assertNotIn("AA03", csv_text)

    def test_later_pages_are_included(self):
        db = FakeDB([
            [{"labels_user": "TWI", "labels_password": "1"}],
            [{"mac": "AA01"}],
        ])
        service = self._service({
            0: {"status": "SUCCESS", "raw_data": {"labelList": [{"labelCode": "AA01", "updateStatus": "SUCCESS"}]}},
            1: {"status": "SUCCESS", "raw_data": {"labelList": [{"labelCode": "BB02", "updateStatus": "TIMEOUT", "gateway": {"name": "GW"}}]}},
        })
        buf = io.StringIO()
        with patch("commands.list_solumonly._PAGE_SIZE", 1), patch(
            "commands.list_solumonly.SolumLabelService", return_value=service
        ):
            with redirect_stdout(buf):
                list_solumonly.execute(db, "cli-test", ["madrid"])
        out = buf.getvalue()
        self.assertIn("BB02", out)
        self.assertNotIn("AA01", out)
        self.assertIn("🟡 TIMEOUT", out)
        self.assertIn("Total labels found: 1", out)
        self.assertEqual(service.core.request.call_count, 3)

    def test_failed_solum_list_does_not_invent_missing_labels(self):
        db = FakeDB([
            [{"labels_user": "TWI", "labels_password": "1"}],
            [{"mac": "AA01"}],
        ])
        service = MagicMock()
        service.core.request.side_effect = SolumAPIError("timeout")
        buf = io.StringIO()
        with patch("commands.list_solumonly.SolumLabelService", return_value=service):
            with redirect_stdout(buf):
                list_solumonly.execute(db, "cli-test", ["madrid"])
        out = buf.getvalue()
        self._assert_read_only(db)
        self.assertNotIn("AA01", out)
        self.assertIn("Solum list failed", out)
        self.assertIn("No labels found matching the criteria.", out)
        self.assertNotIn("Completed in", out)
        self.assertNotIn("REPORT LINK", out)
        self.assertFalse(any("dispositivos_etiquetas" in query for query, _params in db.queries))

    def test_database_error_does_not_mark_the_whole_store_as_missing(self):
        class RaisingDB(FakeDB):
            def ejecutar_consulta(self, query, params=None):
                self.queries.append((query, params))
                if "dispositivos_etiquetas" in query:
                    raise RuntimeError("boom")
                if not self.responses:
                    return []
                return self.responses.pop(0)

        db = RaisingDB([
            [{"labels_user": "TWI", "labels_password": "1"}],
        ])
        service = self._service({
            0: {"status": "SUCCESS", "raw_data": {"labelList": [{"labelCode": "CC01", "updateStatus": "SUCCESS"}]}},
        })
        buf = io.StringIO()
        with patch("commands.list_solumonly.SolumLabelService", return_value=service):
            with redirect_stdout(buf):
                list_solumonly.execute(db, "cli-test", ["madrid"])
        out = buf.getvalue()
        self.assertNotIn("CC01", out)
        self.assertIn("could not read the hotel table", out)
        self.assertIn("No labels found matching the criteria.", out)
        self.assertNotIn("Completed in", out)
        self.assertNotIn("REPORT LINK", out)

    def test_missing_solum_config_skips_the_hotel(self):
        db = FakeDB([[]])
        buf = io.StringIO()
        with patch("commands.list_solumonly.SolumLabelService") as service_cls:
            with redirect_stdout(buf):
                list_solumonly.execute(db, "cli-test", ["madrid"])
        service_cls.assert_not_called()
        out = buf.getvalue()
        self._assert_read_only(db)
        self.assertIn("no Solum company/store", out)
        self.assertIn("No labels found matching the criteria.", out)
        self.assertNotIn("Completed in", out)
        self.assertNotIn("REPORT LINK", out)
        self.assertNotIn("CSV LINK", out)

    def test_wildcard_uses_same_prefix_as_list_labels(self):
        db = FakeDB([
            [{"schema_name": "bd_feeltourist_madrid"}],
            [],
        ])
        buf = io.StringIO()
        with redirect_stdout(buf):
            list_solumonly.execute(db, "cli-test", ["*"])
        self._assert_read_only(db)
        self.assertEqual(db.queries[0][1], ("bd_feeltourist_%",))
        self.assertIn("no Solum company/store", buf.getvalue())

    def test_quoted_database_skips_prefix(self):
        db = FakeDB([
            [{"labels_user": "962", "labels_password": "9"}],
            [],
        ])
        service = self._service({
            0: {"status": "SUCCESS", "raw_data": {"labelList": [{"labelCode": "DD01", "updateStatus": "SUCCESS"}]}},
        })
        with patch("commands.list_solumonly.SolumLabelService", return_value=service):
            with redirect_stdout(io.StringIO()):
                list_solumonly.execute(db, "cli-test", ['"bd_twistic_demo"'])
        self._assert_read_only(db)
        self.assertIn("`bd_twistic_demo`.dispositivos_etiquetas", db.queries[1][0])
        self.assertNotIn("bd_feeltourist_bd_twistic_demo", db.queries[1][0])


if __name__ == "__main__":
    unittest.main()

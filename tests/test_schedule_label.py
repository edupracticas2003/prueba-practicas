import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from unittest.mock import patch

SRC_DIR = os.path.join(os.path.dirname(__file__), "..", "src")
sys.path.insert(0, os.path.abspath(SRC_DIR))

from commands import schedule_label
from services.solum_core import SolumAPIError


NOW = datetime(2026, 11, 2, 12, 0, tzinfo=timezone.utc)
MAC = "040602A3B69D"


class FakeDB:
    def __init__(self, responses):
        self.responses = list(responses)
        self.queries = []

    def ejecutar_consulta(self, query, params=None):
        self.queries.append((query, params))
        if not self.responses:
            return []
        return self.responses.pop(0)


class FakeCore:
    def __init__(self, scripted=None, error=None):
        self.calls = []
        self.scripted = scripted if scripted is not None else {"status": "SUCCESS", "raw_data": {}}
        self.error = error

    def request(self, method, endpoint, json_data=None, params=None, company="962"):
        self.calls.append({
            "method": method,
            "endpoint": endpoint,
            "json_data": json_data,
            "params": params,
            "company": company,
        })
        if self.error:
            raise self.error
        return self.scripted


class ScheduleLabelCommandTests(unittest.TestCase):
    def _run(self, db, args, core=None):
        core = core or FakeCore()
        buf = io.StringIO()
        with patch("commands.schedule_label.SolumCoreClient", return_value=core), \
             patch("commands.schedule_label._utcnow", return_value=NOW), \
             redirect_stdout(buf):
            schedule_label.execute(db, "cli-test", args)
        return buf.getvalue(), core

    def _assert_read_only(self, db):
        for query, _params in db.queries:
            verb = query.strip().split()[0].upper()
            self.assertEqual(verb, "SELECT", query)

    def _config_db(self):
        return FakeDB([
            [{"labels_user": "TWI", "labels_password": "STORE1"}],
            [{"id": 7, "etiqueta": "Mesa 1", "mac": MAC, "activo": 1}],
        ])

    def test_missing_args_prints_usage_and_does_not_query(self):
        db = FakeDB([])
        out, core = self._run(db, [])
        self.assertIn("Missing database name and MAC.", out)
        self.assertIn("Without YES", out)
        self.assertIn("UTC", out)
        self.assertEqual(db.queries, [])
        self.assertEqual(core.calls, [])

    def test_star_is_rejected(self):
        db = FakeDB([])
        out, core = self._run(db, ["*", MAC])
        self.assertIn("not allowed", out)
        self.assertEqual(db.queries, [])
        self.assertEqual(core.calls, [])

    def test_quoted_name_skips_prefix_and_lists_with_get_only(self):
        db = self._config_db()
        core = FakeCore({"status": "SUCCESS", "raw_data": {"scheduleList": [
            {"displayPage": 2, "startTime": "2026-11-03 13:00:00", "endTime": "2026-11-03 15:00:00"}
        ]}})
        out, core = self._run(db, ['"bd_twistic_demo"', MAC], core)
        self.assertIn("bd_twistic_demo", out)
        self.assertIn("14:00 España", out)
        self.assertIn("Mesa 1", out)
        self.assertEqual(core.calls[0]["method"], "GET")
        self.assertEqual(core.calls[0]["endpoint"], "common/labels/schedule")
        self.assertEqual(core.calls[0]["params"]["label"], MAC)
        self.assertEqual(core.calls[0]["params"]["store"], "STORE1")
        self.assertEqual(len(core.calls), 1)
        self.assertEqual(db.queries[0][1], ("bd_twistic_demo",))
        self._assert_read_only(db)

    def test_unquoted_name_uses_prefix(self):
        db = self._config_db()
        out, _core = self._run(db, ["madrid", MAC])
        self.assertIn("bd_feeltourist_madrid", out)
        self.assertEqual(db.queries[0][1], ("bd_feeltourist_madrid",))

    def test_add_without_yes_does_not_post(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add", "2",
            "2026-11-03", "13:00", "2026-11-03", "15:00",
        ])
        self.assertIn("Nothing was sent", out)
        self.assertIn("page 2", out)
        self.assertIn("14:00 España", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET"])
        self._assert_read_only(db)

    def test_add_yes_posts_one_window(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add", "2",
            "2026-11-03", "13:00", "2026-11-03", "15:00", "YES",
        ])
        self.assertIn("Solum accepted", out)
        self.assertEqual(core.calls[1]["method"], "POST")
        self.assertEqual(core.calls[1]["json_data"], {
            "scheduleData": {
                "labelCodes": [MAC],
                "scheduleList": [
                    {
                        "displayPage": 2,
                        "startTime": "2026-11-03 13:00",
                        "endTime": "2026-11-03 15:00",
                    },
                    {
                        "displayPage": 1,
                        "startTime": "2026-11-03 15:00",
                        "endTime": "2026-11-03 15:05",
                    },
                ],
            }
        })
        self.assertIn("glass stays on page 1", out)
        self.assertEqual(core.calls[1]["params"], {"company": "TWI", "store": "STORE1"})
        self._assert_read_only(db)

    def test_add_yes_posts_two_windows_in_one_call(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add",
            "2", "2026-11-03", "13:00", "2026-11-03", "13:05",
            "3", "2026-11-03", "13:05", "2026-11-03", "13:10",
            "YES",
        ])
        self.assertIn("Solum accepted", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET", "POST"])
        self.assertEqual(core.calls[1]["json_data"], {
            "scheduleData": {
                "labelCodes": [MAC],
                "scheduleList": [
                    {
                        "displayPage": 2,
                        "startTime": "2026-11-03 13:00",
                        "endTime": "2026-11-03 13:05",
                    },
                    {
                        "displayPage": 3,
                        "startTime": "2026-11-03 13:05",
                        "endTime": "2026-11-03 13:10",
                    },
                    {
                        "displayPage": 1,
                        "startTime": "2026-11-03 13:10",
                        "endTime": "2026-11-03 13:15",
                    },
                ],
            }
        })
        self._assert_read_only(db)

    def test_two_windows_without_yes_does_not_post(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add",
            "2", "2026-11-03", "13:00", "2026-11-03", "13:05",
            "3", "2026-11-03", "13:05", "2026-11-03", "13:10",
        ])
        self.assertIn("page 2", out)
        self.assertIn("page 3", out)
        self.assertIn("Nothing was sent", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET"])

    def test_overlapping_windows_are_not_sent(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add",
            "2", "2026-11-03", "13:00", "2026-11-03", "13:10",
            "3", "2026-11-03", "13:05", "2026-11-03", "13:15",
            "YES",
        ])
        self.assertIn("overlap", out)
        self.assertIn("Nothing was sent", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET"])

    def test_add_rejects_a_start_inside_five_minutes(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add", "2",
            "2026-11-02", "12:04", "2026-11-02", "12:09", "YES",
        ])
        self.assertIn("5 minutes", out)
        self.assertIn("Nothing was sent", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET"])

    def test_add_yes_allows_a_start_five_minutes_ahead(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add", "2",
            "2026-11-02", "12:05", "2026-11-02", "12:10", "YES",
        ])
        self.assertIn("Solum accepted", out)
        self.assertEqual(core.calls[1]["method"], "POST")
        self.assertEqual(core.calls[1]["json_data"]["scheduleData"]["scheduleList"], [
            {
                "displayPage": 2,
                "startTime": "2026-11-02 12:05",
                "endTime": "2026-11-02 12:10",
            },
            {
                "displayPage": 1,
                "startTime": "2026-11-02 12:10",
                "endTime": "2026-11-02 12:15",
            },
        ])

    def test_add_ending_on_page_one_is_not_duplicated(self):
        db = self._config_db()
        out, core = self._run(db, [
            '"bd_twistic_demo"', MAC, "add", "1",
            "2026-11-03", "13:00", "2026-11-03", "15:00", "YES",
        ])
        self.assertIn("last window is page 1", out)
        self.assertEqual(core.calls[1]["json_data"]["scheduleData"]["scheduleList"], [{
            "displayPage": 1,
            "startTime": "2026-11-03 13:00",
            "endTime": "2026-11-03 15:00",
        }])

    def test_add_rejects_page_zero_without_calling_solum(self):
        db = FakeDB([])
        out, core = self._run(db, ['"bd_twistic_demo"', MAC, "add", "0", "2026-11-03T13:00", "2026-11-03T15:00", "YES"])
        self.assertIn("page must be a number", out)
        self.assertEqual(db.queries, [])
        self.assertEqual(core.calls, [])

    def test_delete_without_yes_does_not_delete(self):
        db = self._config_db()
        core = FakeCore({"status": "SUCCESS", "raw_data": {"scheduleList": [
            {"displayPage": 1, "startTime": "2026-11-03 13:00:00", "endTime": "2026-11-03 15:00:00"}
        ]}})
        out, core = self._run(db, ['"bd_twistic_demo"', MAC, "delete"], core)
        self.assertIn("Nothing was sent", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET"])

    def test_delete_yes_sends_company_and_label_code(self):
        db = self._config_db()
        core = FakeCore({"status": "SUCCESS", "raw_data": {"scheduleList": [
            {"displayPage": 1, "startTime": "2026-11-03 13:00:00", "endTime": "2026-11-03 15:00:00"}
        ]}})
        out, core = self._run(db, ['"bd_twistic_demo"', MAC, "delete", "YES"], core)
        self.assertIn("removed the schedules", out)
        self.assertEqual(core.calls[1]["method"], "DELETE")
        self.assertEqual(core.calls[1]["params"], {"company": "TWI", "labelCode": MAC})
        self.assertNotIn("store", core.calls[1]["params"])
        self._assert_read_only(db)

    def test_delete_yes_with_no_schedules_does_not_call_delete(self):
        db = self._config_db()
        out, core = self._run(db, ['"bd_twistic_demo"', MAC, "delete", "YES"])
        self.assertIn("nothing to delete", out)
        self.assertEqual([call["method"] for call in core.calls], ["GET"])

    def test_missing_solum_config_does_not_call_solum(self):
        db = FakeDB([[]])
        out, core = self._run(db, ['"bd_twistic_demo"', MAC])
        self.assertIn("no Solum company/store", out)
        self.assertEqual(core.calls, [])

    def test_solum_error_is_printed(self):
        db = self._config_db()
        core = FakeCore(error=SolumAPIError("schedule down"))
        out, _core = self._run(db, ['"bd_twistic_demo"', MAC], core)
        self.assertIn("Could not read schedules", out)
        self.assertIn("schedule down", out)

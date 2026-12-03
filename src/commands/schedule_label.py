# commands/schedule_label.py
"""Programa el cambio de página de una etiqueta en Solum.

Solum guarda la franja en UTC. Este comando enseña esa hora y la de España
antes de enviar nada. Sin YES al final no hay POST ni DELETE.
La base del hotel solo se lee con SELECT.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from database import MySQLConnection
from tw_logger import log_loki
from services.solum_core import SolumAPIError, SolumCoreClient

# El CLI registra el comando por el nombre del fichero: schedule-label
description = "Shows or sets a Solum page schedule for one label"

pref_db = "bd_feeltourist_"
_ENDPOINT = "common/labels/schedule"
_MIN_LEAD = timedelta(minutes=5)
_IDLE_FLIP = timedelta(minutes=5)
_MAX_SCHEDULES = 20
_MAX_PAGE = 10
_SPAIN = ZoneInfo("Europe/Madrid")


def _usage(error="Missing database name and MAC."):
    print(f"\n❌ Error: {error}")
    print("💡 Usage:")
    print("   schedule-label <database_name> <mac>")
    print("   schedule-label <database_name> <mac> add <page> <start> <end> [<page> <start> <end> ...]")
    print("   schedule-label <database_name> <mac> add <page> <start> <end> [<page> <start> <end> ...] YES")
    print("   schedule-label <database_name> <mac> delete")
    print("   schedule-label <database_name> <mac> delete YES")
    print("\n📝 ARGUMENTS:")
    print("   1. <database_name>  (Required)")
    print("      • Suffix of the hotel (e.g. 'madrid'). The prefix bd_feeltourist_ is added.")
    print("      • Wrap the full schema in quotes to skip the prefix: \"bd_twistic_demo\".")
    print("      • '*' is not accepted. This command touches one Solum store.")
    print("   2. <mac>  (Required)")
    print("      • 12 hex characters. ':' and '-' are removed.")
    print("   3. Action. If you omit it, the command only lists schedules (GET).")
    print("      • add <page> <start> <end> [<page> <start> <end> ...]")
    print("        page is 1..10. The label must already have that page.")
    print("        start and end are UTC, written as two words each:")
    print("        2026-11-03 13:00 2026-11-03 15:00")
    print("        You can also use one word with T: 2026-11-03T13:00")
    print("        Repeat page, start and end to send several windows together.")
    print("      • delete")
    print("        Removes every schedule of that MAC in the Solum company.")
    print("        It is the same button as the Solum panel. It is not one row.")
    print("\n🕐 CLOCK:")
    print("   • Type the start and end in UTC. Solum stores the schedule in UTC.")
    print("   • Spain (Peninsula) is one hour ahead of UTC in winter and two in summer.")
    print("   • 13:00 UTC is 14:00 in Spain in winter and 15:00 in summer.")
    print("   • The list prints the UTC value Solum returned and the Spain clock.")
    print("   • Start must be at least 5 minutes after the current UTC time.")
    print("   • One send can hold up to 20 schedules.")
    print("\n⚠️  WHAT IT CHANGES:")
    print("   • add YES sends every window in that line in one POST.")
    print("     A second window in the same line stays. A later add replaces the list.")
    print("     If the last page is not 1, a 5-minute page 1 is added at the end.")
    print("     That flip puts page 1 back on the glass. After it, the glass stays on page 1.")
    print("     It does not change the template, the hotel row, or the Solum store.")
    print("   • delete YES sends DELETE common/labels/schedule for that MAC.")
    print("   • Without YES the command prints the plan and does not call POST or DELETE.")
    print("   • The hotel database is read with SELECT only.")
    print("\n📋 EXAMPLES:")
    print("   schedule-label \"bd_twistic_demo\" 040602A3B69D")
    print("   schedule-label \"bd_twistic_demo\" 040602A3B69D add 2 2026-11-03 13:00 2026-11-03 15:00")
    print("   schedule-label \"bd_twistic_demo\" 040602A3B69D add 2 2026-11-03 13:00 2026-11-03 15:00 YES")
    print("   schedule-label \"bd_twistic_demo\" 040602A3B69D add 2 2026-11-03 13:00 2026-11-03 13:05 3 2026-11-03 13:05 2026-11-03 13:10 YES")
    print("   schedule-label \"bd_twistic_demo\" 040602A3B69D delete YES")
    print()


def _utcnow():
    return datetime.now(timezone.utc)


def _target_db(token):
    if token == "*":
        return None, "schedule-label works on one hotel. '*' is not allowed."
    quoted = (token.startswith("'") and token.endswith("'")) or (
        token.startswith('"') and token.endswith('"')
    )
    name = token[1:-1].strip() if quoted else f"{pref_db}{token}"
    if not name or "`" in name:
        return None, "database name is not valid."
    return name, None


def _flat_mac(mac) -> str:
    return str(mac or "").replace(":", "").replace("-", "").replace(".", "").strip().upper()


def _valid_mac(mac: str) -> bool:
    return len(mac) == 12 and all(ch in "0123456789ABCDEF" for ch in mac)


def _parse_clock(token: str):
    text = str(token or "").strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def _take_clock(parts, index):
    """A clock is either 2026-11-03T13:00 or the two words 2026-11-03 13:00."""
    if index >= len(parts):
        return None, index
    joined = _parse_clock(parts[index])
    if joined is not None and " " not in parts[index] and "T" in parts[index].upper():
        return joined, index + 1
    if index + 1 < len(parts):
        joined = _parse_clock(f"{parts[index]} {parts[index + 1]}")
        if joined is not None:
            return joined, index + 2
    return None, index


def _parse_windows(rest, index):
    windows = []
    while index < len(rest):
        token = rest[index]
        if token.upper() == "YES" and index == len(rest) - 1 and windows:
            break
        if not token.isdigit() or not 1 <= int(token) <= _MAX_PAGE:
            if windows:
                return None, index, "add has extra words. End with YES only when you want to send it."
            return None, index, f"page must be a number from 1 to {_MAX_PAGE}."
        start, index = _take_clock(rest, index + 1)
        end, index = _take_clock(rest, index)
        if start is None or end is None:
            return None, index, "start and end must be UTC, like 2026-11-03 13:00."
        windows.append({"page": int(token), "start": start, "end": end})
    if not windows:
        return None, index, f"page must be a number from 1 to {_MAX_PAGE}."
    return windows, index, None


def _parse_action(rest):
    if not rest:
        return {"op": "list", "yes": False}, None
    verb = rest[0].lower()
    if verb == "delete":
        if len(rest) == 1:
            return {"op": "delete", "yes": False}, None
        if len(rest) == 2 and rest[1].upper() == "YES":
            return {"op": "delete", "yes": True}, None
        return None, "delete accepts only an optional YES."
    if verb != "add":
        return None, "The action must be add or delete. Omit it to list only."
    windows, index, error = _parse_windows(rest, 1)
    if error:
        return None, error
    yes = False
    if index < len(rest):
        if index == len(rest) - 1 and rest[index].upper() == "YES":
            yes = True
        else:
            return None, "add has extra words. End with YES only when you want to send it."
    return {"op": "add", "yes": yes, "windows": windows}, None


def _format_utc(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M")


def _spain_label(moment: datetime) -> str:
    utc = moment.replace(tzinfo=timezone.utc)
    local = utc.astimezone(_SPAIN)
    return local.strftime("%Y-%m-%d %H:%M España")


def _both_clocks(moment: datetime) -> str:
    return f"{_format_utc(moment)} UTC ({_spain_label(moment)})"


def _clock_from_api(value):
    text = str(value or "").strip().replace("T", " ")
    if not text:
        return "N/A"
    parsed = _parse_clock(text[:19])
    if parsed is None:
        return text
    return _both_clocks(parsed)


def _hotel_config(db: MySQLConnection, target_db: str):
    query = (
        "SELECT labels_user, labels_password FROM bd_twistic_sat.clients_centers "
        "WHERE db_name = %s LIMIT 1"
    )
    rows = db.ejecutar_consulta(query, (target_db,))
    if not rows:
        return "", ""
    row = rows[0] if isinstance(rows, list) else rows
    company = str(row.get("labels_user", "")).strip()
    store = str(row.get("labels_password", "")).strip()
    return company, store


def _hotel_rows(db: MySQLConnection, target_db: str, mac: str):
    query = f"SELECT id, etiqueta, mac, activo FROM `{target_db}`.dispositivos_etiquetas"
    rows = db.ejecutar_consulta(query) or []
    found = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        if _flat_mac(row.get("mac")) == mac:
            found.append(row)
    return found


def _schedules_from_raw(raw):
    if isinstance(raw, list):
        return raw, None
    if not isinstance(raw, dict) or not raw:
        return [], None
    items = raw.get("scheduleList")
    if isinstance(items, list):
        return items, None
    message = raw.get("responseMessage") or raw.get("responseCode")
    if message:
        return [], str(message)
    return [], None


def _load_schedules(core: SolumCoreClient, company: str, store: str, mac: str):
    result = core.request(
        "GET",
        _ENDPOINT,
        params={
            "company": company,
            "store": store,
            "label": mac,
            "activePage": "true",
        },
        company=company,
    )
    raw = result.get("raw_data") if isinstance(result, dict) else None
    return _schedules_from_raw(raw)


def _with_idle_page(windows):
    # shortcut: 5 min on page 1. Solum does not redraw the glass when a window ends.
    if windows[-1]["page"] == 1:
        return windows
    start = windows[-1]["end"]
    return windows + [{"page": 1, "start": start, "end": start + _IDLE_FLIP}]


def _windows_error(windows):
    if len(windows) > _MAX_SCHEDULES:
        return f"one send can hold up to {_MAX_SCHEDULES} schedules."
    # La hora escrita se lee como UTC. El reloj de comparación también es UTC.
    earliest = _utcnow().astimezone(timezone.utc).replace(tzinfo=None) + _MIN_LEAD
    previous_end = None
    for window in windows:
        if window["end"] <= window["start"]:
            return "end must be after start."
        if window["start"] < earliest:
            return "start must be at least 5 minutes from now (UTC)."
        if previous_end is not None and window["start"] < previous_end:
            return "windows overlap. Each window must start when the previous one has ended."
        previous_end = window["end"]
    return None


def _print_rows(schedules):
    if not schedules:
        print("Schedules: none.")
        return
    print(f"Schedules: {len(schedules)}")
    print(f"{'PAGE':<6} | {'START':<42} | {'END':<42} | TYPE")
    print("-" * 110)
    for row in schedules:
        if not isinstance(row, dict):
            print(row)
            continue
        page = row.get("displayPage", "N/A")
        kind = row.get("scheduleType") or row.get("state") or ""
        print(
            f"{str(page):<6} | {_clock_from_api(row.get('startTime')):<42} | "
            f"{_clock_from_api(row.get('endTime')):<42} | {kind}"
        )


def _print_hotel_rows(rows):
    if not rows:
        print("Twistic row: none. The schedule still uses this hotel's Solum store.")
        return
    for row in rows:
        activo = row.get("activo")
        state = "ON" if str(activo) == "1" else "OFF"
        print(
            f"Twistic row: id {row.get('id')} | {row.get('etiqueta') or 'N/A'} | "
            f"STATUS TW {state}"
        )


def _print_context(target_db, mac, company, rows):
    print(f"\nHotel database: {target_db}")
    print(f"Solum company: {company}")
    print(f"MAC: {mac}")
    _print_hotel_rows(rows)


def _send_add(core, company, store, mac, windows):
    body = {
        "scheduleData": {
            "labelCodes": [mac],
            "scheduleList": [
                {
                    "displayPage": window["page"],
                    "startTime": _format_utc(window["start"]),
                    "endTime": _format_utc(window["end"]),
                }
                for window in windows
            ],
        }
    }
    result = core.request(
        "POST",
        _ENDPOINT,
        json_data=body,
        params={"company": company, "store": store},
        company=company,
    )
    raw = result.get("raw_data") if isinstance(result, dict) else {}
    message = ""
    if isinstance(raw, dict):
        message = raw.get("responseMessage") or ""
    print(f"Solum accepted the schedule. {message}".rstrip())


def _send_delete(core, company, mac):
    result = core.request(
        "DELETE",
        _ENDPOINT,
        params={"company": company, "labelCode": mac},
        company=company,
    )
    raw = result.get("raw_data") if isinstance(result, dict) else {}
    message = ""
    if isinstance(raw, dict):
        message = raw.get("responseMessage") or ""
    print(f"Solum removed the schedules for this MAC. {message}".rstrip())


def execute(db: MySQLConnection, trace_id: str, args: list):
    """Lista o programa páginas en Solum. El hotel solo se lee."""
    if len(args) < 2:
        _usage()
        return

    target_db, db_error = _target_db(args[0])
    if db_error:
        _usage(db_error)
        return
    mac = _flat_mac(args[1])
    if not _valid_mac(mac):
        _usage("MAC must be 12 hex characters.")
        return
    action, action_error = _parse_action(args[2:])
    if action_error:
        _usage(action_error)
        return

    try:
        company, store = _hotel_config(db, target_db)
    except Exception as err:
        log_loki("WARNING", f"schedule-label no pudo leer la config: {err}", trace_id=trace_id)
        print(f"\n❌ Could not read the Solum company/store for {target_db}.\n")
        return
    if not company or not store:
        print(f"\n⚠️  {target_db}: no Solum company/store.\n")
        return

    try:
        rows = _hotel_rows(db, target_db, mac)
    except Exception as err:
        log_loki("WARNING", f"schedule-label no pudo leer etiquetas: {err}", trace_id=trace_id)
        print(f"⚠️  Could not read dispositivos_etiquetas in {target_db}.")
        rows = []

    core = SolumCoreClient(trace_id=trace_id)
    try:
        schedules, list_error = _load_schedules(core, company, store, mac)
    except SolumAPIError as err:
        log_loki("ERROR", f"schedule-label GET: {err}", trace_id=trace_id)
        print(f"\n❌ Could not read schedules from Solum: {err}\n")
        return

    _print_context(target_db, mac, company, rows)
    if list_error:
        print(f"⚠️  Solum list: {list_error}")
    else:
        _print_rows(schedules)

    if action["op"] == "list":
        print()
        return
    if list_error:
        print("Nothing was sent, because the current schedule list could not be read.\n")
        return

    if action["op"] == "delete":
        print("delete removes every schedule of this MAC in this Solum company.")
        print("It does not remove the label from the hotel database.")
        if not schedules:
            print("There is nothing to delete. Nothing was sent.\n")
            return
        if not action["yes"]:
            print("Nothing was sent. Repeat the same command with YES at the end to delete.\n")
            return
        try:
            _send_delete(core, company, mac)
        except SolumAPIError as err:
            log_loki("ERROR", f"schedule-label DELETE: {err}", trace_id=trace_id)
            print(f"❌ Solum did not delete the schedule: {err}\n")
            return
        print()
        return

    windows = sorted(action["windows"], key=lambda window: (window["start"], window["end"], window["page"]))
    sent = _with_idle_page(windows)
    problem = _windows_error(sent)
    if problem:
        print(f"❌ {problem}")
        print("Nothing was sent.\n")
        return
    print("add would send these windows in one request:")
    for window in sent:
        print(
            f"  page {window['page']} from {_both_clocks(window['start'])} "
            f"until {_both_clocks(window['end'])}."
        )
    print("They stay together because they go in the same send.")
    print("This send replaces the schedules already stored for this MAC.")
    if len(sent) > len(windows):
        print("The last row is page 1. It starts when the previous window ends.")
        print("That flip puts page 1 back on the glass. After it, the glass stays on page 1.")
    else:
        print("The last window is page 1. After it ends, the glass stays on page 1.")
    print("The hotel database is not changed. The label must already have those pages.")
    if not action["yes"]:
        print("Nothing was sent. Repeat the same command with YES at the end to send it.\n")
        return
    try:
        _send_add(core, company, store, mac, sent)
    except SolumAPIError as err:
        log_loki("ERROR", f"schedule-label POST: {err}", trace_id=trace_id)
        print(f"❌ Solum did not save the schedule: {err}\n")
        return
    print()

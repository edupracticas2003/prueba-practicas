# commands/list_solumonly.py
"""Consulta de solo lectura: etiquetas que Solum tiene y el hotel no.

La lista de Solum sale de GET common/labels (labelList). Las MAC del hotel
salen de dispositivos_etiquetas, activas e inactivas. Si la MAC está en
Solum y no hay fila en el hotel, entra en el listado.
"""
import csv
import html
import time
from urllib.parse import quote

from database import MySQLConnection
from tw_logger import log_loki
from services.solum_labels import SolumLabelService
from services.label_image_viewer import (
    format_clickable_url,
    image_dir,
    public_base_url,
    serve_http_root,
)

# El CLI registra el comando por el nombre del fichero: list-solumonly
description = "Lists labels Solum has that are not in the hotel database"

pref_db = "bd_feeltourist_"
_PAGE_SIZE = 500  # common/labels viene paginado
_MAX_PAGES = 40   # corto aquí por si Solum no manda una página vacía

_COLUMNS = (
    "DATABASE",
    "MAC",
    "TYPE",
    "GATEWAY",
    "BATTERY",
    "SIGNAL",
    "SOLUM STATUS",
    "LAST RESPONSE",
)
_WIDTHS = {
    "DATABASE": 25,
    "MAC": 20,
    "TYPE": 28,
    "GATEWAY": 20,
    "BATTERY": 8,
    "SIGNAL": 10,
    "SOLUM STATUS": 14,
    "LAST RESPONSE": 19,
}
_HEADER = (
    f"\n{'DATABASE':<25} | {'MAC':<20} | {'TYPE':<28} | {'GATEWAY':<20} | "
    f"{'BATTERY':<8} | {'SIGNAL':<10} | {'SOLUM STATUS':<14} | {'LAST RESPONSE':<19}"
)
_RULE = "-" * 165


def _usage(error="Missing database name."):
    print(f"\n❌ Error: {error}")
    print("💡 Usage: list-solumonly <database_name|*>")
    print("\n⚠️  CRITICAL ARGUMENT ORDER RULES:")
    print("   This command takes a single argument, in the same position as list-labels.")
    print("\n📝 ARGUMENT BREAKDOWN:")
    print("   1. <database_name|*>  (Required)")
    print("      • Suffix of your target database (e.g., 'madrid', 'riu_meloneras').")
    print("      • Use '*' to scan all databases (Warning: May cause high server load).")
    print("      • Wrap in quotes (e.g., '\"bd_twistic_demo\"') to bypass the prefix.")
    print("\n🎯 WHAT IT LISTS:")
    print("   • A label is listed when its MAC is in the Solum store (common/labels)")
    print("     and there is no row for that MAC in dispositivos_etiquetas.")
    print("   • Active and inactive rows both count as 'in the database'.")
    print("   • An inactive label is not listed. It is already in Twistic.")
    print("   • There is no LABEL NAME or ID: those columns live in the hotel table.")
    print("\n📋 SOLUM STATUS:")
    print("   • It is updateStatus from the store list, not list-labels STATUS AT.")
    print("   • PROCESSING stays PROCESSING. It is not turned into OFF.")
    print("\n🔒 READ ONLY:")
    print("   • Hotel data is queried with SELECT only. Nothing is inserted, updated or deleted.")
    print("   • Solum is called with GET common/labels only.")
    print("\n📋 TABLE:")
    print("   DATABASE | MAC | TYPE | GATEWAY | BATTERY | SIGNAL | SOLUM STATUS | LAST RESPONSE")
    print("   After the table: elapsed time, plus a report URL (HTML table and CSV download).")
    print("   The report page filters by last connection, from one date to another.")
    print("\n💡 EXAMPLES:")
    print("   ➔ tw-cli > list-solumonly riu_meloneras")
    print("   ➔ tw-cli > list-solumonly madrid")
    print("   ➔ tw-cli > list-solumonly *")
    print("   ➔ tw-cli > list-solumonly \"bd_twistic_demo\"\n")


def _schema_name(row):
    if isinstance(row, dict):
        return row.get("schema_name") or row.get("SCHEMA_NAME") or list(row.values())[0]
    return row[0]


def _resolve_databases(db: MySQLConnection, trace_id: str, input_arg):
    """Misma resolución que list-labels."""
    if input_arg == "*":
        log_loki("INFO", "list-solumonly: escaneando bases de datos", trace_id=trace_id)
        query_dbs = "SELECT schema_name FROM information_schema.schemata WHERE schema_name LIKE %s"
        res_dbs = db.ejecutar_consulta(query_dbs, (f"{pref_db}%",))
        if not res_dbs:
            return []
        names = []
        for row in res_dbs:
            name = _schema_name(row)
            if name and name not in names:
                names.append(name)
        names.sort()
        return names

    es_exacta = (input_arg.startswith("'") and input_arg.endswith("'")) or (
        input_arg.startswith('"') and input_arg.endswith('"')
    )
    if es_exacta:
        db_exacta = input_arg[1:-1].strip()
        log_loki("INFO", f"list-solumonly: búsqueda exacta {db_exacta}", trace_id=trace_id)
        return [db_exacta]

    return [f"{pref_db}{input_arg}"]


def _flat_mac(mac) -> str:
    # Solum manda la MAC plana (labelCode). En el hotel a veces lleva ":" o "-".
    return str(mac or "").replace(":", "").replace("-", "").replace(".", "").strip().upper()


def _clip(value, width: int) -> str:
    text = str(value or "N/A").strip() or "N/A"
    if len(text) <= width:
        return text
    if width <= 3:
        return text[:width]
    return text[: width - 3] + "..."


def _short_time(value) -> str:
    text = str(value or "").strip().replace("T", " ")
    if not text or text.upper() in ("NONE", "NULL", "N/A"):
        return "N/A"
    return text[:19]


def _format_elapsed(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f} s"
    minutes = int(seconds // 60)
    rest = seconds - (minutes * 60)
    return f"{minutes} min {rest:.1f} s"


def _text_field(value, default="N/A") -> str:
    if isinstance(value, list):
        parts = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(parts) if parts else default
    text = str(value or "").strip()
    if not text or text.upper() in ("NONE", "NULL"):
        return default
    return text


def _gateway_name(item: dict) -> str:
    gateway = item.get("gateway")
    if isinstance(gateway, dict):
        return _text_field(gateway.get("name") or gateway.get("macAddress") or gateway.get("mac"))
    return _text_field(gateway)


def _status_visual(update_status) -> tuple:
    """updateStatus de common/labels, tal cual. No es el STATUS AT de list-labels."""
    text = str(update_status or "").strip().upper()
    if text in ("SUCCESS", "OK", "ON"):
        return "🟢 SUCCESS", "SUCCESS"
    if "TIMEOUT" in text:
        return "🟡 TIMEOUT", "TIMEOUT"
    if text in ("ERROR", "FAIL", "FAILED"):
        return "🔴 FAILED", "FAILED"
    if text == "PROCESSING":
        return "🔵 PROCESSING", "PROCESSING"
    if not text or text in ("NONE", "NULL"):
        return "⚪ UNKNOWN", "UNKNOWN"
    return f"⚪ {text}", text


def _row_from_item(db_name: str, item: dict):
    # Campos de labelList: labelCode, type, gateway, battery, signal,
    # updateStatus (no es el STATUS AT de list-labels) y lastResponseTime.
    mac = _text_field(item.get("labelCode"), default="")
    flat = _flat_mac(mac)
    if not flat:
        return None
    status_visual, status_text = _status_visual(item.get("updateStatus"))
    return {
        "db_name": db_name,
        "mac": mac,
        "flat": flat,
        "type": _text_field(item.get("type")),
        "gateway": _gateway_name(item),
        "battery": _text_field(item.get("battery")),
        "signal": _text_field(item.get("signal")),
        "status_visual": status_visual,
        "status_text": status_text,
        "last_response": _short_time(item.get("lastResponseTime")),
        "online": item.get("networkStatus") is True,
    }


def _bulk_labels(service: SolumLabelService, company: str, store: str, trace_id: str):
    """
    Lista completa de la tienda. Devuelve (mapa mac → fila cruda, completa).
    Si la primera página falla, el mapa es None: no se puede saber qué falta.
    """
    found = {}
    for page in range(_MAX_PAGES):
        endpoint = (
            f"common/labels?company={quote(str(company).strip())}"
            f"&store={quote(str(store).strip())}&page={page}&size={_PAGE_SIZE}"
        )
        result = None
        last_err = None
        for _attempt in range(3):
            try:
                # El token y SOLUM_API_URL los pone SolumCoreClient. Aquí solo pido la lista.
                result = service.core.request("GET", endpoint, company=company)
                last_err = None
                break
            except Exception as err:
                last_err = err
                result = None
        if last_err is not None:
            log_loki("WARNING", f"list-solumonly bulk page {page} failed: {last_err}", trace_id=trace_id)
            # Primera página rota: no sé qué tiene Solum, así que no invento faltantes.
            return (None, False) if page == 0 else (found, False)
        if not isinstance(result, dict) or result.get("status") != "SUCCESS":
            return (None, False) if page == 0 else (found, False)
        raw = result.get("raw_data") or {}
        items = raw.get("labelList") if isinstance(raw, dict) else None
        if not isinstance(items, list):
            return (None, False) if page == 0 else (found, False)
        if not items:
            return found, True
        for item in items:
            if not isinstance(item, dict):
                continue
            flat = _flat_mac(item.get("labelCode"))
            if not flat or flat in found:
                continue
            found[flat] = item
        if len(items) < _PAGE_SIZE:
            return found, True  # página corta: ya no hay más
    return found, True


def _grouped(matches):
    online = [row for row in matches if row.get("online")]
    offline = [row for row in matches if not row.get("online")]
    return online, offline


def _print_row(row):
    pad_status = _WIDTHS["SOLUM STATUS"] - 1
    print(
        f"{_clip(row['db_name'], 25):<25} | {_clip(row['mac'], 20):<20} | "
        f"{_clip(row['type'], 28):<28} | {_clip(row['gateway'], 20):<20} | "
        f"{_clip(row['battery'], 8):<8} | {_clip(row['signal'], 10):<10} | "
        f"{row['status_visual']:<{pad_status}} | {_clip(row['last_response'], 19):<19}"
    )


def _print_table(matches):
    online, offline = _grouped(matches)
    print(_HEADER)
    print(_RULE)
    for title, group in (("EN RED", online), ("SIN RED", offline)):
        if not group:
            continue
        print(f" {title} ({len(group)})")
        for row in group:
            _print_row(row)
    print(_RULE)
    print(f"📊 Total labels found: {len(matches)} ({len(online)} en red, {len(offline)} sin red)\n")


def _report_rows(matches):
    rows = []
    for row in matches:
        rows.append([
            row.get("db_name") or "",
            row.get("mac") or "",
            row.get("type") or "",
            row.get("gateway") or "",
            row.get("battery") or "",
            row.get("signal") or "",
            row.get("status_text") or "",
            row.get("last_response") or "",
        ])
    return rows


_DATE_FILTER_SCRIPT = """
<script>
(function () {
  var fromEl = document.getElementById("from-date");
  var toEl = document.getElementById("to-date");
  var emptyEl = document.getElementById("include-empty");
  var countEl = document.getElementById("visible-count");
  var rows = Array.prototype.slice.call(document.querySelectorAll("tbody tr[data-last]"));

  function parseStamp(text) {
    var match = /^(\\d{4}-\\d{2}-\\d{2})[ T](\\d{2}:\\d{2}:\\d{2})/.exec(String(text || "").trim());
    if (!match) return null;
    return new Date(match[1] + "T" + match[2]);
  }
  function dayStart(value) {
    return value ? new Date(value + "T00:00:00") : null;
  }
  function dayEnd(value) {
    return value ? new Date(value + "T23:59:59") : null;
  }
  function apply() {
    var from = dayStart(fromEl.value);
    var to = dayEnd(toEl.value);
    var includeEmpty = emptyEl.checked;
    var visible = 0;
    rows.forEach(function (row) {
      var stamp = parseStamp(row.getAttribute("data-last"));
      var show = true;
      if (!stamp) {
        show = includeEmpty || (!from && !to);
      } else {
        if (from && stamp < from) show = false;
        if (to && stamp > to) show = false;
      }
      row.hidden = !show;
      if (show) {
        visible += 1;
        row.classList.toggle("band", visible % 2 === 0);
      }
    });
    countEl.textContent = visible + " de " + rows.length + " etiquetas visibles";
    Array.prototype.forEach.call(document.querySelectorAll("tbody tr.group"), function (group) {
      var sib = group.nextElementSibling;
      var any = false;
      while (sib && !sib.classList.contains("group")) {
        if (sib.hasAttribute("data-last") && !sib.hidden) any = true;
        sib = sib.nextElementSibling;
      }
      group.hidden = !any;
    });
  }
  function csvCell(value) {
    return '"' + String(value).replace(/"/g, '""') + '"';
  }
  fromEl.addEventListener("change", apply);
  toEl.addEventListener("change", apply);
  emptyEl.addEventListener("change", apply);
  document.getElementById("clear-filter").addEventListener("click", function () {
    fromEl.value = "";
    toEl.value = "";
    emptyEl.checked = true;
    apply();
  });
  document.getElementById("download-visible").addEventListener("click", function () {
    var header = Array.prototype.map.call(document.querySelectorAll("thead th"), function (th) {
      return th.textContent;
    });
    var lines = [header];
    rows.forEach(function (row) {
      if (row.hidden) return;
      lines.push(Array.prototype.map.call(row.cells, function (cell) { return cell.textContent; }));
    });
    var csv = lines.map(function (line) { return line.map(csvCell).join(","); }).join("\\r\\n");
    var blob = new Blob(["\\uFEFF" + csv], { type: "text/csv;charset=utf-8" });
    var link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = "filtrado-ultima-conexion.csv";
    link.click();
    URL.revokeObjectURL(link.href);
  });
  apply();
})();
</script>
"""


def _write_report(matches, elapsed_text: str, database_label: str):
    """HTML con la tabla y CSV descargable, servidos en el mismo puerto que show-label."""
    root = image_dir()
    root.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    csv_name = f"solumonly-{stamp}.csv"
    html_name = f"solumonly-{stamp}.html"
    online, offline = _grouped(matches)
    csv_path = root / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(_COLUMNS)
        for title, group in (("EN RED", online), ("SIN RED", offline)):
            if not group:
                continue
            writer.writerow([title] + [""] * (len(_COLUMNS) - 1))
            writer.writerows(_report_rows(group))

    body_rows = []
    span = len(_COLUMNS)
    for title, group in (("EN RED", online), ("SIN RED", offline)):
        if not group:
            continue
        body_rows.append(f'<tr class="group"><td colspan="{span}">{title} ({len(group)})</td></tr>')
        for values in _report_rows(group):
            cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in values)
            last = html.escape(str(values[-1] if values else ""), quote=True)
            body_rows.append(f'<tr data-last="{last}">{cells}</tr>')
    headers = "".join(f"<th>{html.escape(name)}</th>" for name in _COLUMNS)
    empty = f'<tr><td colspan="{len(_COLUMNS)}">Ninguna etiqueta de Solum falta en la base.</td></tr>'
    page = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Etiquetas solo en Solum</title>
  <style>
    body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #f4f6f8; color: #1a2332; }}
    header {{ padding: 1.25rem 1.5rem 0.5rem; }}
    h1 {{ margin: 0 0 0.35rem; font-size: 1.4rem; }}
    p {{ margin: 0.2rem 0; color: #5b6775; }}
    .actions {{
      display: flex; flex-wrap: wrap; gap: 0.7rem 1rem; align-items: center;
      padding: 0.8rem 1.5rem 1rem;
    }}
    label.filter {{ display: inline-flex; gap: 0.35rem; align-items: center; font-weight: 600; }}
    input[type="date"] {{ font: inherit; padding: 0.35rem 0.4rem; }}
    button.btn, a.btn {{
      display: inline-block; background: #0b6e4f; color: #fff; text-decoration: none;
      padding: 0.65rem 1rem; border-radius: 8px; font-weight: 600; border: 0;
      font: inherit; cursor: pointer;
    }}
    a.btn.secondary {{ background: #31556f; }}
    #visible-count {{ margin: 0; }}
    .wrap {{ overflow-x: auto; padding: 0 1.5rem 2rem; }}
    table {{ border-collapse: collapse; background: #fff; min-width: 100%; }}
    th, td {{ border: 1px solid #d7dee7; padding: 0.45rem 0.6rem; text-align: left; white-space: nowrap; }}
    th {{ background: #e8eef5; }}
    tr.group td {{ background: #d9e6d8; font-weight: 700; }}
    tr.band td {{ background: #f8fafc; }}
  </style>
</head>
<body>
  <header>
    <h1>Etiquetas que Solum tiene y el hotel no</h1>
    <p>Consulta: {html.escape(database_label)} · {len(matches)} etiquetas · {html.escape(elapsed_text)}</p>
  </header>
  <div class="actions">
    <label class="filter">Última conexión desde <input type="date" id="from-date"></label>
    <label class="filter">hasta <input type="date" id="to-date"></label>
    <label class="filter"><input type="checkbox" id="include-empty" checked> Incluir sin fecha</label>
    <button type="button" class="btn secondary" id="clear-filter">Quitar filtro</button>
    <button type="button" class="btn" id="download-visible">Descargar CSV visible</button>
    <a class="btn secondary" href="{html.escape(csv_name)}" download>Descargar CSV completo</a>
    <p id="visible-count"></p>
  </div>
  <div class="wrap">
    <table>
      <thead><tr>{headers}</tr></thead>
      <tbody>
        {''.join(body_rows) if body_rows else empty}
      </tbody>
    </table>
  </div>
  {_DATE_FILTER_SCRIPT}
</body>
</html>
"""
    html_path = root / html_name
    html_path.write_text(page, encoding="utf-8")
    latest_html = root / "solumonly-latest.html"
    latest_csv = root / "solumonly-latest.csv"
    latest_html.write_text(page, encoding="utf-8")
    latest_csv.write_bytes(csv_path.read_bytes())
    return html_path, csv_path, latest_html, latest_csv


def _publish_report(matches, elapsed_text: str, database_label: str, trace_id: str):
    try:
        _html_path, csv_path, latest_html, _latest_csv = _write_report(matches, elapsed_text, database_label)
        port = serve_http_root(image_dir())
        base = public_base_url(port)
        report_url = f"{base}/{latest_html.name}"
        csv_url = f"{base}/{csv_path.name}"
        print(f"🔗 REPORT LINK:      {format_clickable_url(report_url, 'Open report table')}")
        print(f"📄 CSV LINK:         {format_clickable_url(csv_url, 'Download CSV')}")
        print()
    except Exception as err:
        log_loki("ERROR", f"list-solumonly report failed: {err}", trace_id=trace_id)
        print(f"⚠️  Could not publish the report URL: {err}\n")


def _print_notes(notes):
    for note in notes:
        print(f"⚠️  {note}")


def _print_result(matches, notes, started, database_label, trace_id, checked):
    if not matches:
        print("\n⚠️  No labels found matching the criteria.")
    else:
        _print_table(matches)
    if notes:
        _print_notes(notes)
        print()
    # Un nombre de hotel mal escrito no llega a compararse. Sin consulta, no hay informe.
    if not checked:
        return
    elapsed_text = _format_elapsed(time.perf_counter() - started)
    print(f"⏱️  Completed in {elapsed_text}")
    _publish_report(matches, elapsed_text, database_label, trace_id)


def _hotel_config(db: MySQLConnection, target_db: str):
    # Company y store no están en la base del hotel. Salen de SAT:
    # labels_user = company de Solum, labels_password = store.
    query_cfg = (
        "SELECT labels_user, labels_password FROM bd_twistic_sat.clients_centers "
        "WHERE db_name = %s LIMIT 1"
    )
    res_cfg = db.ejecutar_consulta(query_cfg, (target_db,))
    if not res_cfg:
        return "", ""
    row_cfg = res_cfg[0] if isinstance(res_cfg, list) else res_cfg
    company = str(row_cfg.get("labels_user", "")).strip()
    store = str(row_cfg.get("labels_password", "")).strip()
    return company, store


def _known_macs(db: MySQLConnection, target_db: str):
    # Sin filtrar activo: una fila inactiva también es "ya está en Twistic".
    query = f"SELECT mac FROM `{target_db}`.dispositivos_etiquetas"
    rows = db.ejecutar_consulta(query) or []
    known = set()
    for row in rows:
        flat = _flat_mac(row.get("mac") if isinstance(row, dict) else row[0])
        if flat:
            known.add(flat)
    return known


def execute(db: MySQLConnection, trace_id: str, args: list):
    """Lista etiquetas de la tienda Solum que no están en dispositivos_etiquetas. Solo SELECT."""
    if not args:
        _usage()
        return
    if len(args) != 1:
        _usage("list-solumonly accepts only <database_name|*>.")
        return

    input_arg = args[0]
    try:
        databases_to_scan = _resolve_databases(db, trace_id, input_arg)
    except Exception as err:
        log_loki("ERROR", f"list-solumonly no pudo listar bases de datos: {err}", trace_id=trace_id)
        print(f"\n❌ Error executing command: {err}\n")
        return

    if not databases_to_scan:
        print(f"\n⚠️  No databases found with prefix '{pref_db}'.")
        return

    started = time.perf_counter()
    matches = []
    notes = []
    checked = 0
    label_service = None

    try:
        for target_db in databases_to_scan:
            visible = target_db.replace(pref_db, "") if target_db.startswith(pref_db) else target_db
            log_loki("INFO", f"Ejecutando list-solumonly en la base de datos: {target_db}", trace_id=trace_id)
            if not target_db or "`" in target_db:
                notes.append(f"{visible}: database name is not valid. Skipped.")
                continue

            try:
                company_db, store_db = _hotel_config(db, target_db)
            except Exception as cfg_err:
                log_loki("WARNING", f"Error leyendo configuración en {target_db}: {cfg_err}", trace_id=trace_id)
                notes.append(f"{visible}: could not read Solum config. Skipped.")
                continue

            if not company_db or not store_db:
                notes.append(f"{visible}: no Solum company/store. Skipped.")
                continue

            if label_service is None:
                label_service = SolumLabelService(trace_id=trace_id)

            bulk, complete = _bulk_labels(label_service, company_db, store_db, trace_id)
            if bulk is None:
                notes.append(f"{visible}: Solum list failed. Skipped.")
                continue

            try:
                known = _known_macs(db, target_db)
            except Exception as db_err:
                log_loki("WARNING", f"Error leyendo {target_db}: {db_err}", trace_id=trace_id)
                notes.append(f"{visible}: could not read the hotel table. Skipped.")
                continue

            if not complete:
                notes.append(f"{visible}: Solum list is incomplete. Some labels may be missing from this table.")

            checked += 1
            # Cruce: MAC de Solum que no aparece en dispositivos_etiquetas.
            for flat, item in bulk.items():
                if flat in known:
                    continue
                row = _row_from_item(visible, item)
                if row is None:
                    continue
                matches.append(row)

        matches.sort(key=lambda item: (not item.get("online"), str(item["db_name"]).lower(), str(item["mac"])))
        _print_result(matches, notes, started, input_arg, trace_id, checked)

    except Exception as err:
        log_loki("ERROR", f"list-solumonly error: {err}", trace_id=trace_id)
        print(f"\n❌ Error executing command: {err}\n")

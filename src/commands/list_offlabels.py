# commands/list_offlabels.py
"""Consulta de solo lectura: etiquetas ON en Twistic y OFF o TIMEOUT en el hotel."""
import csv
import html
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

from database import MySQLConnection
from tw_logger import log_loki
from services.solum_core import is_solum_timeout
from services.solum_labels import SolumLabelService, combine_status_at
from services.label_image_viewer import (
    format_clickable_url,
    image_dir,
    public_base_url,
    serve_http_root,
)

# El CLI registra el comando por el nombre del fichero: list-offlabels
description = "Lists labels ON in Twistic (STATUS TW) but OFF or TIMEOUT at the hotel (STATUS AT)"

pref_db = "bd_feeltourist_"
_PAGE_SIZE = 500
_MAX_PAGES = 40
_TYPE_WORKERS = 8

# Misma cabecera y ancho que list-labels cuando muestra STATUS AT.
_HEADER = (
    f"\n{'DATABASE':<25} | {'ID':<5} | {'LABEL NAME':<25} | {'MAC':<20} | "
    f"{'STATUS TW':<9} | {'STATUS AT':<12} | {'TOTAL PAGE':<11} | {'NFC':<5} | "
    f"{'RESPONSE MESSAGE':<17} | {'LAST CONNECTION':<19}"
)
_RULE = "-" * 180
_COLUMNS = (
    "DATABASE",
    "ID",
    "LABEL NAME",
    "MAC",
    "STATUS TW",
    "STATUS AT",
    "TOTAL PAGE",
    "NFC",
    "RESPONSE MESSAGE",
    "LAST CONNECTION",
)


def _usage(error="Missing database name."):
    print(f"\n❌ Error: {error}")
    print("💡 Usage: list-offlabels <database_name|*>")
    print("\n⚠️  CRITICAL ARGUMENT ORDER RULES:")
    print("   This command takes a single argument, in the same position as list-labels.")
    print("   The status filter is fixed: you do not pass active/inactive or yes/no.")
    print("\n📝 ARGUMENT BREAKDOWN:")
    print("   1. <database_name|*>  (Required)")
    print("      • Suffix of your target database (e.g., 'madrid', 'riu_meloneras').")
    print("      • Use '*' to scan all databases (Warning: May cause high server load).")
    print("      • Wrap in quotes (e.g., '\"bd_twistic_demo\"') to bypass the prefix.")
    print("\n🎯 FIXED FILTER:")
    print("   • STATUS TW = ON   → dispositivos_etiquetas.activo = 1 (Twistic).")
    print("   • STATUS AT = OFF or TIMEOUT → same source as list-labels:")
    print("     common/labels/detail, currentImage.state.")
    print("     PROCESSING is OFF. TIMEOUT is only the image state TIMEOUT.")
    print("\n⚡ SPEED:")
    print("   • common/labels lists the store and skips labels already SUCCESS.")
    print("   • labels/detail is called only for the rest, in parallel.")
    print("   • No extra API key. Same SOLUM_USER / SOLUM_PASSWORD already in the env.")
    print("\n🔒 READ ONLY:")
    print("   • Hotel data is queried with SELECT only. Nothing is inserted, updated or deleted.")
    print("\n📋 TABLE (same columns as list-labels):")
    print("   DATABASE | ID | LABEL NAME | MAC | STATUS TW | STATUS AT | TOTAL PAGE | NFC | RESPONSE MESSAGE | LAST CONNECTION")
    print("   After the table: elapsed time, plus a report URL (HTML table and CSV download).")
    print("   The report page filters by last connection, from one date to another.")
    print("\n💡 EXAMPLES:")
    print("   ➔ tw-cli > list-offlabels riu_meloneras")
    print("   ➔ tw-cli > list-offlabels madrid")
    print("   ➔ tw-cli > list-offlabels *")
    print("   ➔ tw-cli > list-offlabels \"bd_twistic_demo\"\n")


def _schema_name(row):
    if isinstance(row, dict):
        return row.get("schema_name") or row.get("SCHEMA_NAME") or list(row.values())[0]
    return row[0]


def _resolve_databases(db: MySQLConnection, trace_id: str, input_arg):
    """Misma resolución que list-labels."""
    if input_arg == "*":
        log_loki("INFO", "list-offlabels: escaneando bases de datos", trace_id=trace_id)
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
        log_loki("INFO", f"list-offlabels: búsqueda exacta {db_exacta}", trace_id=trace_id)
        return [db_exacta]

    return [f"{pref_db}{input_arg}"]


def _flat_mac(mac) -> str:
    return str(mac or "").replace(":", "").replace("-", "").strip().upper()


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


def _status_from_update(update_status) -> str:
    """
    updateStatus de common/labels. Solo sirve para saltar las que ya están SUCCESS.
    No es el STATUS AT de la tabla: ese sale de labels/detail, igual que list-labels.
    updateStatus TIMEOUT suele ser currentImage.state PROCESSING, y list-labels lo pinta OFF.
    """
    text = str(update_status or "").strip().upper()
    if text in ("SUCCESS", "OK", "ON"):
        return "ON"
    if "TIMEOUT" in text:
        return "TIMEOUT"
    if text in ("ERROR", "FAIL", "FAILED"):
        return "ERROR"
    if not text or text in ("NONE", "NULL"):
        return "UNKNOWN"
    return "OFF"


def _status_at_visual(status_at_text: str) -> str:
    if str(status_at_text).strip().upper() == "TIMEOUT":
        return f"🟡 {status_at_text}"
    return f"🔴 {status_at_text}"


def _type_columns(type_res: dict):
    total_page_visual = "N/A"
    nfc_visual = "N/A"
    resp_visual = "N/A"
    if not type_res:
        return total_page_visual, nfc_visual, resp_visual
    if type_res.get("status") == "SUCCESS":
        total_page_visual = str(type_res.get("totalPage") if type_res.get("totalPage") not in (None, "") else "N/A")[:11]
        nfc_visual = str(type_res.get("nfc") if type_res.get("nfc") not in (None, "") else "N/A")[:5]
        resp_visual = str(type_res.get("responseMessage") if type_res.get("responseMessage") not in (None, "") else "N/A")[:17]
    elif type_res.get("status") == "NOT_FOUND":
        total_page_visual = nfc_visual = resp_visual = "NOT REG"
    elif type_res.get("status"):
        fail_txt = "ERROR" if type_res.get("status") != "EMPTY" else "EMPTY"
        total_page_visual = nfc_visual = resp_visual = fail_txt
    return total_page_visual, nfc_visual, resp_visual


def _bulk_status_map(service: SolumLabelService, company: str, store: str, trace_id: str):
    """
    Lista de la tienda (common/labels). Devuelve (mapa, completa).
    Si una página falla tras reintentos, completa=False para no perder etiquetas.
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
                result = service.core.request("GET", endpoint, company=company)
                last_err = None
                break
            except Exception as err:
                last_err = err
                result = None
        if last_err is not None:
            log_loki("WARNING", f"list-offlabels bulk page {page} failed: {last_err}", trace_id=trace_id)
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
            mac = _flat_mac(item.get("labelCode"))
            if not mac:
                continue
            found[mac] = _status_from_update(item.get("updateStatus"))
        if len(items) < _PAGE_SIZE:
            return found, True
    return found, True


def _detail_status(service: SolumLabelService, mac: str, company: str, store: str):
    api_res = service.get_details(label_mac=mac, company=company, store=store)
    status_at = combine_status_at(api_res)
    last_connection = "N/A"
    if api_res.get("status") == "SUCCESS":
        last_connection = _short_time(api_res.get("last_connection"))
    return status_at, last_connection


def _detail_many(service: SolumLabelService, rows: list, trace_id: str):
    """labels/detail en paralelo. El estado y la fecha son los de list-labels."""
    if not rows:
        return [], 0

    def one(row):
        try:
            status_at, last_connection = _detail_status(
                service, row["mac"], row["solum_company"], row["solum_store"]
            )
            return row, status_at, last_connection, None
        except Exception as err:
            return row, None, None, err

    workers = min(_TYPE_WORKERS, len(rows))
    kept = []
    failed = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for row, status_at, last_connection, err in pool.map(one, rows):
            if err is not None:
                log_loki("WARNING", f"list-offlabels Solum {row.get('mac')}: {err}", trace_id=trace_id)
                failed += 1
                continue
            if str(status_at).strip().upper() not in ("OFF", "TIMEOUT"):
                continue
            kept.append((row, status_at, last_connection))
    return kept, failed


def _load_type_infos(service: SolumLabelService, rows: list, trace_id: str):
    """type/info solo de las etiquetas que van a salir en la tabla."""
    if not rows:
        return {}

    def one(row):
        mac = row["mac"]
        try:
            info = service.get_type_info(
                label_mac=mac,
                company=row["solum_company"],
                store=row["solum_store"],
            ) or {}
        except Exception as err:
            log_loki("ERROR", f"type/info failed for {mac}: {err}", trace_id=trace_id)
            info = {"status": "TIMEOUT" if is_solum_timeout(err) else "API_ERROR"}
        return _flat_mac(mac), info

    workers = min(_TYPE_WORKERS, len(rows))
    infos = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for mac, info in pool.map(one, rows):
            infos[mac] = info
    return infos


def _print_table(matches):
    print(_HEADER)
    print(_RULE)

    pad_tw = 9 - 1
    pad_at = 12 - 1
    status_tw_visual = "🟢 ON"

    for row in matches:
        str_db = str(row.get("db_name") or "")
        str_name = str(row.get("etiqueta") or "N/A")
        str_mac = str(row.get("mac") or "N/A")
        db_visual = str_db[:22] + "..." if len(str_db) > 25 else str_db
        name_visual = str_name[:22] + "..." if len(str_name) > 25 else str_name
        mac_visual = str_mac[:17] + "..." if len(str_mac) > 20 else str_mac
        extra = row["status"]

        print(
            f"{db_visual:<25} | {row['id']:<5} | {name_visual:<25} | {mac_visual:<20} | "
            f"{status_tw_visual:<{pad_tw}} | {extra['status_at_visual']:<{pad_at}} | "
            f"{extra['total_page_visual']:<11} | {extra['nfc_visual']:<5} | "
            f"{extra['resp_visual']:<17} | {extra['date_visual']:<19}"
        )

    print(_RULE)
    print(f"📊 Total labels found: {len(matches)}\n")


def _report_rows(matches):
    rows = []
    for row in matches:
        extra = row["status"]
        rows.append([
            row.get("db_name") or "",
            row.get("id"),
            row.get("etiqueta") or "",
            row.get("mac") or "",
            "ON",
            extra.get("status_at_text") or "",
            extra.get("total_page_visual") or "",
            extra.get("nfc_visual") or "",
            extra.get("resp_visual") or "",
            extra.get("date_visual") or "",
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
    csv_name = f"offlabels-{stamp}.csv"
    html_name = f"offlabels-{stamp}.html"
    rows = _report_rows(matches)
    csv_path = root / csv_name
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(_COLUMNS)
        writer.writerows(rows)

    body_rows = []
    for values in rows:
        cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in values)
        last = html.escape(str(values[-1] if values else ""), quote=True)
        body_rows.append(f'<tr data-last="{last}">{cells}</tr>')
    headers = "".join(f"<th>{html.escape(name)}</th>" for name in _COLUMNS)
    page = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Etiquetas OFF / TIMEOUT</title>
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
    tr.band td {{ background: #f8fafc; }}
  </style>
</head>
<body>
  <header>
    <h1>Etiquetas ON en Twistic y OFF o TIMEOUT en el hotel</h1>
    <p>Consulta: {html.escape(database_label)} · {len(rows)} etiquetas · {html.escape(elapsed_text)}</p>
    <p>Solo lectura. Sirve para revisar e informar. El CSV se abre en Excel.</p>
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
        {''.join(body_rows) if body_rows else '<tr><td colspan="10">Ninguna etiqueta con ese filtro.</td></tr>'}
      </tbody>
    </table>
  </div>
  {_DATE_FILTER_SCRIPT}
</body>
</html>
"""
    html_path = root / html_name
    html_path.write_text(page, encoding="utf-8")
    latest_html = root / "offlabels-latest.html"
    latest_csv = root / "offlabels-latest.csv"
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
        log_loki("ERROR", f"list-offlabels report failed: {err}", trace_id=trace_id)
        print(f"⚠️  Could not publish the report URL: {err}\n")


def _print_result(matches, skipped, started, database_label, trace_id, checked, notes):
    if not matches:
        print("\n⚠️  No labels found matching the criteria.")
    else:
        _print_table(matches)
    if skipped:
        print(f"⚠️  {skipped} active label(s) could not be checked (missing Solum config).")
    for note in notes:
        print(f"⚠️  {note}")
    if notes or skipped:
        print()
    # Un nombre de hotel mal escrito no llega a compararse. Sin consulta, no hay informe.
    if not checked:
        return
    elapsed_text = _format_elapsed(time.perf_counter() - started)
    print(f"⏱️  Completed in {elapsed_text}")
    _publish_report(matches, elapsed_text, database_label, trace_id)


def execute(db: MySQLConnection, trace_id: str, args: list):
    """Lista etiquetas ON en Twistic y OFF o TIMEOUT en el hotel. Solo SELECT."""
    if not args:
        _usage()
        return
    if len(args) != 1:
        _usage("list-offlabels accepts only <database_name|*>.")
        return

    input_arg = args[0]
    try:
        databases_to_scan = _resolve_databases(db, trace_id, input_arg)
    except Exception as err:
        log_loki("ERROR", f"list-offlabels no pudo listar bases de datos: {err}", trace_id=trace_id)
        print(f"\n❌ Error executing command: {err}\n")
        return

    if not databases_to_scan:
        print(f"\n⚠️  No databases found with prefix '{pref_db}'.")
        return

    started = time.perf_counter()
    matches = []
    skipped = 0
    checked = 0
    notes = []
    label_service = None
    pending_detail = []

    try:
        for target_db in databases_to_scan:
            log_loki("INFO", f"Ejecutando list-offlabels en la base de datos: {target_db}", trace_id=trace_id)
            company_db = ""
            store_db = ""
            try:
                query_cfg = (
                    "SELECT labels_user, labels_password FROM bd_twistic_sat.clients_centers "
                    "WHERE db_name = %s LIMIT 1"
                )
                res_cfg = db.ejecutar_consulta(query_cfg, (target_db,))
                if res_cfg:
                    row_cfg = res_cfg[0] if isinstance(res_cfg, list) else res_cfg
                    company_db = str(row_cfg.get("labels_user", "")).strip()
                    store_db = str(row_cfg.get("labels_password", "")).strip()
            except Exception as cfg_err:
                log_loki("WARNING", f"Error leyendo configuración en {target_db}: {cfg_err}", trace_id=trace_id)

            query = (
                f"SELECT id, etiqueta, mac, activo FROM `{target_db}`.dispositivos_etiquetas "
                "WHERE activo = %s"
            )
            try:
                resultados = db.ejecutar_consulta(query, (1,)) or []
            except Exception as db_err:
                log_loki("WARNING", f"Error leyendo {target_db}: {db_err}", trace_id=trace_id)
                visible = target_db[len(pref_db):] if target_db.startswith(pref_db) else target_db
                notes.append(f"{visible}: could not read the hotel table. Skipped.")
                continue

            if not resultados:
                checked += 1
                continue

            db_limpia = target_db.replace(pref_db, "")
            if not company_db or not store_db:
                skipped += len(resultados)
                continue

            if label_service is None:
                label_service = SolumLabelService(trace_id=trace_id)

            checked += 1
            bulk, complete = _bulk_status_map(label_service, company_db, store_db, trace_id)
            for row in resultados:
                mac = str(row.get("mac") or "").strip()
                flat = _flat_mac(mac)
                if not flat:
                    skipped += 1
                    continue
                # Lista completa y updateStatus SUCCESS: list-labels también las ve ON.
                if bulk is not None and complete and bulk.get(flat) == "ON":
                    continue
                # No está en la lista de la tienda: labels/detail tampoco la daría como OFF/TIMEOUT.
                if bulk is not None and complete and flat not in bulk:
                    continue
                pending_detail.append({
                    "db_name": db_limpia,
                    "id": row.get("id"),
                    "etiqueta": row.get("etiqueta") or "",
                    "mac": mac,
                    "solum_company": company_db,
                    "solum_store": store_db,
                })

        detailed, detail_failed = _detail_many(label_service, pending_detail, trace_id) if label_service else ([], 0)
        skipped += detail_failed
        for row, status_at, last_connection in detailed:
            row["status_at"] = status_at
            row["last_connection"] = last_connection
            matches.append(row)

        type_infos = _load_type_infos(label_service, matches, trace_id) if label_service else {}
        for item in matches:
            total_page, nfc, response = _type_columns(type_infos.get(_flat_mac(item["mac"])) or {})
            item["status"] = {
                "status_at_text": item["status_at"],
                "status_at_visual": _status_at_visual(item["status_at"]),
                "total_page_visual": total_page,
                "nfc_visual": nfc,
                "resp_visual": response,
                "date_visual": item["last_connection"],
            }

        matches.sort(key=lambda item: (str(item["db_name"]).lower(), str(item["etiqueta"]).lower(), str(item["mac"])))
        _print_result(matches, skipped, started, input_arg, trace_id, checked, notes)

    except Exception as err:
        log_loki("ERROR", f"list-offlabels error: {err}", trace_id=trace_id)
        print(f"\n❌ Error executing command: {err}\n")

# Graph Report - tw-app-com-labels  (2026-11-09)

## Corpus Check
- 40 files · ~54,369 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 62 file(s) not represented in the graph (top: .csv 52, (none) 8, .example 1)

## Summary
- 3255 nodes · 11869 edges · 85 communities (59 shown, 26 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 246 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c1204a9b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Meloneras Solum MAC list
- Latest offlabels report
- Offlabels snapshot 235052
- Offlabels snapshot 234311
- Offlabels snapshot 102932
- Offlabels snapshot 103458
- Offlabels snapshot 104047
- Offlabels snapshot 105620
- Offlabels snapshot 112149
- Vistamar offlabels 102133
- Vistamar offlabels 102749
- Unnamed Solum MAC rows
- Early offlabels reports
- Meloneras Solum-only query
- Label image viewer
- SolumLabelService
- Demo solumonly 080457
- Demo solumonly 092713
- Demo solumonly 104629
- Latest solumonly report
- Changelog and label viewer
- API trace log middleware
- Solumonly snapshot 230939
- Solumonly snapshot 232225
- log_loki
- Offlabels columns 102133
- Offlabels columns 102749
- solum_core.py
- Weak-signal Solum labels
- Solum antenna service
- Solumonly snapshot 092014
- schedule_label.py
- Offlabels snapshot 235016
- list_offlabels.py
- Timeout labels 102133
- Timeout labels 102749
- Solumonly snapshot 232106
- Offlabels snapshot 104124
- Labels status router
- Status AT combination tests
- Salsa rosa current face
- Solum-only command tests
- List labels command tests
- Offlabels command tests
- Solum trace id extraction
- Docker compose service
- Salsa rosa previous face
- Previous X3 place setting
- labels.py
- Current X8 place setting
- Previous banana shake label
- Current X47 place setting
- Current X3 place setting
- Previous X8 place setting
- Current banana shake label
- ScheduleLabelCommandTests
- Solum-only criterion
- Previous X99 place setting
- Solum status field
- Previous X47 place setting
- Changelog shell tests
- Current X99 place setting
- Changelog date validator
- Duplicate P21 rows 102133
- Duplicate S3 rows 102133
- Duplicate M1 rows 102133
- Duplicate M8 rows 102133
- Duplicate M9 rows 102133
- Duplicate M13 rows 102133
- Duplicate M15 rows 102133
- Duplicate V9 rows 102133
- Duplicate P21 rows 102749
- Duplicate S3 rows 102749
- Duplicate M1 rows 102749
- Duplicate M8 rows 102749
- Duplicate M9 rows 102749
- Duplicate M13 rows 102749
- Duplicate M15 rows 102749
- Duplicate V9 rows 102749
- trace_log.py
- FakeDB
- .resolve_display_image
- LabelImageViewerUnitTests

## God Nodes (most connected - your core abstractions)
1. `solumonly-20261025-231424.html — Etiquetas solo en Solum` - 493 edges
2. `riu_meloneras` - 481 edges
3. `NEWTON_GRAPHIC_4_2_RED_NFC` - 481 edges
4. `TIMEOUT` - 415 edges
5. `GOOD` - 366 edges
6. `D02544FFFE1F3296` - 365 edges
7. `Informe offlabels 2026-10-22 10:21: · riu_vistamar · 171 etiquetas · 18.2 s` - 199 edges
8. `Informe offlabels 2026-10-22 10:27: · riu_vistamar · 171 etiquetas · 17.0 s` - 199 edges
9. `STATUS TW = ON` - 173 edges
10. `STATUS TW = ON` - 173 edges

## Surprising Connections (you probably didn't know these)
- `ListOffLabelsCommandTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_list_offlabels.py → src/services/solum_core.py
- `ListSolumOnlyCommandTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_list_solumonly.py → src/services/solum_core.py
- `ScheduleLabelCommandTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_schedule_label.py → src/services/solum_core.py
- `SolumLabelServiceTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_solum_labels.py → src/services/solum_core.py
- `SolumCoreTraceLogTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_solum_trace_id.py → src/services/solum_core.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Lecturas CLI ven commits nuevos** — changelog_eti_15, changelog_list_labels, changelog_list_antennas, changelog_repeatable_read, changelog_autocommit [EXTRACTED 1.00]
- **Política de STATUS AT y LAST CONNECTION** — changelog_status_at, changelog_labels_detail, changelog_solum_type_info, changelog_current_image_state, changelog_last_connection, changelog_status_update_time, changelog_process_update_time [EXTRACTED 1.00]
- **Place setting** — com_labels_images_06bf7252b694_previous_fork, com_labels_images_06bf7252b694_previous_plate, com_labels_images_06bf7252b694_previous_knife [EXTRACTED 1.00]
- **Cubierto formado por tenedor, plato y cuchillo** — com_labels_images_06c17143b69e_current_fork, com_labels_images_06c17143b69e_current_plate, com_labels_images_06c17143b69e_current_knife [EXTRACTED 1.00]
- **Visible content of previous label screen** — com_labels_images_06c17143b69e_previous_screen, com_labels_images_06c17143b69e_previous_place_setting_icon, com_labels_images_06c17143b69e_previous_x47 [EXTRACTED 1.00]
- **Footer pictogram row** — com_labels_images_06c35532b69c_current_star_pictogram, com_labels_images_06c35532b69c_current_grain_pictogram, com_labels_images_06c35532b69c_current_fish_pictogram [EXTRACTED 1.00]
- **Product name block** — com_labels_images_06c35532b69c_current_salsa_rosa, com_labels_images_06c35532b69c_current_cocktailsauce, com_labels_images_06c35532b69c_current_cocktail_sauce [EXTRACTED 1.00]
- **Bottom pictogram row** — com_labels_images_06c35532b69c_previous_seed_pictogram, com_labels_images_06c35532b69c_previous_wheat_pictogram, com_labels_images_06c35532b69c_previous_fish_pictogram [EXTRACTED 1.00]
- **Stacked salsa rosa product title** — com_labels_images_06c35532b69c_previous_salsa_rosa, com_labels_images_06c35532b69c_previous_cocktailsauce, com_labels_images_06c35532b69c_previous_cocktail_sauce [EXTRACTED 1.00]
- **Fork, plate, and knife form one place setting** — com_labels_images_0b079d04b698_current_fork, com_labels_images_0b079d04b698_current_plate, com_labels_images_0b079d04b698_current_knife [EXTRACTED 1.00]
- **Fork, plate, and knife form the place setting** — com_labels_images_0b079d04b698_previous_fork, com_labels_images_0b079d04b698_previous_plate, com_labels_images_0b079d04b698_previous_knife [EXTRACTED 1.00]
- **Fork, plate, and knife as one place setting** — com_labels_images_0b079d39b696_current_fork, com_labels_images_0b079d39b696_current_plate, com_labels_images_0b079d39b696_current_knife [EXTRACTED 1.00]
- **Fork, plate, and knife form one place setting** — com_labels_images_0b079d39b696_previous_fork, com_labels_images_0b079d39b696_previous_plate, com_labels_images_0b079d39b696_previous_knife [EXTRACTED 1.00]
- **Banana shake shelf label face** — com_labels_images_0b45fe10b69e_current_tableware_icon, com_labels_images_0b45fe10b69e_current_veget_badge, com_labels_images_0b45fe10b69e_current_batido_de_platano, com_labels_images_0b45fe10b69e_current_bananen_shake, com_labels_images_0b45fe10b69e_current_banana_shake, com_labels_images_0b45fe10b69e_current_carton_icon, com_labels_images_0b45fe10b69e_current_e5 [EXTRACTED 1.00]
- **Esquema de columnas del informe offlabels** — com_labels_images_offlabels_20261022_000412_col_database, com_labels_images_offlabels_20261022_000412_col_id, com_labels_images_offlabels_20261022_000412_col_label_name, com_labels_images_offlabels_20261022_000412_col_mac, com_labels_images_offlabels_20261022_000412_col_status_tw, com_labels_images_offlabels_20261022_000412_col_status_at, com_labels_images_offlabels_20261022_000412_col_total_page, com_labels_images_offlabels_20261022_000412_col_nfc, com_labels_images_offlabels_20261022_000412_col_response_message, com_labels_images_offlabels_20261022_000412_col_last_connection [EXTRACTED 1.00]
- **Etiquetas ON en Twistic y OFF o TIMEOUT en el hotel** — com_labels_images_offlabels_20261022_102133_heading, com_labels_images_offlabels_20261022_102133_twistic, com_labels_images_offlabels_20261022_102133_hotel, com_labels_images_offlabels_20261022_102133_status_on, com_labels_images_offlabels_20261022_102133_status_off, com_labels_images_offlabels_20261022_102133_status_timeout [EXTRACTED 1.00]
- **Columnas del informe de etiquetas OFF o TIMEOUT** — com_labels_images_offlabels_latest_column_database, com_labels_images_offlabels_latest_column_id, com_labels_images_offlabels_latest_column_label_name, com_labels_images_offlabels_latest_column_mac, com_labels_images_offlabels_latest_column_status_tw, com_labels_images_offlabels_latest_column_status_at, com_labels_images_offlabels_latest_column_total_page, com_labels_images_offlabels_latest_column_nfc, com_labels_images_offlabels_latest_column_response_message, com_labels_images_offlabels_latest_column_last_connection [EXTRACTED 1.00]
- **La MAC está en la tienda Solum y no hay fila en dispositivos_etiquetas, ni activa ni inactiva** — com_labels_images_solumonly_latest_lista_tienda_solum, com_labels_images_solumonly_latest_dispositivos_etiquetas, com_labels_images_solumonly_latest_ni_activa_ni_inactiva [EXTRACTED 1.00]
- **Desde, hasta e incluir sin fecha deciden juntos qué etiquetas quedan visibles** — com_labels_images_solumonly_latest_ultima_conexion_desde, com_labels_images_solumonly_latest_ultima_conexion_hasta, com_labels_images_solumonly_latest_incluir_sin_fecha [EXTRACTED 1.00]
- **SOLUM STATUS es updateStatus de la lista Solum y no es el STATUS AT de list-labels** — com_labels_images_solumonly_latest_col_solum_status, com_labels_images_solumonly_latest_updatestatus, com_labels_images_solumonly_latest_status_at [EXTRACTED 1.00]
- **Vegetarian spicy salsa rosa presentation** — com_labels_images_06c35532b69c_previous_veget_badge, com_labels_images_06c35532b69c_previous_chili_icon, com_labels_images_06c35532b69c_previous_salsa_rosa, com_labels_images_06c35532b69c_previous_cocktailsauce, com_labels_images_06c35532b69c_previous_cocktail_sauce [INFERRED 0.75]
- **Vegetarian badge with dairy icon on banana shake** — com_labels_images_0b45fe10b69e_previous_veget_badge, com_labels_images_0b45fe10b69e_previous_milk_carton_icon, com_labels_images_0b45fe10b69e_previous_product [INFERRED 0.85]
- **Serie EXT110-I5_h6 en riu_meloneras** — com_labels_images_offlabels_latest_label_563, com_labels_images_offlabels_latest_label_564, com_labels_images_offlabels_latest_label_565, com_labels_images_offlabels_latest_label_566, com_labels_images_offlabels_latest_label_567, com_labels_images_offlabels_latest_label_568, com_labels_images_offlabels_latest_label_569, com_labels_images_offlabels_latest_label_595, com_labels_images_offlabels_latest_label_596, com_labels_images_offlabels_latest_label_597, com_labels_images_offlabels_latest_label_598 [INFERRED 0.85]
- **Trilingual banana shake name** — com_labels_images_0b45fe10b69e_current_batido_de_platano, com_labels_images_0b45fe10b69e_current_bananen_shake, com_labels_images_0b45fe10b69e_current_banana_shake [INFERRED 0.95]
- **Trilingual banana shake title** — com_labels_images_0b45fe10b69e_previous_batido_de_platano, com_labels_images_0b45fe10b69e_previous_bananen_shake, com_labels_images_0b45fe10b69e_previous_banana_shake [INFERRED 0.95]
- **Tres instantáneas riu_meloneras con las mismas 88 filas, STATUS AT OFF y LAST CONNECTION N/A** — com_labels_images_offlabels_20261022_084521_report, com_labels_images_offlabels_20261022_084702_report, com_labels_images_offlabels_20261022_090226_report [INFERRED 0.95]
- **Cinco instantáneas comparten DATABASE, ID, LABEL NAME y MAC de 88 etiquetas riu_meloneras; STATUS AT pasa de OFF a TIMEOUT** — com_labels_images_offlabels_20261022_084521_report, com_labels_images_offlabels_20261022_084702_report, com_labels_images_offlabels_20261022_090226_report, com_labels_images_offlabels_20261022_095529_report, com_labels_images_offlabels_20261022_095920_report [INFERRED 0.95]
- **Visores show-label de imagen actual y anterior** — com_labels_images_06bf7252b694_viewer_page, com_labels_images_06c17143b69e_viewer_page, com_labels_images_06c35532b69c_viewer_page, com_labels_images_0b079d04b698_viewer_page, com_labels_images_0b079d39b696_viewer_page, com_labels_images_0b45fe10b69e_viewer_page, com_labels_images_viewer_page [INFERRED 0.95]

## Communities (85 total, 26 thin omitted)

### Community 0 - "Meloneras Solum MAC list"
Cohesion: 0.03
Nodes (265): GOOD, riu_meloneras, D02544FFFE1F3296, 03DFAC78B69C, 06BF1CC8B69F, 06BF1CC9B69E, 06BF1CCCB69B, 06BF1CCDB69A (+257 more)

### Community 1 - "Latest offlabels report"
Cohesion: 0.06
Nodes (138): Instantánea citada 2026-10-25 23:50:, DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE (+130 more)

### Community 2 - "Offlabels snapshot 235052"
Cohesion: 0.06
Nodes (137): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+129 more)

### Community 3 - "Offlabels snapshot 234311"
Cohesion: 0.06
Nodes (130): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+122 more)

### Community 4 - "Offlabels snapshot 102932"
Cohesion: 0.07
Nodes (118): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+110 more)

### Community 5 - "Offlabels snapshot 103458"
Cohesion: 0.07
Nodes (118): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+110 more)

### Community 6 - "Offlabels snapshot 104047"
Cohesion: 0.07
Nodes (118): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+110 more)

### Community 7 - "Offlabels snapshot 105620"
Cohesion: 0.07
Nodes (118): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+110 more)

### Community 8 - "Offlabels snapshot 112149"
Cohesion: 0.07
Nodes (118): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+110 more)

### Community 9 - "Vistamar offlabels 102133"
Cohesion: 0.07
Nodes (117): riu_vistamar, S10 (id 10, MAC 0B08F7A3B696, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E10 (id 100, MAC 06C35294B697, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E12 (id 102, MAC 06C352B4B695, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E13 (id 103, MAC 06C352A6B696, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E15 (id 105, MAC 06C35304B69F, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E16 (id 106, MAC 0B4B5F68B694, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E23 (id 113, MAC 06C16D69B69B, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A) (+109 more)

### Community 10 - "Vistamar offlabels 102749"
Cohesion: 0.07
Nodes (117): riu_vistamar, S10 (id 10, MAC 0B08F7A3B696, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E10 (id 100, MAC 06C35294B697, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E12 (id 102, MAC 06C352B4B695, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E13 (id 103, MAC 06C352A6B696, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E15 (id 105, MAC 06C35304B69F, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E16 (id 106, MAC 0B4B5F68B694, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), E23 (id 113, MAC 06C16D69B69B, STATUS TW ON, STATUS AT OFF, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A) (+109 more)

### Community 11 - "Unnamed Solum MAC rows"
Cohesion: 0.05
Nodes (111): -, N/A, 06BF1CD8B69E, 06BF1CDDB69B, 06BF1CE0B695, 06BF1CE9B69C, 06BF724BB69C, 06C16F99B696 (+103 more)

### Community 12 - "Early offlabels reports"
Cohesion: 0.07
Nodes (85): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+77 more)

### Community 13 - "Meloneras Solum-only query"
Cohesion: 0.05
Nodes (82): DATABASE, GATEWAY, LAST RESPONSE, MAC, TYPE, Consulta: riu_meloneras · 480 etiquetas · 3.4 s, solumonly-20261025-231424.csv, Etiquetas solo en Solum (+74 more)

### Community 14 - "Label image viewer"
Cohesion: 0.09
Nodes (21): download_image(), download_role_image(), _ensure_http_server(), __init__(), _guess_extension(), has_display(), http_port(), open_with_viewer() (+13 more)

### Community 15 - "SolumLabelService"
Cohesion: 0.13
Nodes (4): _detail_status(), _short_time(), SolumAPIError, SolumLabelService

### Community 16 - "Demo solumonly 080457"
Cohesion: 0.08
Nodes (60): GOOD, BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS (+52 more)

### Community 17 - "Demo solumonly 092713"
Cohesion: 0.08
Nodes (60): GOOD, BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS (+52 more)

### Community 18 - "Demo solumonly 104629"
Cohesion: 0.08
Nodes (60): GOOD, BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS (+52 more)

### Community 19 - "Latest solumonly report"
Cohesion: 0.08
Nodes (60): GOOD, BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS (+52 more)

### Community 20 - "Changelog and label viewer"
Cohesion: 0.06
Nodes (59): CML-25 Comando de estado y contenido de etiqueta, COM-LABELS, currentImage.state, ETI-1 Estructura básica, ETI-10 Consulta de estado de etiquetas, ETI-15 Lecturas CLI ven commits nuevos, ETI-2 Listar antenas por hotel, ETI-3 Listar etiquetas por hotel (+51 more)

### Community 21 - "API trace log middleware"
Cohesion: 0.08
Nodes (7): _read_json_body(), trace_log_middleware(), adopt_request_trace_log(), TraceLogService, FakeConnection, FakeDB, TraceLogServiceTests

### Community 22 - "Solumonly snapshot 230939"
Cohesion: 0.11
Nodes (51): GOOD, BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS (+43 more)

### Community 23 - "Solumonly snapshot 232225"
Cohesion: 0.11
Nodes (51): GOOD, BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS (+43 more)

### Community 24 - "log_loki"
Cohesion: 0.06
Nodes (25): execute(), execute(), _load_type_infos(), one(), execute(), _hotel_config(), _known_macs(), _resolve_databases() (+17 more)

### Community 25 - "Offlabels columns 102133"
Cohesion: 0.05
Nodes (48): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+40 more)

### Community 26 - "Offlabels columns 102749"
Cohesion: 0.05
Nodes (48): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+40 more)

### Community 27 - "solum_core.py"
Cohesion: 0.13
Nodes (5): iniciar_cli(), load_commands(), mostrar_ayuda(), ChangelogShellValidationTests, run_validator()

### Community 28 - "Weak-signal Solum labels"
Cohesion: 0.04
Nodes (46): BAD, BATTERY, SIGNAL, 06BF1CD7B691, 06BF1D42B69C, 06BF1D72B69F, 06BF1D78B695, 06BF1E09B690 (+38 more)

### Community 29 - "Solum antenna service"
Cohesion: 0.09
Nodes (6): SolumAntennaService, SolumCoreClient, SolumCoreTraceLogTests, FakeConnection, FakeDB, TraceLogE2ETests

### Community 30 - "Solumonly snapshot 092014"
Cohesion: 0.06
Nodes (34): BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS, TYPE (+26 more)

### Community 31 - "schedule_label.py"
Cohesion: 0.10
Nodes (23): _both_clocks(), _clock_from_api(), execute(), _flat_mac(), _format_utc(), _hotel_rows(), _load_schedules(), _parse_action() (+15 more)

### Community 32 - "Offlabels snapshot 235016"
Cohesion: 0.07
Nodes (33): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+25 more)

### Community 33 - "list_offlabels.py"
Cohesion: 0.07
Nodes (38): _bulk_status_map(), _detail_many(), one(), execute(), _flat_mac(), _format_elapsed(), _print_result(), _print_table() (+30 more)

### Community 34 - "Timeout labels 102133"
Cohesion: 0.07
Nodes (27): Etiquetas ON en Twistic y OFF o TIMEOUT en el hotel, Hotel, AS3 (id 151, MAC 06C352A4B694, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS10 (id 158, MAC 0B45F6D7B69D, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS14 (id 162, MAC 06C16684B693, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS15 (id 163, MAC 06C16688B69F, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS16 (id 164, MAC 06C11F9AB692, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS26 (id 174, MAC 06C16C7AB698, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A) (+19 more)

### Community 35 - "Timeout labels 102749"
Cohesion: 0.07
Nodes (27): Etiquetas ON en Twistic y OFF o TIMEOUT en el hotel, Hotel, AS3 (id 151, MAC 06C352A4B694, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS10 (id 158, MAC 0B45F6D7B69D, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS14 (id 162, MAC 06C16684B693, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS15 (id 163, MAC 06C16688B69F, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS16 (id 164, MAC 06C11F9AB692, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A), AS26 (id 174, MAC 06C16C7AB698, STATUS TW ON, STATUS AT TIMEOUT, TOTAL PAGE 7, NFC YES, SUCCESS, LAST CONNECTION N/A) (+19 more)

### Community 36 - "Solumonly snapshot 232106"
Cohesion: 0.09
Nodes (25): BATTERY, DATABASE, GATEWAY, LAST RESPONSE, MAC, SIGNAL, SOLUM STATUS, TYPE (+17 more)

### Community 37 - "Offlabels snapshot 104124"
Cohesion: 0.09
Nodes (26): DATABASE, ID, LABEL NAME, LAST CONNECTION, MAC, NFC, RESPONSE MESSAGE, STATUS AT (+18 more)

### Community 38 - "Labels status router"
Cohesion: 0.23
Nodes (6): api_query_labels_status(), LabelQueryRequest, FakeConnection, FakeDB, LabelsRouterTests, _request()

### Community 40 - "Salsa rosa current face"
Cohesion: 0.14
Nodes (18): BE2, Unspecified BE2 code role, Cereals allergen mark, Red chili pepper icon, COCKTAIL SAUCE, COCKTAILSAUCE, Fish allergen mark, Fish pictogram (+10 more)

### Community 44 - "Solum trace id extraction"
Cohesion: 0.23
Nodes (5): _coerce_id(), extract_solum_trace_id(), _find_solum_id_in_obj(), resolve_solum_trace_id_for_log(), ExtractSolumTraceIdTests

### Community 45 - "Docker compose service"
Cohesion: 0.15
Nodes (12): context, dockerfile, build, container_name, env_file, environment, ports, stdin_open (+4 more)

### Community 46 - "Salsa rosa previous face"
Cohesion: 0.30
Nodes (12): BE2, Red chili pepper icon, COCKTAIL SAUCE, COCKTAILSAUCE, Fork plate and knife icon, Salsa Rosa shelf label face, Fish pictogram, Salsa Rosa cocktail sauce (+4 more)

### Community 47 - "Previous X3 place setting"
Cohesion: 0.18
Nodes (11): Dining meal icon, Four-tine fork, Previous label image 0B079D04B698, Knife with edge toward the plate, Label ID 0B079D04B698, Black line-art place setting, Round plate with inner ring, Two small dots on the plate (+3 more)

### Community 48 - "labels.py"
Cohesion: 0.18
Nodes (4): AntennaQueryRequest, api_query_antennas_status(), api_login(), LoginRequest

### Community 50 - "Current X8 place setting"
Cohesion: 0.22
Nodes (9): Dining or restaurant pictogram, Label 0B079D39B696 current image, Electronic shelf label screen capture, Fork with four tines and rounded handle, Knife with blade toward the plate and rounded handle, Centered black place-setting line icon, Round plate with upper rim arc, inner circle, and small dot, Bottom-right text X8 (+1 more)

### Community 51 - "Previous banana shake label"
Cohesion: 0.39
Nodes (9): BANANA SHAKE, BANANEN-SHAKE, BATIDO DE PLÁTANO, E5, Previous ESL render 0B45FE10B69E (banana shake), Milk carton icon, Place setting icon (fork, plate, knife), Banana shake (+1 more)

### Community 52 - "Current X47 place setting"
Cohesion: 0.25
Nodes (8): Símbolo de comida o servicio de restaurante, Tenedor de cuatro púas a la izquierda del icono, Cuchillo a la derecha del icono, hoja hacia arriba, Icono lineal de cubierto: tenedor, plato y cuchillo en negro, Plato circular al centro, con anillo interior y dos puntos pequeños, Pantalla actual de la etiqueta 06C17143B69E: fondo blanco con icono de cubiertos centrado y código X47, Texto X47 en la esquina inferior derecha, Posible código de plantilla o de pantalla (lectura incierta de la función de X47)

### Community 53 - "Current X3 place setting"
Cohesion: 0.29
Nodes (8): Dining pictogram, Fork, Knife, Current label image 0B079D04B698, Multiplier or count of three, Place-setting icon, Plate, X3

### Community 54 - "Previous X8 place setting"
Cohesion: 0.25
Nodes (8): Previous 400x300 image for label 0B079D39B696, Fork, Knife, Label 0B079D39B696, Dining place-setting icon, Plate with inner ring and two small marks, Corner text X8, Possible 8x zoom indicator

### Community 55 - "Current banana shake label"
Cohesion: 0.46
Nodes (8): Banana Shake, Bananen-Shake, Batido de plátano, Beverage carton icon, E5, Electronic shelf label screen, Fork plate and knife icon, Veget leaf badge

### Community 56 - "ScheduleLabelCommandTests"
Cohesion: 0.21
Nodes (3): FakeCore, FakeDB, ScheduleLabelCommandTests

### Community 57 - "Solum-only criterion"
Cohesion: 0.29
Nodes (6): dispositivos_etiquetas, Etiquetas que Solum tiene y el hotel no, el hotel, lista de la tienda Solum, ni activa ni inactiva, Solum

### Community 58 - "Previous X99 place setting"
Cohesion: 0.40
Nodes (5): Fork, Knife, Place-setting icon (fork, plate, knife), Plate, X99

### Community 59 - "Solum status field"
Cohesion: 0.60
Nodes (4): SOLUM STATUS, list-labels, STATUS AT, updateStatus

### Community 60 - "Previous X47 place setting"
Cohesion: 0.67
Nodes (4): Label 06C17143B69E, Place-setting pictogram (fork, plate, knife), Previous ESL screen 06C17143B69E, X47

### Community 61 - "Changelog shell tests"
Cohesion: 0.83
Nodes (3): assert_eq(), run(), test_validate_changelog.sh script

### Community 62 - "Current X99 place setting"
Cohesion: 0.67
Nodes (3): Centered black line icon of a fork, a plate with an inner ring and two dots, and a knife, Label render: white 400×300 canvas with a centered dining icon and bottom-right X99, X99 text mark in the bottom-right corner

### Community 81 - "trace_log.py"
Cohesion: 0.17
Nodes (5): inbound_request_payload(), _is_sensitive_key(), _redact_string(), sanitize_for_trace(), SanitizeForTraceTests

## Ambiguous Edges - Review These
- `offlabels-20261022-090142 (archivo vacío)` → `Serie offlabels 2026-10-22`  [AMBIGUOUS]
  com-labels-images/offlabels-20261022-090142.html · relation: conceptually_related_to
- `offlabels-20261022-090142 (archivo vacío)` → `offlabels-20261022-090226 · riu_meloneras · 88 etiquetas`  [AMBIGUOUS]
  com-labels-images/offlabels-20261022-090142.html · relation: conceptually_related_to
- `MAC 0B47AEC1B695 compartida por BE7 y M12` → `MAC repetida entre dos LABEL NAME de riu_meloneras`  [AMBIGUOUS]
  com-labels-images/offlabels-20261022-072714.html · relation: conceptually_related_to
- `MAC 0B47AEC6B692 compartida por BE6 y F5` → `MAC repetida entre dos LABEL NAME de riu_meloneras`  [AMBIGUOUS]
  com-labels-images/offlabels-20261022-072714.html · relation: conceptually_related_to
- `MAC repetida entre dos LABEL NAME de riu_meloneras` → `MAC 0B47AEBEB69D compartida por H12 y H3`  [AMBIGUOUS]
  com-labels-images/offlabels-20261022-074427.html · relation: conceptually_related_to
- `BE2` → `Unspecified BE2 code role`  [AMBIGUOUS]
  com-labels-images/06C35532B69C-current.png · relation: conceptually_related_to
- `Star or flower pictogram` → `Unresolved star or flower pictogram meaning`  [AMBIGUOUS]
  com-labels-images/06C35532B69C-current.png · relation: conceptually_related_to
- `Salsa Rosa cocktail sauce` → `Round waisted-glyph pictogram`  [AMBIGUOUS]
  com-labels-images/06C35532B69C-previous.png · relation: conceptually_related_to
- `Corner text X3` → `X3 as quantity or code`  [AMBIGUOUS]
  com-labels-images/0B079D04B698-previous.png · relation: conceptually_related_to
- `Bottom-right text X8` → `X8 as page or template index`  [AMBIGUOUS]
  com-labels-images/0B079D39B696-current.png · relation: conceptually_related_to
- `E5` → `Banana shake`  [AMBIGUOUS]
  com-labels-images/0B45FE10B69E-previous.png · relation: conceptually_related_to
- `Texto X47 en la esquina inferior derecha` → `Posible código de plantilla o de pantalla (lectura incierta de la función de X47)`  [AMBIGUOUS]
  com-labels-images/06C17143B69E-current.png · relation: conceptually_related_to
- `Corner text X8` → `Possible 8x zoom indicator`  [AMBIGUOUS]
  com-labels-images/0B079D39B696-previous.png · relation: conceptually_related_to
- `Place-setting pictogram (fork, plate, knife)` → `X47`  [AMBIGUOUS]
  com-labels-images/06C17143B69E-previous.png · relation: conceptually_related_to

## Knowledge Gaps
- **405 isolated node(s):** `TZ`, `offlabels-20261022-000412.csv`, `offlabels-20261022-072714.csv`, `offlabels-20261022-074427.csv`, `offlabels-20261022-074752.csv` (+400 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 585 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SolumLabelService` connect `SolumLabelService` to `list_offlabels.py`, `Labels status router`, `Status AT combination tests`, `labels.py`, `Any`, `FakeDB`, `.resolve_display_image`, `log_loki`, `Solum antenna service`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **What connects `TZ`, `offlabels-20261022-000412.csv`, `offlabels-20261022-072714.csv` to the rest of the system?**
  _405 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Meloneras Solum MAC list` be split into smaller, more focused modules?**
  _Cohesion score 0.031818181818181815 - nodes in this community are weakly interconnected._
- **Why does `SolumAPIError` connect `SolumLabelService` to `Status AT combination tests`, `Solum-only command tests`, `Offlabels command tests`, `log_loki`, `ScheduleLabelCommandTests`, `solum_core.py`, `Solum antenna service`, `schedule_label.py`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Should `Latest offlabels report` be split into smaller, more focused modules?**
  _Cohesion score 0.057547868401565644 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `offlabels-20261022-090142 (archivo vacío)` and `Serie offlabels 2026-10-22`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `offlabels-20261022-090142 (archivo vacío)` and `offlabels-20261022-090226 · riu_meloneras · 88 etiquetas`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
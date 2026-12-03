# Graph Report - tw-app-com-labels  (2026-11-26)

## Corpus Check
- 40 files · ~31,764 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 8, .example 1, .properties 1)

## Summary
- 773 nodes · 1756 edges · 45 communities (31 shown, 14 thin omitted)
- Extraction: 88% EXTRACTED · 11% INFERRED · 1% AMBIGUOUS · INFERRED: 195 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c1204a9b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- list_solumonly.py
- format_clickable_url
- _ShowLabelHandler
- trace_log.py
- SolumLabelService
- SolumAPIError
- log_loki
- extract_solum_trace_id
- solum_labels.py
- FakeDB
- _write_report
- sanitize_for_trace
- SolumAntennaService
- Label image viewer
- SolumLabelServiceTests
- MySQLConnectionFreshReadTests
- api_query_antennas_status
- Changelog and label viewer
- TraceLogService
- log_loki
- solum_core.py
- schedule_label.py
- list_offlabels.py
- api_query_labels_status
- Salsa rosa current face
- Solum-only command tests
- List labels command tests
- Offlabels command tests
- Docker compose service
- Salsa rosa previous face
- Previous X3 place setting
- Current X8 place setting
- Previous banana shake label
- Current X47 place setting
- Current X3 place setting
- Previous X8 place setting
- Current banana shake label
- ScheduleLabelCommandTests
- Previous X99 place setting
- Previous X47 place setting
- Changelog shell tests
- Current X99 place setting
- Changelog date validator
- LabelImageViewerUnitTests

## God Nodes (most connected - your core abstractions)
1. `SolumLabelService` - 58 edges
2. `log_loki()` - 47 edges
3. `MySQLConnection` - 45 edges
4. `TraceLogService` - 36 edges
5. `SolumLabelServiceTests` - 28 edges
6. `SolumCoreClient` - 26 edges
7. `SolumAPIError` - 24 edges
8. `ScheduleLabelCommandTests` - 23 edges
9. `execute()` - 21 edges
10. `api_query_labels_status()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `MySQLConnectionFreshReadTests` --uses--> `MySQLConnection`  [INFERRED]
  tests/test_database.py → src/database.py
- `ListOffLabelsCommandTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_list_offlabels.py → src/services/solum_core.py
- `ListSolumOnlyCommandTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_list_solumonly.py → src/services/solum_core.py
- `ScheduleLabelCommandTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_schedule_label.py → src/services/solum_core.py
- `SolumLabelServiceTests` --uses--> `SolumAPIError`  [INFERRED]
  tests/test_solum_labels.py → src/services/solum_core.py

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
- **Vegetarian spicy salsa rosa presentation** — com_labels_images_06c35532b69c_previous_veget_badge, com_labels_images_06c35532b69c_previous_chili_icon, com_labels_images_06c35532b69c_previous_salsa_rosa, com_labels_images_06c35532b69c_previous_cocktailsauce, com_labels_images_06c35532b69c_previous_cocktail_sauce [INFERRED 0.75]
- **Vegetarian badge with dairy icon on banana shake** — com_labels_images_0b45fe10b69e_previous_veget_badge, com_labels_images_0b45fe10b69e_previous_milk_carton_icon, com_labels_images_0b45fe10b69e_previous_product [INFERRED 0.85]
- **Trilingual banana shake name** — com_labels_images_0b45fe10b69e_current_batido_de_platano, com_labels_images_0b45fe10b69e_current_bananen_shake, com_labels_images_0b45fe10b69e_current_banana_shake [INFERRED 0.95]
- **Trilingual banana shake title** — com_labels_images_0b45fe10b69e_previous_batido_de_platano, com_labels_images_0b45fe10b69e_previous_bananen_shake, com_labels_images_0b45fe10b69e_previous_banana_shake [INFERRED 0.95]
- **Visores show-label de imagen actual y anterior** — com_labels_images_06bf7252b694_viewer_page, com_labels_images_06c17143b69e_viewer_page, com_labels_images_06c35532b69c_viewer_page, com_labels_images_0b079d04b698_viewer_page, com_labels_images_0b079d39b696_viewer_page, com_labels_images_0b45fe10b69e_viewer_page, com_labels_images_viewer_page [INFERRED 0.95]

## Communities (45 total, 14 thin omitted)

### Community 0 - "list_solumonly.py"
Cohesion: 0.13
Nodes (21): _bulk_labels(), _clip(), execute(), _flat_mac(), _format_elapsed(), _gateway_name(), _grouped(), _hotel_config() (+13 more)

### Community 1 - "format_clickable_url"
Cohesion: 0.40
Nodes (3): _publish_report(), format_clickable_url(), osc8_hyperlink()

### Community 3 - "trace_log.py"
Cohesion: 0.16
Nodes (5): verificar_token_api(), api_login(), LoginRequest, verificar_token_api(), AuthService

### Community 6 - "log_loki"
Cohesion: 0.12
Nodes (7): iniciar_cli(), load_commands(), mostrar_ayuda(), execute(), _load_solum_cfg(), MySQLConnection, log_loki()

### Community 7 - "extract_solum_trace_id"
Cohesion: 0.23
Nodes (5): _coerce_id(), extract_solum_trace_id(), _find_solum_id_in_obj(), resolve_solum_trace_id_for_log(), ExtractSolumTraceIdTests

### Community 8 - "solum_labels.py"
Cohesion: 0.10
Nodes (8): execute(), _detail_many(), one(), _detail_status(), _load_type_infos(), one(), is_solum_timeout(), combine_status_at()

### Community 10 - "_write_report"
Cohesion: 0.29
Nodes (4): _report_rows(), _write_report(), _report_rows(), _write_report()

### Community 11 - "sanitize_for_trace"
Cohesion: 0.21
Nodes (4): _is_sensitive_key(), _redact_string(), sanitize_for_trace(), SanitizeForTraceTests

### Community 14 - "Label image viewer"
Cohesion: 0.13
Nodes (19): download_image(), download_role_image(), _ensure_http_server(), _guess_extension(), has_display(), http_port(), image_dir(), open_with_viewer() (+11 more)

### Community 20 - "Changelog and label viewer"
Cohesion: 0.06
Nodes (59): CML-25 Comando de estado y contenido de etiqueta, COM-LABELS, currentImage.state, ETI-1 Estructura básica, ETI-10 Consulta de estado de etiquetas, ETI-15 Lecturas CLI ven commits nuevos, ETI-2 Listar antenas por hotel, ETI-3 Listar etiquetas por hotel (+51 more)

### Community 21 - "TraceLogService"
Cohesion: 0.05
Nodes (13): _read_json_body(), trace_log_middleware(), SolumCoreClient, adopt_request_trace_log(), inbound_request_payload(), TraceLogService, SolumCoreTraceLogTests, FakeConnection (+5 more)

### Community 24 - "log_loki"
Cohesion: 0.33
Nodes (8): execute(), _find_labels(), _flat_mac(), _looks_like_mac(), _print_image_meta(), _resolve_target_db(), _strip_quotes(), _usage()

### Community 27 - "solum_core.py"
Cohesion: 0.15
Nodes (3): JsonFormatter, ChangelogShellValidationTests, run_validator()

### Community 31 - "schedule_label.py"
Cohesion: 0.13
Nodes (25): _both_clocks(), _clock_from_api(), execute(), _flat_mac(), _format_utc(), _hotel_config(), _hotel_rows(), _load_schedules() (+17 more)

### Community 33 - "list_offlabels.py"
Cohesion: 0.16
Nodes (13): _bulk_status_map(), execute(), _flat_mac(), _format_elapsed(), _print_result(), _print_table(), _resolve_databases(), _schema_name() (+5 more)

### Community 38 - "api_query_labels_status"
Cohesion: 0.23
Nodes (6): api_query_labels_status(), LabelQueryRequest, FakeConnection, FakeDB, LabelsRouterTests, _request()

### Community 40 - "Salsa rosa current face"
Cohesion: 0.14
Nodes (18): BE2, Unspecified BE2 code role, Cereals allergen mark, Red chili pepper icon, COCKTAIL SAUCE, COCKTAILSAUCE, Fish allergen mark, Fish pictogram (+10 more)

### Community 45 - "Docker compose service"
Cohesion: 0.15
Nodes (12): context, dockerfile, build, container_name, env_file, environment, ports, stdin_open (+4 more)

### Community 46 - "Salsa rosa previous face"
Cohesion: 0.30
Nodes (12): BE2, Red chili pepper icon, COCKTAIL SAUCE, COCKTAILSAUCE, Fork plate and knife icon, Salsa Rosa shelf label face, Fish pictogram, Salsa Rosa cocktail sauce (+4 more)

### Community 47 - "Previous X3 place setting"
Cohesion: 0.18
Nodes (11): Dining meal icon, Four-tine fork, Previous label image 0B079D04B698, Knife with edge toward the plate, Label ID 0B079D04B698, Black line-art place setting, Round plate with inner ring, Two small dots on the plate (+3 more)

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
Cohesion: 0.19
Nodes (3): FakeCore, FakeDB, ScheduleLabelCommandTests

### Community 58 - "Previous X99 place setting"
Cohesion: 0.40
Nodes (5): Fork, Knife, Place-setting icon (fork, plate, knife), Plate, X99

### Community 60 - "Previous X47 place setting"
Cohesion: 0.67
Nodes (4): Label 06C17143B69E, Place-setting pictogram (fork, plate, knife), Previous ESL screen 06C17143B69E, X47

### Community 61 - "Changelog shell tests"
Cohesion: 0.83
Nodes (3): assert_eq(), run(), test_validate_changelog.sh script

### Community 62 - "Current X99 place setting"
Cohesion: 0.67
Nodes (3): Centered black line icon of a fork, a plate with an inner ring and two dots, and a knife, Label render: white 400×300 canvas with a centered dining icon and bottom-right X99, X99 text mark in the bottom-right corner

## Ambiguous Edges - Review These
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
- **51 isolated node(s):** `TZ`, `Etiqueta X99 (MAC 06BF7252B694)`, `Etiqueta X47 (MAC 06C17143B69E)`, `Etiqueta BE2 (MAC 06C35532B69C)`, `Etiqueta X8 (MAC 0B079D39B696)` (+46 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 231 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SolumLabelService` connect `SolumLabelService` to `list_solumonly.py`, `list_offlabels.py`, `trace_log.py`, `SolumAPIError`, `api_query_labels_status`, `solum_labels.py`, `FakeDB`, `SolumLabelServiceTests`, `TraceLogService`, `log_loki`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `SolumLabelService` (e.g. with `_bulk_status_map()` and `_detail_many()`) actually correct?**
  _`SolumLabelService` has 11 INFERRED edges - model-reasoned connections that need verification._
- **What connects `TZ`, `Etiqueta X99 (MAC 06BF7252B694)`, `Etiqueta X47 (MAC 06C17143B69E)` to the rest of the system?**
  _51 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `list_solumonly.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13227513227513227 - nodes in this community are weakly interconnected._
- **Why does `SolumAPIError` connect `SolumAPIError` to `SolumLabelService`, `solum_labels.py`, `Solum-only command tests`, `Offlabels command tests`, `SolumAntennaService`, `SolumLabelServiceTests`, `TraceLogService`, `ScheduleLabelCommandTests`, `solum_core.py`, `schedule_label.py`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `BE2` and `Unspecified BE2 code role`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Star or flower pictogram` and `Unresolved star or flower pictogram meaning`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
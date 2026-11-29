# CivilEng Workbench

A modular desktop-style web application built exclusively for civil engineers. Each engineering task lives as an independent module inside `src/tasks/` and registers into the workbench under its civil engineering discipline.

## Opening Directly (`file://`)

Double-click `index.html` in File Explorer. It loads `app.bundle.js` (classic script bundle), so all calculators, diagrams, exports, and `localStorage`-backed calculation runs work directly over `file://` with no local server required.

## Running with the Local Server (`http://`)

```powershell
python server.py
```

Then open `http://127.0.0.1:8765` in your browser (additionally persists saved calculation runs to `data/saved_calculations.json`).

## Rebuilding After Editing `src/`

```powershell
python build_bundle.py
```

## Project Structure

- `index.html` — Workbench shell layout (works via `file://` or `http://`)
- `app.bundle.js` — Bundled classic script generated from `src/` by `build_bundle.py`
- `build_bundle.py` — Zero-dependency Python bundler for `src/` modules
- `server.py` — Optional local server and JSON calculation log API (`/api/calculations`)
- `styles/main.css` — Technical drafting-style theme & print-ready calculation sheet styles
- `src/app.js` — Main workbench controller, project metadata, saved calculation log, and report export
- `src/core/registry.js` — Civil engineering discipline definitions and task registration
- `src/core/units.js` — SI / US Customary conversion utilities
- `src/core/report.js` — Calculation sheet Markdown export helpers
- `src/tasks/` — Individual civil engineering task modules

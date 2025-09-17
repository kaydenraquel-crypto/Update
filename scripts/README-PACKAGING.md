NovaSignal Desktop Packaging
===========================

This guide shows how to build a clean, portable package for NovaSignal Desktop that the launcher can update from (Google Drive folder or direct file links).

Build a package
---------------

- Standard package (no Python runtime bundled):
  `pwsh scripts/build_package.ps1 -Version 1.0.1`

- Bundle portable Python runtime and required packages (recommended):
  `pwsh scripts/build_package.ps1 -Version 1.0.1 -IncludePython`

- Also sync to a local Google Drive folder (so the launcher can update from it directly):
  `pwsh scripts/build_package.ps1 -Version 1.0.1 -IncludePython -DriveFolder "G:\My Drive\NovaSuite"`

Artifacts
---------

- `package/` — the assembled portable app (what gets extracted on the target machine)
- `release/update.zip` — upload this to Google Drive (or copy into your Drive folder)
- `release/version.json` — the version manifest (keep in the same update folder)

Update sources
--------------

- Local Google Drive folder: place `update.zip` and `version.json` under `G:\My Drive\NovaSuite`. The launcher now detects this automatically if present.
- Google Drive file link: set `updateUrl` and `versionCheckUrl` in `version.json` to direct file links (format: `https://drive.google.com/uc?export=download&id=FILE_ID`). The build script can set them with `-GoogleDriveUpdateFileId` and `-GoogleDriveVersionFileId`.

Launcher behavior
-----------------

- On start, the launcher checks `version.json` in its install path, then (if configured) fetches the latest `version.json` from either a local `G:\My Drive\NovaSuite\version.json` or the provided Google Drive link. If newer, it pulls `update.zip` from the same source and overlays the install.
- For Web mode, if `webapp/dist` exists, it serves it on port 3000 via Python's `http.server` (using the bundled Python if available). Otherwise, it falls back to `npm run dev`.
- For backends, it prefers a bundled Python at `runtime/python/python.exe` and falls back to system `python`.

Notes
-----

- If you use the bundled Python option, the script downloads an embeddable Python and installs required packages into `runtime/python/Lib/site-packages` using your local dev Python (from `.venv` if present). Keep your dev Python version aligned with the bundled version (default 3.11.x) for binary compatibility.
- If you rely on system Python, ensure the target machines have Python + dependencies from `nova_trader/requirements.txt` and `python-dotenv` installed.


Build installer
--------------

- Build package, copy to Google Drive, and compile Inno Setup (if installed):
  pwsh scripts/build_installer.ps1 -Version 1.0.1 -IncludePython

If ISCC.exe is not found, the script prints the install link and leaves the compiled .iss under installer/ ready to build.


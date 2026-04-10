<original_task>
No specific task was in progress at the time this handoff was generated. This document captures the current project state for continuity into a fresh session.
</original_task>

<work_completed>
## Project Built: IPTV Stream Recorder

A fully functional, feature-rich Python desktop application for scheduling and recording IPTV streams.

### Artifacts Created / Current State

**`iptv_recorder.py`** — 1,883-line monolithic main application file containing:
- Xstream/Xtream credentials loader (`_load_saved_credentials()`) that reads from `credentials.json` and overrides hardcoded constants
- Hardcoded credentials at top of file (SERVER_URL, USERNAME, PASSWORD) — these are the live credentials for dragtvplus.lol
- FFmpeg dependency checker (`_check_ffmpeg()`) with Windows winget auto-install support
- Embedded mobile web UI (`HTML_PAGE`) — a full single-page app with channel search, scheduling modal, favorites, active recordings panel, EPG panel, and recording log
- Background HTTP server running on port 8080 (ThreadingHTTPServer)
- InstatTunnel integration for remote access (API key + subdomain configurable via Settings)
- Recording job management with FFmpeg subprocess (reconnect flags for stream resilience)
- M3U playlist fetcher that parses channel names and IDs
- Favorites system persisted to `favorites.json` next to the executable
- Setup wizard / credentials dialog (added in commit f11b649)
- PyInstaller-aware path handling (`sys.frozen` check so favorites.json survives next to .exe)

**`ember.json`** — Custom CTk color theme (added in commit ca3f650)
- Accent color: `#F89344` (orange), hover: `#FF642F`
- Dark background: `#272828` / `#393A3A`
- Applied at startup: `ctk.set_default_color_theme(...ember.json...)`

**`IPTV Recorder Project Overview.md`** — Documentation / handoff doc for the simpler v1 of the app (pre-web-remote, pre-EPG). Now partially outdated relative to current iptv_recorder.py.

**`ROADMAP.md`** — Two frontend modernization paths documented:
- Option A: Promote the existing web remote to primary UI; desktop becomes a background service + system tray icon
- Option B: Embed a React/HTML frontend in a native window using PyWebView (remove Tkinter entirely)
- Both options note the need to modularize the backend first into `core/` and `ui/` packages

**`.claude/skills/senior-architect/`** — Custom Claude Code skill added in commit f11b649 with:
- `SKILL.md` — skill definition
- `references/` — architecture patterns, system design workflows, tech decision guide
- `scripts/` — architecture diagram generator, dependency analyzer, project architect scripts

### Git History
- `ca3f650` — Added ember.json theme
- `f11b649` — Added senior-architect skill and setup wizard
- `39502d0` — Initial commit with core recorder, scheduling, EPG, web remote, backup channel
</work_completed>

<work_remaining>
## Immediate Decisions Needed

### 1. Frontend Modernization (per ROADMAP.md)
Choose between:
- **Option A** — Web remote becomes primary UI; CTk window becomes a system tray service
  - Tasks: implement tray icon (pystray), remove CTk dependency, ensure web server starts headlessly
- **Option B** — PyWebView embeds a React/HTML UI in a native window
  - Tasks: scaffold React frontend, wire pywebview JS bridge, strip CTk

### 2. Backend Modularization (prerequisite for either frontend option)
The entire app is a single 1,883-line file. ROADMAP.md defines the target structure:
```
core/recorder.py       # RecordingJob, FFmpeg logic
core/channels.py       # fetch_channels, EPG
core/favorites.py      # load/save favorites
core/tunnel.py         # InstatTunnel management
core/web_server.py     # HTTP remote + API endpoints
config.py              # constants, credentials loading
ui/app.py              # CTkApp, _build_ui
ui/dialogs.py          # SetupWizard, CredentialsDialog
```
Split iptv_recorder.py into this structure without breaking functionality.

### 3. Credential Security
- Hardcoded credentials (SERVER_URL, USERNAME, PASSWORD) still sit at the top of iptv_recorder.py with real values. These should be removed from source and loaded exclusively from credentials.json (or environment variables). The loader function `_load_saved_credentials()` already exists — the hardcoded fallback values just need to be blanked out.

### 4. PyInstaller Packaging
- The app has PyInstaller-aware path handling but no spec file exists in the repo. A `.spec` file and/or build script should be created so the app can be built to a distributable `.exe`.

### 5. EPG Integration (status unclear)
- The web UI has an EPG panel and `fetch_channels` parses M3U, but the depth of EPG data (XMLTV? provider EPG API?) is not documented. Verify what EPG data source is wired and whether it's fully functional.
</work_remaining>

<attempted_approaches>
No failed approaches in the current session — this document was generated at the start of a fresh conversation with no prior task execution.

From git history context:
- The initial commit already included EPG, web remote, and backup channel — suggesting significant iterative development happened outside this repo's tracked history (likely built and tested locally before first commit).
- The ember.json theme was added as a separate commit, implying the default CTk blue theme was used initially and was unsatisfactory.
</attempted_approaches>

<critical_context>
## Credentials
- **Live credentials are hardcoded in iptv_recorder.py lines 22-25.** These are real IPTV service credentials. Do NOT commit any changes that expose them further or push to a public remote.
- The credentials.json override system (`_load_saved_credentials()`) works correctly and takes precedence over hardcoded values.

## Theme
- ember.json is loaded via absolute path using `os.path.dirname(__file__)`. This works when running as a script but **will break with PyInstaller --onefile** unless the theme file is bundled and the path is updated to use `sys._MEIPASS`. The frozen path fix already applied to FAVORITES_FILE/CREDENTIALS_FILE was NOT applied to the theme path.

## Web Server
- Runs on port 8080 (`WEB_PORT = 8080`). If that port is in use, the app silently fails to start the remote. No port-conflict error handling is visible in the first 250 lines.

## InstatTunnel
- API key and subdomain are empty strings by default — only populated from credentials.json. The tunnel feature is non-functional until the user configures it via Settings.

## Platform
- Primary development machine: Windows 11 Home 10.0.26200
- The app is cross-platform (Mac/Linux paths exist in FFmpeg install instructions and font config in ember.json), but Windows is the primary target.

## Dependencies
- `customtkinter`, `requests` — explicitly documented
- `pystray` — NOT yet a dependency but will be needed for Option A (system tray)
- `pywebview` — NOT yet a dependency but will be needed for Option B

## File Persistence
- favorites.json and credentials.json are written next to the .exe (or script) using `_APP_DIR`. This is correct for a portable app pattern.

## No Tests
- No test suite exists. Any refactoring (e.g., modularization) carries risk of silent regressions.
</critical_context>

<current_state>
## Deliverable Status

| Item | Status |
|------|--------|
| Core recorder (schedule, FFmpeg, reconnect) | Complete |
| M3U channel fetcher | Complete |
| Mobile web remote UI | Complete |
| Favorites system | Complete |
| Credentials/Settings dialog | Complete |
| Custom ember.json theme | Complete |
| EPG panel (web UI) | Partial — UI exists, EPG data source depth unclear |
| InstatTunnel integration | Partial — wired but requires user config |
| Backend modularization | Not started |
| Frontend modernization (Option A or B) | Not started |
| PyInstaller build script | Not started |
| Credential sanitization (remove hardcoded values) | Not started |
| PyInstaller theme path fix | Not started |
| Test suite | Not started |

## Git State
- Branch: `main`
- Working tree: clean (no uncommitted changes)
- No remote pushes pending

## Open Questions
1. Which frontend path (A or B) has been decided, or is it still open?
2. Is the EPG data coming from the provider's Xtream API (`/player_api.php?action=get_epg`) or XMLTV?
3. Is there a target PyInstaller build (onefile vs onedir)?
4. Should credentials be moved to a `.env` file (for dev) + credentials.json (for packaged app)?
</current_state>

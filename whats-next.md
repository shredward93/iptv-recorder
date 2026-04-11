# Whats Next — ELITE IPTV Recorder

<original_task>
Bug fixes and UX improvements to the existing monolithic `iptv_recorder.py` desktop app:
1. Fix corrupt/unplayable MP4 recording output
2. Fix EPG guide expansion causing layout shift (pushing buttons off-screen)
3. Fix entire bottom of the UI being hidden on app open
4. Merge `full-remote-features` branch into `main`
</original_task>

<work_completed>

## Recording Fix
- **Problem:** ffmpeg was remuxing `.ts` stream into `.mp4` with `-c copy`, causing "Invalid argument" and "Conversion failed!" errors due to codec/container mismatch (AC3, MP2, MPEG-2 video are not universally supported in MP4)
- **Attempted fixes that failed:**
  - `-bsf:a aac_adtstoasc` — broke non-AAC streams ("Invalid argument")
  - `-movflags frag_keyframe+empty_moov+default_base_moof` — "Conversion failed!"
- **Final fix:** Changed output extension from `.mp4` to `.ts` throughout — zero remuxing needed since the stream is already MPEG-TS
  - Line ~1844: `out = f"{base_path}.ts"` (was `.mp4`)
  - Merge logic at lines ~1972, ~1997, ~1999: all `.mp4` → `.ts`
  - No ffmpeg flags added — clean `-c copy` passthrough

## EPG Layout Shift Fix
- **Problem:** `epg_frame` was created but not packed at startup; `_show_epg()` and `_show_epg_loading()` called `.pack()` dynamically on channel select, shoving time/folder/button controls off-screen
- **Fix:** Made EPG a collapsible section (hidden by default):
  - Added `▶ Program Guide` toggle button (`self._epg_toggle_btn`)
  - `_epg_wrapper` (height=150, `pack_propagate(False)`) holds `epg_frame` and is pack/unpacked on toggle
  - Added `_toggle_epg_section()` method
  - When guide data loads, toggle button shows `✓` indicator (`▶ Program Guide ✓`)
  - Removed all `.pack()` calls from `_show_epg_loading()` and `_show_epg()`

## Backup Channel Collapsible
- **Problem:** Backup Channel section was always visible (~120px), eating vertical space for an optional feature
- **Fix:** Made it collapsible behind `▶ Backup Channel` toggle (hidden by default)
  - `self._backup_body` frame holds the search entry, results, and sel row
  - Added `_toggle_backup_section()` method
  - Label "optional" shown to the right of toggle

## Favorites Scroll Height Fix
- **Problem:** `CTkScrollableFrame(height=75)` was not constraining its rendered height — the frame expanded to fill content regardless of `height` parameter
- **Fix:** Wrapped `fav_scroll` in a `CTkFrame(height=55)` with `pack_propagate(False)`, then packed `fav_scroll` with `fill="both", expand=True` inside it — this properly enforces the 55px constraint

## Git
- Committed all changes to `full-remote-features` with message: "fix recording output, layout, and UX improvements"
- Merged `full-remote-features` → `main` with `--no-ff` merge commit (`77ca5e0`)
- Currently on `main` branch, clean working tree

</work_completed>

<work_remaining>

## Immediate Next Session Goal: Modular Architecture + Android TV Foundation

### Step 1 — Create new branch
```bash
git checkout -b modular-architecture
```

### Step 2 — Run `/senior-architect` skill
Use the skill to produce a full architecture plan before touching any code. Key inputs to give it:
- Current state: single monolithic file `iptv_recorder.py` (~2100 lines)
- Target structure from `ROADMAP.md`:
  ```
  core/recorder.py      # RecordingJob, FFmpeg logic
  core/channels.py      # fetch_channels, EPG fetch/decode
  core/favorites.py     # load/save favorites JSON
  core/tunnel.py        # InstaTunnel process management
  core/web_server.py    # HTTP server + all /api/* endpoints
  config.py             # constants, credentials loading/saving
  ui/app.py             # CTkApp main window, _build_ui
  ui/dialogs.py         # SetupWizard, CredentialsDialog, SettingsDialog
  ```
- Future target: Android TV companion app that talks to `core/web_server.py` as its backend "brain"
- Frontend modernization options (README/ROADMAP): Option A (web UI as primary, tray icon) or Option B (PyWebView)

### Step 3 — README cleanup
- README still says files save as `.mp4` (line 6: "saves them as `.mp4` files") — update to `.ts`
- Remove outdated/contradictory roadmap item (`.exe` listed twice, one checked one not)
- Update prerequisites — Node.js is required for InstaTunnel, not optional in practice

### Step 4 — Modular refactor execution
After architect plan is approved, split `iptv_recorder.py` into modules per the plan. Key refactor notes:
- `RecordingJob` dataclass (lines ~1800–2050) → `core/recorder.py`
- `HTTPServer` request handler (lines ~430–500) → `core/web_server.py`
- Channel/EPG fetch logic (lines ~1452–1570) → `core/channels.py`
- Favorites JSON read/write (lines ~1155–1215) → `core/favorites.py`
- InstaTunnel `subprocess.Popen` logic (lines ~1250–1310) → `core/tunnel.py`
- `SetupWizard`, `CredentialsDialog`, `SettingsDialog` (lines ~570–900) → `ui/dialogs.py`
- `IPTVRecorderApp._build_ui()` and all CTk widget code → `ui/app.py`
- Credentials/config constants (lines ~30–75) → `config.py`

### Step 5 — Android TV API design
Once modular, expose clean REST endpoints from `core/web_server.py` that the Android TV app can consume:
- `GET /api/channels` — full channel list with IDs
- `GET /api/epg?channel_id=X` — EPG listings
- `GET /api/recordings` — active/scheduled jobs
- `POST /api/record` — start recording job
- `POST /api/stop?index=N` — stop job
- `GET /api/stream?channel_id=X` — proxy/redirect to live `.ts` stream URL for playback

### Step 6 — Android TV app (separate repo or subfolder)
Per roadmap: companion Android TV app with:
- Rich channel guide (EPG grid view)
- DVR scheduling interface
- Live stream playback via ExoPlayer
- Connects to the PC backend over local network (or InstaTunnel for remote)

</work_remaining>

<attempted_approaches>

## Recording Format
- **`-bsf:a aac_adtstoasc`:** Failed with "Error opening output files: Invalid argument" — filter is AAC-only, stream likely uses AC3 or MP2
- **`-movflags frag_keyframe+empty_moov+default_base_moof`:** Failed with "Conversion failed!" — fragmented MP4 incompatible with the stream's codec combination
- **`-movflags +faststart`:** Not tested standalone but skipped after above failures pointed to fundamental container incompatibility
- **Final answer:** Don't remux at all. `.ts` → `.ts` with `-c copy` is zero-friction

## EPG Layout
- **Always-packed EPG (first attempt):** Packed `epg_frame` at build time with fixed height=160 to prevent layout shift — worked for shift, but 160px of empty space at startup made the bottom controls unreachable
- **Reducing heights (height=130, etc.):** `CTkScrollableFrame` does NOT respect its `height` parameter as a maximum — it renders taller than specified regardless

## fav_scroll Height
- Setting `height=75` then `height=55` directly on `CTkScrollableFrame` had no effect — the frame rendered at content height (~200px for 3 items)
- Fix required a wrapper `CTkFrame` with `pack_propagate(False)` to enforce the constraint

</attempted_approaches>

<critical_context>

## Project State
- **Single file:** Everything is in `iptv_recorder.py` (~2100 lines). No tests. No package structure.
- **Output format:** Recordings now saved as `.ts` (MPEG-TS). README still says `.mp4` — needs update.
- **Credentials:** Stored in `credentials.json` in user's home directory. Loaded via `_load_credentials()` at startup.
- **Config constants** (SERVER_URL, USERNAME, PASSWORD, etc.) are module-level globals loaded at import time — this will need to change for modular design (pass as config object).
- **Web server:** Runs on port 8080, plain Python `http.server.BaseHTTPRequestHandler` subclass. The HTML/JS for the mobile remote is embedded as a giant string literal in the Python file (lines ~150–420).
- **InstaTunnel:** Uses Node.js CLI (`instatunel`). Spawned as subprocess. Requires Node.js installed.
- **Threading model:** Recording jobs run in `threading.Thread(daemon=True)`. UI polls results via `self.after(500, self._poll)` loop. No async.

## Android TV Architecture Decision Needed
The roadmap is clear: PC app = backend "brain" (FFmpeg, scheduling, credentials), Android TV = frontend client. The `/api/*` endpoints already exist in embryonic form in the web server — they just need to be extended and made robust for an Android client.

Key decision for architect session: Does Android TV app do its own direct ExoPlayer stream playback (fetching the `.ts` URL directly from the IPTV provider), or does it proxy through the PC? Direct is simpler but exposes credentials to the TV device.

## Frontend Modernization
Two options in ROADMAP.md. Recommendation: pursue **Option A** (web UI as primary, CTk as system tray fallback) since the web remote already exists and is mostly functional. PyWebView (Option B) adds complexity and has macOS quirks.

## CTkScrollableFrame Quirk
`height` parameter does not enforce a visual maximum height — it sets canvas scroll region. Always use a wrapper `CTkFrame` with `pack_propagate(False)` to enforce fixed heights.

## Git State
- Branch: `main`
- Last commit: `77ca5e0` — merge commit from `full-remote-features`
- Working tree: clean
- No remote push done yet (user can push when ready)

</critical_context>

<current_state>

| Item | Status |
|------|--------|
| Recording `.ts` fix | ✅ Complete, committed, merged to main |
| EPG collapsible toggle | ✅ Complete, committed, merged to main |
| Backup Channel collapsible | ✅ Complete, committed, merged to main |
| fav_scroll height constraint | ✅ Complete, committed, merged to main |
| `full-remote-features` → `main` merge | ✅ Complete |
| README update (`.mp4` → `.ts`) | ❌ Not done |
| New `modular-architecture` branch | ❌ Not created |
| `/senior-architect` planning session | ❌ Not started |
| Backend modularization | ❌ Not started |
| Android TV API endpoints | ❌ Not started |
| Android TV app | ❌ Not started |

**Currently on:** `main` branch, clean working tree, ready to branch for modular work.

**Next action:** `git checkout -b modular-architecture` then invoke `/senior-architect` skill with the context above.

</current_state>

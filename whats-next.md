# Whats Next — ELITE IPTV DVR

```xml
<original_task>
UI polish + bug fixes on the existing ELITE IPTV Recorder (iptv-recorder repo), plus architectural planning and repo setup for a new Android TV DVR variant (ELITE IPTV DVR).
</original_task>

<work_completed>

## iptv-recorder repo — UI & bug fixes (ui/app.py)

### 1. Saved Channels box height
- File: `ui/app.py` line ~113
- Changed `_fav_wrapper` height from `55` → `120` px
- Was barely showing one channel row; now fits 3–4 before scrolling

### 2. Channel search results height
- File: `ui/app.py` line ~169
- Changed `self.results_frame` height from `130` → `160` px

### 3. EPG "unattached from button" bug — FIXED
- Root cause: `_epg_wrapper` was a direct child of `panel` but not packed at build time. When `_toggle_epg_section` called `.pack()` later, tkinter appended it to the END of panel's pack stack — so the EPG content appeared at the bottom of the window, visually disconnected from the toggle button above it.
- Fix: wrapped both `_epg_hdr` (toggle button) and `_epg_wrapper` (content) inside a shared `_epg_section` container frame. Now toggling packs/unpacks the wrapper INSIDE the section, always directly below the button.
- Also increased EPG wrapper height: `150` → `200` px
- Also updated `_toggle_epg_section()` — changed pack call from `pack(fill="x", padx=15, pady=(0, 6))` to `pack(fill="x", pady=(4, 0))` since padding is now on the section container.

### 4. Default output folder
- File: `ui/app.py` line ~53
- Changed `self.output_dir = os.path.expanduser("~")` → `self.output_dir = config._APP_DIR`
- `_load_settings()` still overrides with user's saved choice — persistent behavior unchanged

### 5. NHL team name search fix
- File: `ui/app.py`, `_render_sports()` method (~line 790)
- Was using `event.get("shortName")` → gave abbreviations like "BUF NYR" that matched nothing in channel search
- Fix: extract `displayName` from `event["competitions"][0]["competitors"][x]["team"]["displayName"]` for each competitor
- Now produces full names like "Buffalo Sabres New York Rangers" which match channel names
- Falls back to old abbreviation-split if competitors data unavailable

### 6. Program Guide auto-expands on channel select
- File: `ui/app.py`, `_select_channel()` method (~line 627)
- Added: `if not self._epg_expanded: self._toggle_epg_section()`
- Triggers for both search result selection and saved channel button clicks

## ELITE IPTV DVR repo — created

- Repo location: `C:\Users\eddyd\Documents\VS Code\ELITE IPTV DVR\`
- Git initialized, 2 commits, clean state
- All PC source files copied: `core/`, `ui/`, `config.py`, `main.py`, `iptv_recorder.py`, `README.md`, `ROADMAP.md`
- `.gitignore` added: excludes `__pycache__`, credentials, favorites, settings, `.ts`/`.mp4` files, `dvr_buffer/`, `recordings/`
- `__pycache__` removed from git tracking

### IMPLEMENTATION.md created
Full architecture document covering:
- Two-repo system overview (PC brain + Android TV thin client)
- Phase 1: PC DVR engine — `core/dvr_manager.py`, FFmpeg segment mode, 30-min segments, 12-segment rolling 6-hour window, dual storage caps (hours + GB)
- All new API endpoints: `/dvr/start`, `/dvr/stop`, `/dvr/segments`, `/dvr/stream/<seg>`, `/dvr/status`, `/recordings`, `/recordings/<file>`
- Phase 2: Android TV app — Kotlin + Jetpack Compose for TV + Retrofit + Media3/ExoPlayer, 6 screens (Pair, Channel Browser, TV Guide, Player, DVR Library, Settings)
- Live DVR playback flow (ConcatenatingMediaSource, segment polling, live edge seek-bar cap)
- Phase 3: Polish (tray mode, UDP auto-discovery, push notifications, storage dashboard)
- Full build order (10 steps)

### CLAUDE.md created
Skill/model guidance:
- Haiku model for read-heavy tasks (large file reads, log scanning, XML layouts)
- Sonnet default for coding/edits
- Skill trigger table: `senior-architect` before new module design, `research:technical` for Android/Kotlin questions, `create-plans` for phase starts, `simplify` post-implementation, `debug-like-expert` for stubborn bugs, `whats-next` for handoffs
- Key rules: IMPLEMENTATION.md first, no business logic in `ui/`, Android is thin client, dual caps always enforced, HTTP range required on all file endpoints

</work_completed>

<work_remaining>

## iptv-recorder repo
- Commit the 6 UI/bug fixes from this session — edits are saved but NOT yet git committed
- Optional future: make PC app run as Windows system tray (discussed, not requested yet)

## ELITE IPTV DVR repo — build order (from IMPLEMENTATION.md)

### Phase 1 — PC DVR Engine (start here)
1. **`core/dvr_manager.py`** — new file
   - `DVRJob` class (channel_id, channel_name, output_dir)
   - FFmpeg segment mode: `-f segment -segment_time 1800 -reset_timestamps 1 seg_%03d.ts`
   - Segment rotation: when seg N+1 starts, delete seg N-12
   - Dual cap enforcement: max hours (default 6) + max GB (default 50)
   - Separate "protected" recordings from auto-deletable buffer segments
   - Methods: `start()`, `stop()`, `get_segments()`, `enforce_caps()`

2. **`core/web_server.py`** — extend existing
   - `POST /dvr/start` — accepts `{channel_id, channel_name}`, starts DVRJob
   - `POST /dvr/stop` — stops active DVRJob
   - `GET /dvr/segments` — returns JSON: `[{filename, duration_secs, size_bytes, index}]`
   - `GET /dvr/stream/<seg>` — serves `.ts` file with HTTP 206 range request support
   - `GET /dvr/status` — returns `{buffer_hours, buffer_gb, cap_hours, cap_gb, active}`
   - `GET /recordings` — lists completed scheduled recordings
   - `GET /recordings/<filename>` — serves completed recording with range support

3. **`config.py`** — add:
   - `DVR_BUFFER_DIR` — default: `_APP_DIR/dvr_buffer`
   - `DVR_MAX_HOURS` — default: 6
   - `DVR_MAX_GB` — default: 50

4. **`ui/dialogs.py`** — add DVR settings to Settings dialog:
   - DVR buffer max hours (spinner)
   - DVR storage cap GB (spinner)
   - DVR buffer folder (browse button)

### Phase 2 — Android TV App
5. Create `android/` directory inside DVR repo, init Android Studio project
   - Language: Kotlin, Min SDK: API 21, Jetpack Compose for TV + Retrofit2 + Media3 ExoPlayer

6. Pair screen → Channel Browser → Player (DVR seek) → TV Guide → DVR Library

### Phase 3 — Polish (lower priority)
- PC tray mode (pystray), Android UDP auto-discovery, SSE push notifications

</work_remaining>

<attempted_approaches>
- No failed approaches this session.
- EPG fix: considered tkinter `grid` layout to allow insertion at arbitrary position — rejected in favor of container frame approach (simpler, no panel refactor needed).
</attempted_approaches>

<critical_context>

## iptv-recorder repo

- **EPG toggle state**: `self._epg_expanded` bool. Always call `_toggle_epg_section()` to expand/collapse — never manipulate `_epg_wrapper` directly.
- **Settings persistence**: `_load_settings()` / `_save_settings()` read/write `settings.json` in `config._APP_DIR`. Only `output_dir` persisted currently.
- **Channel map**: `self.channel_map` = `{name: stream_id}`. FFmpeg URL: `{SERVER_URL}/live/{USERNAME}/{PASSWORD}/{stream_id}.ts`
- **Web server**: Flask on port 8080 in `core/web_server.py`. InstaTunnel in `core/tunnel.py` exposes it publicly — DVR endpoints get remote access for free.

## ELITE IPTV DVR repo

- **ui/app.py has all session bug fixes** — copy was made AFTER fixes, it's current.
- **IMPLEMENTATION.md is the API contract** between PC and Android — read before designing any endpoint.
- **DVR buffer segments are `.ts`** — ExoPlayer plays natively via `ProgressiveMediaSource`. No transcoding.
- **HTTP range requests are required** on all file-serving endpoints — ExoPlayer needs them to seek.
- **Two storage caps always enforced together** — check both on every new segment creation.
- **Protected recordings** (RecordingJob) must never be touched by DVR cleanup. Separate dirs: `dvr_buffer/` vs user `output_dir`.
- **DVRJob should be fully separate from RecordingJob** — different FFmpeg flags, different lifecycle.
- **Android min SDK**: API 21 covers ~95% of Android TV devices. Decide before creating project.

</critical_context>

<current_state>

## iptv-recorder repo
- Branch: `main`, working tree has unsaved (uncommitted) edits to `ui/app.py`
- **Immediate action**: `git add ui/app.py && git commit` to capture session fixes

## ELITE IPTV DVR repo
- Branch: `master` — consider renaming to `main`
- 2 clean commits, no Android code yet
- Next action: open in fresh Claude session, read IMPLEMENTATION.md, start `core/dvr_manager.py`

## Open questions
- DVRJob separate from RecordingJob? (Recommend: yes, separate)
- Android min SDK: API 21 vs 23?
- Auto-discovery: UDP broadcast vs mDNS?
- Tray mode: hide tkinter entirely or keep accessible?

</current_state>
```

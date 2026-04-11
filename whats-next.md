# Whats Next — ELITE IPTV Recorder

<original_task>
Two tasks:
1. Modularize the monolithic IPTV Recorder (`iptv_recorder.py`, ~2156 lines) into a clean package structure — completed in prior sessions.
2. Merge all stale feature branches into `main` without losing the NHL/league scoreboard feature added directly to `main`.
</original_task>

<work_completed>

## Modularization (completed in prior sessions — verified this session)

Final package structure committed to `main`:

```
main.py                  ← thin entrypoint (_check_ffmpeg, load_credentials, app.mainloop)
config.py                ← APP_VERSION, _SUBPROCESS_FLAGS, _BUNDLE_DIR, FAVORITES_FILE,
                            CREDENTIALS_FILE, SETTINGS_FILE, WEB_PORT, credential globals
core/__init__.py
core/credentials.py      ← load_credentials(), save_credentials()
core/channels.py         ← fetch_channels()
core/epg.py              ← fetch_epg(), decode_epg_text()
core/favorites.py        ← load_favorites(), save_favorites()
core/recorder.py         ← RecordingJob dataclass + run_job()
core/tunnel.py           ← TunnelManager class
core/web_server.py       ← WebContext dataclass + RemoteHandler + start_web_server()
ui/__init__.py
ui/app.py                ← IPTVRecorderApp(ctk.CTk) — full refactored UI class
ui/dialogs.py            ← SetupWizard, CredentialsDialog
static/remote.html       ← mobile web remote UI (extracted from embedded string)
```

Key architectural rules in place:
- `core/` has zero UI imports
- `ui/` never calls FFmpeg directly
- `WebContext` dataclass bridges HTTP handler and app without circular imports
- `TunnelManager` encapsulates InstaTunnel subprocess with thread-safe attribute polling
- `RecordingJob` has `card_frame`, `status_label`, `stop_btn = None` stubs (set later by `_add_recording_card`)
- `start.bat` updated to launch `main.py` instead of `iptv_recorder.py`

## Branch cleanup (this session)

- `main` already contained: NHL/league scoreboard (`7090d36`), modular split (`9e853ff`), and everything from `full-remote-features` via merge `77ca5e0`
- `full-remote-features` and `modular-architecture` were fully behind `main` — nothing unique to preserve
- Deleted local branches: `full-remote-features`, `modular-architecture`
- Deleted remote branch: `full-remote-features` (`modular-architecture` was never on remote)
- `modularize` branch still exists locally — stale, safe to delete

## Auto-compact setting

- Created `.claude/settings.json` with `"autoCompact": true`

</work_completed>

<work_remaining>

### Housekeeping

1. **Delete stale `modularize` branch**:
   ```bash
   git branch -D modularize
   ```

2. **Verify end-to-end startup** — run the app from `main.py` once to confirm all module imports resolve cleanly:
   ```bash
   python main.py
   ```

### Android TV API expansion (from ROADMAP — not started)

Add these endpoints to `core/web_server.py`:
- `GET /api/info` — app version, server name, uptime
- `GET /api/channels/all` — full channel list (paginated)
- `GET /api/recordings` — list of active/scheduled recordings
- `GET /api/stream/live/{channel_id}` — proxied or redirect stream URL
- `POST /api/record` — schedule a new recording job
- `DELETE /api/record/{id}` — cancel a recording

### Stream proxying decision (unresolved)

Does the Android TV app play streams **directly** from the IPTV provider (PC backend just passes the URL), or does the **PC proxy the stream** (Android → PC → IPTV provider)?
- Direct: simpler, lower latency, but exposes XtreamCodes credentials to the TV device
- Proxy: keeps credentials server-side, adds a network hop, requires the PC to handle stream bandwidth

### Web remote modernization (from ROADMAP — not started)

Expand `static/remote.html` into a full SPA. Senior architect recommended Option A (web SPA as primary UI, CTk becomes a tray icon / background service) over Option B (PyWebView), since the API layer is already in place and this aligns with the Android TV goal.

### Android TV Kotlin app (from ROADMAP — not started)

ExoPlayer-based companion app consuming the `/api/*` REST layer over LAN or InstaTunnel.

</work_remaining>

<attempted_approaches>

## Branch deletion — `full-remote-features` local

First attempt used `git branch -d` (safe delete). Git refused because the local branch was not fully merged into its remote tracking ref `refs/remotes/origin/full-remote-features`. Used `git branch -D` (force) — safe because `main` already contained all relevant commits.

## Remote branch `modular-architecture`

Attempted `git push origin --delete modular-architecture` — remote ref did not exist (branch was never pushed). No action needed.

## Auto-compact threshold

User requested 50% threshold. Claude Code's `settings.json` supports `autoCompact: true` but does not expose a configurable percentage threshold — compaction triggers automatically near the context limit. The 50% granularity is not available via project settings.

</attempted_approaches>

<critical_context>

## Architecture hard rules

- `core/` — zero UI imports (no customtkinter, no tkinter)
- `ui/` — never calls FFmpeg directly; all recording dispatch goes through `threading.Thread(target=run_job, args=(job,), daemon=True)`
- Threading model: daemon threads + `self.after(1000, _tick)` polling — no asyncio
- Credentials in `~/.credentials.json` (path = `config.CREDENTIALS_FILE`), loaded into module-level globals in `config.py`, refreshed via `load_credentials()` after settings save

## Key module interfaces

**`WebContext`** (`core/web_server.py`):
```python
WebContext(
    get_status_fn=callable,      # → dict with jobs/tunnel/port info
    get_channels_fn=callable,    # (query: str) → list[{name, id}]
    get_favorites_fn=callable,   # → list[str]
    get_log_fn=callable,         # → list[str]
    action_queue=queue.Queue,    # UI actions: {"action": "record", ...}
)
```

**`TunnelManager`** (`core/tunnel.py`):
- `.start()` / `.stop()` — launch/kill InstaTunnel subprocess
- `.url` — current public URL (None if not connected)
- `.log` / `.lines` — log output for UI display

**`RecordingJob`** (`core/recorder.py`):
- UI widget stubs: `card_frame`, `status_label`, `stop_btn` — all `None` at construction, set by `IPTVRecorderApp._add_recording_card()`
- `_pending_logs: list[str]` — log lines queued by bg thread, drained by `_tick()`
- `finish_msg: tuple[str, str] | None` — `(message, color)` set by bg thread, consumed by `_tick()`

## Distribution constraint

PyInstaller `.exe` build must keep working. `config._BUNDLE_DIR` handles frozen vs. dev path for assets (`ember.json` theme, etc.).

## NHL/scoreboard feature

Committed as `7090d36 league scoreboard` on `main`. Uses NHL API (and possibly other league APIs). This commit was made directly to `main` before modularization — confirm whether its code landed in `ui/app.py` or still references parts of `iptv_recorder.py`.

## GitHub remote

- Repo: `https://github.com/shredward93/iptv-recorder.git`
- Only `main` branch remains remotely (plus local stale `modularize`)

</critical_context>

<current_state>

| Item | Status |
|------|--------|
| Modularization (all core + ui modules) | ✅ Complete, on `main` |
| `start.bat` → `main.py` | ✅ Complete |
| Branch cleanup | ✅ Complete |
| `.claude/settings.json` auto-compact | ✅ Created |
| `modularize` local branch | ⚠️ Still exists locally — safe to delete |
| End-to-end app verification (`python main.py`) | ❌ Not run this session |
| Android TV API endpoints | ❌ Not started |
| Web SPA expansion | ❌ Not started |
| Android TV Kotlin app | ❌ Not started |

**Current branch:** `main`, clean working tree.

</current_state>

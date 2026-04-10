# IPTV Recorder — Roadmap

## Frontend Modernization

The current UI is built with customtkinter (CTk). Two options are on the table:

### Option A: Expand the existing web remote into the full UI
The app already runs a local HTTP server with channel, EPG, recording, and favorites APIs.
The plan: make the web UI the primary interface. The desktop process becomes a background
service + system tray icon. Users manage everything in a browser tab (or Electron shell).

**Pros:** Reuses existing web remote code, freely styleable with CSS/React, no new native tooling  
**Cons:** Loses native desktop feel, tray-icon UX needs work, browser tab isn't as snappy

### Option B: PyWebView
Embed a React (or plain HTML/CSS/JS) frontend inside a native window using pywebview.
Python backend exposes a JS bridge or local API. Tkinter is removed entirely.

**Pros:** Native window feel, modern web stack for UI, full CSS control  
**Cons:** pywebview has quirks on macOS, more new tech to wire up than Option A

---

Both options benefit from modularizing the backend first:
```
core/recorder.py      # RecordingJob, FFmpeg logic
core/channels.py      # fetch_channels, EPG
core/favorites.py     # load/save favorites
core/tunnel.py        # InstatTunnel management
core/web_server.py    # HTTP remote + API endpoints
config.py             # constants, credentials loading
ui/app.py             # CTkApp, _build_ui
ui/dialogs.py         # SetupWizard, CredentialsDialog
```

# IPTV Stream Recorder: Project Handoff

## Overview
A lightweight, Python-based GUI application designed to schedule and record raw IPTV video streams. Built specifically to bypass fragile desktop players, this app uses `FFmpeg` to capture live `.ts` streams directly to disk. It features auto-reconnect capabilities to survive stream hiccups and a clean, dark-mode interface built with `customtkinter`. 

## Core Features
* **Live Guide Fetching:** Silently fetches and parses the provider's M3U playlist on launch to populate a searchable channel dropdown, avoiding the need for manual Channel ID lookup.
* **12-Hour Scheduling:** Allows scheduling using standard AM/PM time formatting (e.g., `07:00 PM`).
* **Resilient Recording:** Uses specific FFmpeg flags (`-reconnect`, `-reconnect_at_eof`, etc.) to automatically resume writing to the `.mp4` file if the server drops packets, ensuring no gaps in the broadcast.
* **Cross-Platform UI:** Clean, minimalist dark-mode interface that looks consistent across both Mac and Windows environments.

## System Prerequisites
1.  **Python 3.8+** installed.
2.  **FFmpeg** installed and added to the system's PATH. 
    * *Mac:* `brew install ffmpeg`
    * *Windows:* Download from gyan.dev or use `winget install ffmpeg`
3.  **Storage:** Ensure the active directory (or the path you eventually hardcode for the `output_file`) has plenty of space. Uncompressed live sports can result in massive files, so routing these saves to an external M.2 or dedicated media drive is recommended.
4.  **Network:** For best results, ensure the machine running the script is routing through a stable VPN to prevent ISP throttling during live events.

## Python Dependencies
Install the required libraries via your VS Code terminal:
```bash
pip install customtkinter requests
```

## Project Files

### `iptv_recorder.py`
This is the main application file. Update the `SERVER_URL`, `USERNAME`, and `PASSWORD` constants at the top before running.

```python
import customtkinter as ctk
import subprocess
import threading
import datetime
import time
import requests

# --- YOUR XSTREAM CREDENTIALS ---
SERVER_URL = "http://your_dragtv_server.com:8080" # Replace with your exact server URL
USERNAME = "your_username"                        # Replace with your username
PASSWORD = "your_password"                        # Replace with your password
# --------------------------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class IPTVRecorderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("IPTV Stream Recorder")
        self.geometry("450x400")
        self.resizable(False, False)
        
        self.channel_map = {} # Will store { "Channel Name": "Channel ID" }

        # UI Elements
        self.header = ctk.CTkLabel(self, text="Schedule Recording", font=("Arial", 20, "bold"))
        self.header.pack(pady=(20, 15))

        self.channel_combobox = ctk.CTkComboBox(self, width=300, values=["Loading channels..."])
        self.channel_combobox.pack(pady=10)

        self.time_input = ctk.CTkEntry(self, placeholder_text="Start Time (e.g., 07:00 PM)", width=300)
        self.time_input.pack(pady=10)

        self.duration_input = ctk.CTkEntry(self, placeholder_text="Duration (in minutes)", width=300)
        self.duration_input.pack(pady=10)

        self.status_label = ctk.CTkLabel(self, text="Status: Fetching channel list...", text_color="gray")
        self.status_label.pack(pady=10)

        self.schedule_btn = ctk.CTkButton(self, text="Schedule", command=self.start_scheduling_thread, state="disabled")
        self.schedule_btn.pack(pady=15)

        # Launch the background thread to fetch channels immediately
        threading.Thread(target=self.fetch_channels, daemon=True).start()

    def fetch_channels(self):
        """Fetches the M3U playlist from Xstream and parses names and IDs."""
        m3u_url = f"{SERVER_URL}/get.php?username={USERNAME}&password={PASSWORD}&type=m3u_plus&output=ts"
        
        try:
            response = requests.get(m3u_url, timeout=15)
            lines = response.text.splitlines()
            
            current_name = ""
            for line in lines:
                if line.startswith("#EXTINF"):
                    current_name = line.split(',')[-1].strip()
                elif line.startswith("http") and current_name:
                    channel_id = line.split('/')[-1].replace('.ts', '')
                    self.channel_map[current_name] = channel_id
            
            channel_names = sorted(list(self.channel_map.keys()))
            
            self.channel_combobox.configure(values=channel_names)
            self.channel_combobox.set("Select a Channel")
            self.status_label.configure(text="Status: Channels loaded. Ready.", text_color="#2ecc71")
            self.schedule_btn.configure(state="normal")
            
        except Exception as e:
            self.status_label.configure(text="Status: Failed to load channels. Check credentials/URL.", text_color="red")
            print(f"Error fetching channels: {e}")

    def start_scheduling_thread(self):
        selected_name = self.channel_combobox.get()
        start_time_str = self.time_input.get().strip()
        
        channel_id = self.channel_map.get(selected_name)

        if not channel_id:
            self.status_label.configure(text="Error: Please select a valid channel", text_color="red")
            return

        if not start_time_str:
            self.status_label.configure(text="Error: Please enter a start time", text_color="red")
            return

        try:
            duration_mins = int(self.duration_input.get().strip())
        except ValueError:
            self.status_label.configure(text="Error: Duration must be a number", text_color="red")
            return

        self.status_label.configure(text=f"Scheduled for {start_time_str}", text_color="#2ecc71")
        self.schedule_btn.configure(state="disabled")
        
        thread = threading.Thread(target=self.wait_and_record, args=(channel_id, start_time_str, duration_mins), daemon=True)
        thread.start()

    def wait_and_record(self, channel_id, start_time_str, duration_mins):
        now = datetime.datetime.now()
        
        try:
            start_time = datetime.datetime.strptime(start_time_str, "%I:%M %p").replace(
                year=now.year, month=now.month, day=now.day
            )
        except ValueError:
            self.status_label.configure(text="Error: Use format 07:00 PM", text_color="red")
            self.schedule_btn.configure(state="normal")
            return

        if start_time < now:
            start_time += datetime.timedelta(days=1)

        wait_seconds = (start_time - now).total_seconds()
        
        if wait_seconds > 0:
            time.sleep(wait_seconds)

        self.status_label.configure(text="Status: RECORDING IN PROGRESS", text_color="#e74c3c")
        self.record_stream(channel_id, duration_mins)

    def record_stream(self, channel_id, duration_mins):
        stream_url = f"{SERVER_URL}/live/{USERNAME}/{PASSWORD}/{channel_id}.ts"
        
        date_str = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        output_file = f"Recording_Ch{channel_id}_{date_str}.mp4"

        ffmpeg_cmd = [
            'ffmpeg',
            '-reconnect', '1',
            '-reconnect_at_eof', '1',
            '-reconnect_streamed', '1',
            '-reconnect_delay_max', '2000',
            '-i', stream_url,
            '-t', str(duration_mins * 60),
            '-c', 'copy',
            '-bsf:a', 'aac_adtstoasc',
            output_file
        ]

        try:
            subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.status_label.configure(text="Status: Recording Complete!", text_color="#2ecc71")
        except subprocess.CalledProcessError:
            self.status_label.configure(text="Status: Error during recording", text_color="red")
        finally:
            self.schedule_btn.configure(state="normal")

if __name__ == "__main__":
    app = IPTVRecorderApp()
    app.mainloop()
```

## Optional Enhancements
To add a feature that physically saves the fetched M3U file to the local directory (for use in external media players), inject this method into the `IPTVRecorderApp` class and bind it to a new UI button:

```python
    def save_m3u_file(self, playlist_text):
        """Saves the fetched playlist text as a physical .m3u file"""
        with open("Dragtv_Playlist.m3u", "w", encoding="utf-8") as file:
            file.write(playlist_text)
        self.status_label.configure(text="Playlist saved to folder!", text_color="#2ecc71")
```

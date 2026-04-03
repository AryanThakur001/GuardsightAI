# 🛡️ GuardSight AI — Advanced Security Monitoring System v2.0

A real-time AI-powered CCTV security system built with **YOLOv8**, **OpenCV**, and **Flask**.  
Designed as a capstone project demonstrating computer vision, event-driven architecture, and full-stack web development.

---

## 🚀 Features

| Feature | Description |
|---|---|
| **Loitering Detection** | 3-tier risk escalation (Low → Medium → High) based on dwell time |
| **Unattended Object Detection** | Alerts when bags/backpacks are left without an owner nearby |
| **Restricted Zone Enforcement** | Draw any zone with mouse drag; triggers on intrusion |
| **Weapon Detection** | Optional fine-tuned YOLOv8 model for gun/knife detection |
| **Crowd Density Monitoring** | Alert when person count exceeds a configurable threshold |
| **Email Alerts with Snapshots** | Non-blocking threaded emails with snapshot image attached |
| **Cooldown System** | Prevents alert spam — configurable per-event cooldown |
| **Web Dashboard** | Flask dashboard with charts, filters, pagination, live snapshots |
| **SQLite Audit Log** | Every alert is logged with timestamp, risk level, and snapshot |
| **Rotating Log File** | Console + file logging with 5 MB rotation |
| **Graceful Shutdown** | Cleans up camera, DB, sound on exit (Q key or Ctrl+C) |

---

## 📁 Project Structure

```
guardsight_pro/
├── guardsight_ai.py      ← Main detection engine (run this first)
├── app.py                ← Flask web dashboard
├── download_weapon.py    ← Downloads weapon detection model
├── test_sound.py         ← Tests alarm audio
├── requirements.txt      ← Python dependencies
├── .env.template         ← Copy to .env and fill in email credentials
├── alarm.mp3             ← Alarm sound file
├── yolov8n.pt            ← YOLOv8 general model
├── weapon_model.pt       ← (optional) weapon detection model
├── guardsight.db         ← SQLite database (auto-created)
├── guardsight.log        ← Log file (auto-created)
├── static/
│   └── snapshots/        ← Alert snapshots (auto-created)
└── templates/
    └── dashboard.html    ← Dashboard HTML template
```

---

## ⚙️ Setup & Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Email Alerts (Optional)
```bash
cp .env.template .env
# Edit .env and fill in your Gmail + App Password
```
> 📌 Generate a Gmail App Password at: https://myaccount.google.com/apppasswords

### 3. (Optional) Download Weapon Detection Model
```bash
python download_weapon.py
```

### 4. Test Alarm Sound
```bash
python test_sound.py
```

---

## ▶️ Running the System

### Step 1 — Start the Detection Engine
```bash
python guardsight_ai.py
```
- A live camera window opens with YOLO detections overlaid
- **Drag mouse** to draw a restricted zone
- Press **S** to take a manual snapshot
- Press **Q** to quit cleanly

### Step 2 — Open the Dashboard (separate terminal)
```bash
python app.py
```
Then open http://localhost:5000 in your browser.

---

## 🎛️ Configuration

All settings are in `guardsight_ai.py` under the `CONFIG` dictionary:

```python
CONFIG = {
    "abandon_seconds":   10,   # seconds before unattended bag alert
    "loiter_medium_sec":  5,   # seconds before MEDIUM RISK label
    "loiter_high_sec":   10,   # seconds before HIGH RISK label
    "loiter_alert_sec":  15,   # seconds before email + alarm fires
    "crowd_threshold":    3,   # persons before crowd alert fires
    "alert_cooldown_sec":30,   # minimum gap between same-type alerts
    "proximity_px":     150,   # pixels — how close owner must be to bag
    "camera_id":          0,   # 0 = default webcam, or an RTSP URL
}
```

---

## 🏗️ Architecture

```
Camera Feed (OpenCV)
       │
       ▼
  YOLOv8 Tracking (ultralytics)
       │
       ├──► Loitering Detector
       ├──► Unattended Bag Tracker
       ├──► Restricted Zone Checker
       ├──► Crowd Density Monitor
       └──► (optional) Weapon Detector
                 │
                 ▼
          Alert Manager
         /      |      \
   DB Log   Email    Alarm
  (SQLite)  (SMTP)  (pygame)
                 │
                 ▼
         Flask Dashboard
        (charts, filters,
         snapshots, API)
```

---

## 📡 REST API

The dashboard exposes a JSON API:

| Endpoint | Description |
|---|---|
| `GET /api/alerts` | All alerts (supports `?type=` and `?risk=` filters) |
| `GET /api/stats` | Aggregated stats, hourly trends, by-type/risk counts |

---

## 🛠️ Tech Stack

- **YOLOv8** (Ultralytics) — real-time object detection & tracking
- **OpenCV** — video capture, frame processing, HUD overlay
- **Flask** — web dashboard with Jinja2 templating
- **SQLite** — lightweight audit database
- **pygame** — alarm sound playback
- **Chart.js** — interactive dashboard charts
- **python-dotenv** — secure credential management

---

## 👨‍💻 Author

GuardSight AI Capstone Project  
Computer Science / AI Engineering

# Remote Control for Rural Colleges

A mini project that lets an authenticated user switch electrical/electronic
devices (fan, light, motor, pump, AC, etc.) ON or OFF from a web dashboard,
and view live sensor readings (temperature, humidity, voltage, current) —
all from a distance, over a browser.

- **Backend:** Python (Flask) + SQLite (built into Python — no external DB server)
- **Frontend:** HTML, CSS, JavaScript (Sign Up, Log In, Dashboard, Sensor Monitoring)

---

## 1. Project structure

```
remote_control_project/
├── backend/
│   └── app.py              # Flask server, routes, database logic
├── templates/
│   ├── login.html          # Log in page
│   ├── signup.html         # Sign up page
│   └── dashboard.html       # Dashboard (device control + sensors)
├── static/
│   ├── style.css           # All styling
│   └── script.js           # Dashboard front-end logic (API calls)
├── requirements.txt
└── README.md
```

When the app runs for the first time, it automatically creates a file
`backend/college.db` — this is your database. You do **not** need to
install MySQL, PostgreSQL, XAMPP, or anything else.

---

## 2. Prerequisites

- **Python 3.9+** installed on your computer
  (check with `python --version` or `python3 --version` in a terminal)
- **VS Code** installed
- **VS Code Python extension** (search "Python" by Microsoft in the
  Extensions panel, install it)

---

## 3. Step-by-step setup

### Step 1 — Download / copy the project
Download the `remote_control_project` folder and place it anywhere on your
computer, e.g. `Desktop/remote_control_project`.

### Step 2 — Open the folder in VS Code
1. Open VS Code
2. `File → Open Folder…`
3. Select the `remote_control_project` folder

### Step 3 — Open a terminal inside VS Code
- Menu: `Terminal → New Terminal`
- This opens a terminal already pointed at your project folder

### Step 4 — (Recommended) Create a virtual environment
This keeps this project's packages separate from the rest of your system.

```bash
python -m venv venv
```

Activate it:

- **Windows (PowerShell):**
  ```bash
  venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

You'll see `(venv)` appear at the start of your terminal prompt when it's active.

### Step 5 — Install the required Python packages
```bash
pip install -r requirements.txt
```

This installs **Flask** (the web framework) and **Werkzeug** (used for
secure password hashing). `sqlite3`, the database engine, is already
built into Python, so nothing extra is needed for the database.

### Step 6 — Run the backend server
```bash
cd backend
python app.py
```

You should see output similar to:
```
 * Running on http://127.0.0.1:5000
```

The first time you run it, `college.db` is created automatically with
the required tables (`users`, `devices`, `sensor_logs`) and seeded with
6 sample devices.

### Step 7 — Open the app in your browser
Go to:
```
http://127.0.0.1:5000
```
You'll land on the **Log In** page.

### Step 8 — Create an account and log in
1. Click **"Create an account"**
2. Fill in username, email, password → **Sign Up**
3. You'll be redirected to the **Log In** page — log in with the same credentials
4. You'll land on the **Dashboard**

### Step 9 — Use the dashboard
- **Sensor Monitoring strip** at the top shows temperature, humidity,
  voltage, and current, refreshing automatically every few seconds
  (simulated readings — see note below on connecting real hardware).
- **Connected Devices** grid below shows each device with an ON/OFF
  toggle switch. Click any switch to remotely turn that device on or off.
  The change is saved instantly to the database.

---

## 4. How it works (quick technical overview)

- `backend/app.py` starts a Flask server and exposes:
  - Page routes: `/`, `/signup`, `/login`, `/logout`, `/dashboard`
  - API routes (return JSON, used by `script.js`):
    - `GET  /api/devices` — list all devices and their current status
    - `POST /api/devices/<id>/toggle` — flips a device between ON/OFF
    - `GET  /api/sensors` — returns one simulated live sensor reading
      and logs it to the `sensor_logs` table
- Passwords are never stored in plain text — `werkzeug.security` hashes
  them before saving to the `users` table.
- Login state is kept using Flask's server-side `session`, so the
  dashboard and API routes are protected — visiting `/dashboard` without
  logging in redirects you back to `/login`.
- `static/script.js` polls the API every few seconds using `fetch()`
  and updates the page without reloading it.

---

## 5. Connecting real hardware (optional extension)

Right now, `GET /api/sensors` in `app.py` **simulates** sensor values
with `random.uniform(...)` so the project runs and demos fully without
any physical hardware attached.

To connect real electrical devices/sensors for an actual rural-college
deployment:

1. Use a microcontroller (ESP32 / ESP8266 / Arduino with Wi-Fi shield)
   wired to a relay module (to switch devices) and sensors (DHT11 for
   temperature/humidity, a voltage/current sensor module such as ZMPT101B
   / ACS712).
2. Have the microcontroller periodically `POST` its sensor readings to a
   new endpoint you add in `app.py`, e.g. `/api/sensors/report`.
3. Have the microcontroller poll `GET /api/devices` (or you add a
   dedicated lightweight endpoint) to know when to energize a relay,
   turning the real device ON/OFF.
4. Replace the `random.uniform(...)` lines in `api_get_sensors()` with
   code that reads the latest values reported by the microcontroller
   instead of generating them.

---

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `python: command not found` | Try `python3` instead of `python` |
| `ModuleNotFoundError: No module named 'flask'` | Make sure your virtual environment is activated, then re-run `pip install -r requirements.txt` |
| Port 5000 already in use | Stop other running apps on that port, or change the last line of `app.py` to `app.run(debug=True, port=5001)` |
| Changes to HTML/CSS not showing | Hard refresh the browser (`Ctrl+Shift+R` / `Cmd+Shift+R`) |
| Want to reset all data | Stop the server, delete `backend/college.db`, restart `python app.py` — it will be recreated empty |

---

## 7. Suggested project report sections (for submission)

1. Introduction & Objective
2. Problem Statement (electrical device access/control challenges in rural colleges)
3. System Architecture (Frontend ↔ Flask Backend ↔ SQLite Database ↔ [optional] IoT hardware)
4. Modules: Authentication, Dashboard, Device Control, Sensor Monitoring
5. Technology Stack: Python, Flask, SQLite, HTML/CSS/JavaScript
6. Screenshots (Login, Signup, Dashboard)
7. Future Scope (real hardware integration, SMS/email alerts, role-based access, mobile app)
8. Conclusion

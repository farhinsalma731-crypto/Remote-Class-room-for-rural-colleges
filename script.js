// ---------------------------------------------------------------------
// Remote Control for Rural Colleges — dashboard front-end logic
// Talks to the Flask backend's JSON API:
//   GET  /api/devices              -> list of devices + status
//   POST /api/devices/<id>/toggle  -> flips a device ON/OFF
//   GET  /api/sensors              -> one simulated sensor reading
// ---------------------------------------------------------------------

const SENSOR_META = [
  { key: "temperature", label: "Temperature", unit: "°C" },
  { key: "humidity",    label: "Humidity",    unit: "%"  },
  { key: "voltage",     label: "Voltage",     unit: "V"  },
  { key: "current",     label: "Current",     unit: "A"  },
];

async function fetchDevices() {
  const res = await fetch("/api/devices");
  if (!res.ok) return;
  const devices = await res.json();
  renderDevices(devices);
}

function renderDevices(devices) {
  const grid = document.getElementById("deviceGrid");

  if (!devices.length) {
    grid.innerHTML = '<div class="empty-state">No devices registered yet.</div>';
    return;
  }

  grid.innerHTML = devices.map((d) => {
    const isOn = d.status === "ON";
    return `
      <div class="device-card" data-id="${d.id}">
        <div class="top-row">
          <div>
            <div class="device-type">${d.type}</div>
            <div class="device-name">${d.name}</div>
            <div class="device-location">${d.location}</div>
          </div>
          <div class="status-dot ${isOn ? "on" : "off"}"></div>
        </div>
        <div class="toggle-row">
          <span class="status-label ${isOn ? "on" : "off"}">${isOn ? "RUNNING" : "STOPPED"}</span>
          <div class="switch ${isOn ? "on" : ""}" role="switch" aria-checked="${isOn}" tabindex="0">
            <div class="knob"></div>
          </div>
        </div>
      </div>
    `;
  }).join("");

  // Wire up toggle clicks
  grid.querySelectorAll(".switch").forEach((el) => {
    el.addEventListener("click", () => {
      const card = el.closest(".device-card");
      toggleDevice(card.dataset.id);
    });
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        const card = el.closest(".device-card");
        toggleDevice(card.dataset.id);
      }
    });
  });
}

async function toggleDevice(id) {
  const res = await fetch(`/api/devices/${id}/toggle`, { method: "POST" });
  if (!res.ok) return;
  fetchDevices(); // refresh full list so UI stays in sync
}

async function fetchSensors() {
  const res = await fetch("/api/sensors");
  if (!res.ok) return;
  const reading = await res.json();
  renderSensors(reading);
}

function renderSensors(reading) {
  const strip = document.getElementById("sensorStrip");
  strip.innerHTML = SENSOR_META.map((s) => `
    <div class="sensor-card">
      <div class="label">${s.label}</div>
      <div class="value">${reading[s.key]}<span class="unit">${s.unit}</span></div>
    </div>
  `).join("");
}

// Initial load
fetchDevices();
fetchSensors();

// Poll for fresh data periodically to simulate a live feed
setInterval(fetchSensors, 4000);
setInterval(fetchDevices, 8000);

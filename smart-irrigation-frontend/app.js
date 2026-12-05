const API_BASE = "http://127.0.0.1:8000";
let currentArea = 10;
let rainState = false;
let waterChart = null;

function updateArea(val) {
  currentArea = val;
  document.getElementById("areaLabel").innerText = `${val} m²`;
  fetchDashboard();
}

async function toggleRain() {
  try {
    await fetch(`${API_BASE}/api/rain-toggle`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rain_forecast: !rainState }),
    });
    fetchDashboard();
  } catch (err) {
    console.error("Rain toggle failed:", err);
  }
}

async function resetDemo() {
  try {
    await fetch(`${API_BASE}/api/reset-demo`, { method: "POST" });
    fetchDashboard();
  } catch (err) {
    console.error("Reset failed:", err);
  }
}

function renderChart(history) {
  const labels = history.map((d) => d.day);
  const manualData = history.map((d) => d.manual_water_l);
  const smartData = history.map((d) => d.smart_water_l);

  if (waterChart) {
    waterChart.data.labels = labels;
    waterChart.data.datasets[0].data = manualData;
    waterChart.data.datasets[1].data = smartData;
    waterChart.update("none");
    return;
  }

  const ctx = document.getElementById("waterChart").getContext("2d");
  waterChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: "Manual Fixed Watering (L)",
          data: manualData,
          backgroundColor: "#cbd5e1",
          borderRadius: 6,
        },
        {
          label: "Smart Threshold Irrigation (L)",
          data: smartData,
          backgroundColor: "#059669",
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: { color: "#334155", font: { family: "Plus Jakarta Sans", size: 12, weight: "600" } },
        },
      },
      scales: {
        x: {
          ticks: { color: "#64748b" },
          grid: { display: false },
        },
        y: {
          ticks: { color: "#64748b" },
          grid: { color: "#e2e8f0" },
          title: { display: true, text: "Liters / Hydro-Zone", color: "#64748b" },
        },
      },
    },
  });
}

async function fetchDashboard() {
  try {
    const res = await fetch(`${API_BASE}/api/dashboard?garden_area_sqm=${currentArea}`);
    if (!res.ok) throw new Error("API error");

    const data = await res.json();
    document.getElementById("statusBanner").classList.add("hidden");

    const { live, water_savings, logs, seven_day_history } = data;

    document.getElementById("moistureVal").innerText = `${live.moisture}%`;
    document.getElementById("tempVal").innerText = `${live.temp}°C`;
    document.getElementById("humidityVal").innerText = `${live.humidity}%`;
    document.getElementById("lastUpdated").innerText = `Last telemetry: ${live.timestamp}`;
    document.getElementById("liveWaterMl").innerText = `${water_savings.live_demo_water_dispensed_ml} mL`;

    const bar = document.getElementById("moistureBar");
    const badge = document.getElementById("soilBadge");
    bar.style.width = `${Math.min(100, Math.max(0, live.moisture))}%`;
    badge.innerText = live.soil_condition;

    if (live.soil_condition === "DRY") {
      badge.className = "status-pill dry";
      bar.style.backgroundColor = "#e11d48";
    } else if (live.soil_condition === "WET") {
      badge.className = "status-pill wet";
      bar.style.backgroundColor = "#0284c7";
    } else {
      badge.className = "status-pill optimal";
      bar.style.backgroundColor = "#059669";
    }

    const pumpEl = document.getElementById("pumpStatus");
    pumpEl.innerText = live.pump_status;
    pumpEl.className = live.pump_status === "ON" ? "metric-big pump-active" : "metric-big";

    rainState = live.rain_forecast;
    const rainBtn = document.getElementById("rainBtn");
    rainBtn.innerText = rainState ? "🌧️ Simulate Rain: ON (Paused)" : "☁️ Simulate Rain: OFF";
    rainBtn.classList.toggle("active", rainState);

    document.getElementById("heroSavingsPct").innerText = `${water_savings.savings_percentage}%`;
    document.getElementById("savingsBadge").innerText = `${water_savings.savings_percentage}% Saved`;
    document.getElementById("sensorCount").innerText = `${water_savings.recommended_sensor_nodes} nodes`;
    document.getElementById("savedPerSqm").innerText = `${water_savings.saved_per_sqm_weekly_l} L/m²`;
    document.getElementById("gardenWeekly").innerText = `${water_savings.garden_weekly_saved_l} L`;
    document.getElementById("gardenMonthly").innerText = `${water_savings.garden_monthly_saved_l} L / mo`;

    const logContainer = document.getElementById("logContainer");
    logContainer.innerHTML = logs
      .map(
        (item) => `
        <div class="audit-row">
          <span class="audit-time">${item.time}</span>
          <span>${item.message}</span>
        </div>`
      )
      .join("");

    renderChart(seven_day_history);
  } catch (err) {
    document.getElementById("statusBanner").classList.remove("hidden");
  }
}

fetchDashboard();
setInterval(fetchDashboard, 2000);
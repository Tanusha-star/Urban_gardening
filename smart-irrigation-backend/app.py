# app.py
import math
from datetime import datetime
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from mock_data import get_seven_day_history

app = FastAPI(title="Smart Urban Irrigation API")

# Enable CORS so Person 3's frontend can fetch data from any local port
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Engineering & Area Scaling Constants ---
PUMP_FLOW_RATE_LPS = 0.015       # 15 mL/sec (0.9 L/min) mini submersible pump
ZONE_AREA_SQM = 2.0              # 1 sensor node covers 1 Hydro-Zone = 2.0 sq. meters
DEFAULT_GARDEN_AREA_SQM = 10.0   # Target urban rooftop garden = 10.0 sq. meters (5 zones)
MOISTURE_THRESHOLD_PCT = 35.0    # Auto-irrigate when moisture drops below 35%

# --- In-Memory State ---
state = {
    "live": {
        "moisture": 68.0,
        "temp": 26.5,
        "humidity": 64.0,
        "pump_status": "OFF",
        "soil_condition": "OPTIMAL",
        "rain_forecast": False,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    },
    "live_session_pump_seconds": 0.0,
    "logs": [
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "message": "System initialized. Monitoring Hydro-Zone #1 (2.0 sq.m).",
        }
    ],
}


class TelemetryPayload(BaseModel):
    moisture: float
    temp: float
    humidity: float
    pump_status: str = "OFF"
    pump_duration_sec: float = 0.0


class RainTogglePayload(BaseModel):
    rain_forecast: bool


def classify_soil(moisture: float) -> str:
    if moisture < MOISTURE_THRESHOLD_PCT:
        return "DRY"
    elif moisture <= 70.0:
        return "OPTIMAL"
    return "WET"


def calculate_water_savings(garden_area_sqm: float = DEFAULT_GARDEN_AREA_SQM):
    history = get_seven_day_history()

    # Single Hydro-Zone (2.0 sq.m) weekly totals from mock_data.py
    manual_zone_weekly_l = sum(d["manual_water_l"] for d in history)  # 70.0 L
    smart_zone_weekly_l = sum(d["smart_water_l"] for d in history)    # 24.0 L
    saved_zone_weekly_l = round(manual_zone_weekly_l - smart_zone_weekly_l, 2)  # 46.0 L

    # Area-normalized metrics (per 1 sq. meter)
    saved_per_sqm_weekly_l = round(saved_zone_weekly_l / ZONE_AREA_SQM, 2)  # 23.0 L/sq.m/week
    savings_pct = round((saved_zone_weekly_l / manual_zone_weekly_l) * 100, 1)  # 65.7%

    # Scaling to full urban garden area (e.g., 10 sq.m -> 5 sensor nodes)
    recommended_sensors = math.ceil(garden_area_sqm / ZONE_AREA_SQM)
    garden_weekly_saved_l = round(saved_per_sqm_weekly_l * garden_area_sqm, 1)
    garden_monthly_saved_l = round(garden_weekly_saved_l * 4, 1)

    # Live demo session water dispensed on stage
    live_water_ml = round(state["live_session_pump_seconds"] * PUMP_FLOW_RATE_LPS * 1000, 1)

    return {
        "pump_flow_rate_lps": PUMP_FLOW_RATE_LPS,
        "moisture_threshold_pct": MOISTURE_THRESHOLD_PCT,
        "zone_area_sqm": ZONE_AREA_SQM,
        "zone_manual_weekly_l": manual_zone_weekly_l,
        "zone_smart_weekly_l": smart_zone_weekly_l,
        "zone_saved_weekly_l": saved_zone_weekly_l,
        "saved_per_sqm_weekly_l": saved_per_sqm_weekly_l,
        "savings_percentage": savings_pct,
        "target_garden_area_sqm": garden_area_sqm,
        "recommended_sensor_nodes": recommended_sensors,
        "garden_weekly_saved_l": garden_weekly_saved_l,
        "garden_monthly_saved_l": garden_monthly_saved_l,
        "live_demo_water_dispensed_ml": live_water_ml,
    }


@app.post("/api/telemetry")
def receive_telemetry(data: TelemetryPayload):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    time_short = datetime.now().strftime("%H:%M:%S")

    effective_pump = data.pump_status.upper()

    if state["live"]["rain_forecast"] and effective_pump == "ON":
        effective_pump = "SKIPPED (RAIN)"
    elif effective_pump == "ON":
        added_sec = data.pump_duration_sec if data.pump_duration_sec > 0 else 3.0
        state["live_session_pump_seconds"] += added_sec
        vol_ml = round(added_sec * PUMP_FLOW_RATE_LPS * 1000, 1)
        state["logs"].insert(
            0,
            {
                "time": time_short,
                "message": f"Moisture {round(data.moisture, 1)}% (<35%) -> Pump ON ({vol_ml} mL dispensed)",
            },
        )

    state["live"].update(
        {
            "moisture": round(data.moisture, 1),
            "temp": round(data.temp, 1),
            "humidity": round(data.humidity, 1),
            "pump_status": effective_pump,
            "soil_condition": classify_soil(data.moisture),
            "timestamp": now_str,
        }
    )

    state["logs"] = state["logs"][:15]

    should_run_pump = (not state["live"]["rain_forecast"]) and (
        data.moisture < MOISTURE_THRESHOLD_PCT
    )
    return {
        "status": "ok",
        "command_pump": "ON" if should_run_pump else "OFF",
    }


@app.post("/api/rain-toggle")
def toggle_rain(payload: RainTogglePayload):
    state["live"]["rain_forecast"] = payload.rain_forecast
    time_short = datetime.now().strftime("%H:%M:%S")
    msg = (
        "Rain forecast ENABLED -> Irrigation paused to save water."
        if payload.rain_forecast
        else "Rain forecast CLEARED -> Resuming soil-moisture threshold control."
    )
    state["logs"].insert(0, {"time": time_short, "message": msg})
    state["logs"] = state["logs"][:15]
    return {"status": "ok", "rain_forecast": payload.rain_forecast}


@app.post("/api/reset-demo")
def reset_demo():
    state["live_session_pump_seconds"] = 0.0
    state["logs"].insert(
        0,
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "message": "Demo counter reset to 0 mL.",
        },
    )
    return {"status": "ok", "live_demo_water_dispensed_ml": 0.0}


@app.get("/api/dashboard")
def get_dashboard(
    garden_area_sqm: float = Query(default=DEFAULT_GARDEN_AREA_SQM, gt=0)
):
    return {
        "live": state["live"],
        "water_savings": calculate_water_savings(garden_area_sqm),
        "logs": state["logs"],
        "seven_day_history": get_seven_day_history(),
    }
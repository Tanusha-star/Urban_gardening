# mock_data.py

def get_seven_day_history():
    """
    7-day realistic dataset for 1 Hydro-Zone (2.0 sq. meters).
    Manual gardener baseline: 5 L/sq.m/day * 2 sq.m = 10.0 L/day (70.0 L/week).
    Smart threshold: Irrigates only when moisture < 35% and rain_forecast is False.
    """
    return [
        {
            "day": "Day 1 (Mon)",
            "avg_moisture_pct": 33.2,
            "temp_c": 29.5,
            "manual_water_l": 10.0,
            "smart_water_l": 6.0,
            "pump_triggers": 1,
            "event": "Auto-irrigated (Moisture < 35%)"
        },
        {
            "day": "Day 2 (Tue)",
            "avg_moisture_pct": 54.0,
            "temp_c": 27.0,
            "manual_water_l": 10.0,
            "smart_water_l": 0.0,
            "pump_triggers": 0,
            "event": "Skipped (Soil moisture optimal)"
        },
        {
            "day": "Day 3 (Wed)",
            "avg_moisture_pct": 34.1,
            "temp_c": 30.2,
            "manual_water_l": 10.0,
            "smart_water_l": 6.0,
            "pump_triggers": 1,
            "event": "Auto-irrigated (Warm afternoon drop)"
        },
        {
            "day": "Day 4 (Thu)",
            "avg_moisture_pct": 38.5,
            "temp_c": 24.5,
            "manual_water_l": 10.0,
            "smart_water_l": 0.0,
            "pump_triggers": 0,
            "event": "Skipped (Rain forecast override)"
        },
        {
            "day": "Day 5 (Fri)",
            "avg_moisture_pct": 62.0,
            "temp_c": 25.0,
            "manual_water_l": 10.0,
            "smart_water_l": 0.0,
            "pump_triggers": 0,
            "event": "Skipped (Post-rain retention)"
        },
        {
            "day": "Day 6 (Sat)",
            "avg_moisture_pct": 32.8,
            "temp_c": 29.8,
            "manual_water_l": 10.0,
            "smart_water_l": 6.0,
            "pump_triggers": 1,
            "event": "Auto-irrigated (Moisture < 35%)"
        },
        {
            "day": "Day 7 (Sun)",
            "avg_moisture_pct": 48.0,
            "temp_c": 28.1,
            "manual_water_l": 10.0,
            "smart_water_l": 6.0,
            "pump_triggers": 1,
            "event": "Auto-irrigated (Evening cycle)"
        }
    ]
# serial_bridge.py
import json
import time
import serial
import serial.tools.list_ports
import requests

BACKEND_URL = "http://127.0.0.1:8000/api/telemetry"
BAUD_RATE = 115200


def find_esp32_port():
    """Automatically detects the USB COM port where the ESP32 is plugged in."""
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        desc = (p.description or "").lower()
        if any(tag in desc for tag in ["cp210", "ch340", "usb serial", "uart", "esp32"]):
            return p.device
    return ports[0].device if ports else None


def main():
    print("Searching for ESP32 USB connection...")
    port = find_esp32_port()

    if not port:
        print("No USB serial device found! Plug in the ESP32 and run again.")
        return

    print(f"Connected to {port} at {BAUD_RATE} baud. Forwarding data to {BACKEND_URL}...")

    with serial.Serial(port, BAUD_RATE, timeout=2) as ser:
        time.sleep(2)  # Wait for ESP32 serial reset
        while True:
            try:
                raw_line = ser.readline().decode("utf-8", errors="ignore").strip()
                if not raw_line or not raw_line.startswith("{"):
                    continue

                payload = json.loads(raw_line)
                res = requests.post(BACKEND_URL, json=payload, timeout=2)
                print(f"[SENT] {payload} -> [API] {res.json()}")

            except json.JSONDecodeError:
                print(f"[SKIP] Non-JSON debug line: {raw_line}")
            except requests.RequestException as e:
                print(f"[WARN] Backend not reachable: {e}")
            except KeyboardInterrupt:
                print("\nStopping Serial Bridge.")
                break


if __name__ == "__main__":
    main()
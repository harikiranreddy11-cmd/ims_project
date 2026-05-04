import requests
import concurrent.futures

url = "http://127.0.0.1:8000/signal"
payload = {"component_id": "DATABASE_PRIMARY", "error": "Connection Timeout"}

def send_signal():
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Failed to send: {e}")

print("🚨 Simulating database failure (Sending 50 rapid error signals)...")

with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
    for _ in range(50):
        executor.submit(send_signal)

print("✅ Attack complete! Go check your backend terminal and frontend UI.")
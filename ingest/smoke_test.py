import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

app_id = os.getenv("ADZUNA_APP_ID")
app_key = os.getenv("ADZUNA_APP_KEY")

if not app_id or not app_key:
    raise RuntimeError("Missing ADZUNA_APP_ID / ADZUNA_APP_KEY in .env")

url = "https://api.adzuna.com/v1/api/jobs/gb/search/1"
params = {
    "app_id": app_id,
    "app_key": app_key,
    "results_per_page": 50,
    "what": "software engineer",
    "where": "Manchester",
    "content-type": "application/json",
}

r = requests.get(url, params=params, timeout=30)
r.raise_for_status()
data = r.json()

os.makedirs("data", exist_ok=True)
with open("data/jobs_raw.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Saved: data/jobs_raw.json")
print("Returned keys:", list(data.keys()))
print("Results:", len(data.get("results", [])))



"""Records Woodlands Checkpoint conditions every run.

Saves into the current directory (the `data` branch checkout):
  cameras/YYYY-MM-DD/<camera_id>/<HHMM>.jpg   resized camera snapshot
  log/YYYY-MM-DD.jsonl                        one JSON line per run

Camera data comes from data.gov.sg (no key needed).
Bus arrivals and expressway travel times come from LTA DataMall and are
recorded only when the LTA_ACCOUNT_KEY environment variable is set.
"""
import io
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

from PIL import Image

SGT = timezone(timedelta(hours=8))
WOODLANDS_CAMERAS = {"2701", "2702"}  # Woodlands Causeway / Checkpoint
CHECKPOINT_BUS_STOPS = ["46101", "46109"]  # Woodlands Checkpoint stops (to verify)
LTA_BASE = "https://datamall2.mytransport.sg/ltaodataservice"
UA = {"user-agent": "Mozilla/5.0 (student project; woodlands-checkpoint-recorder)"}


def get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"accept": "application/json", **UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def get_bytes(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read()


def record_cameras(now, entry):
    data = get_json("https://api.data.gov.sg/v1/transport/traffic-images")
    cams = [c for c in data["items"][0]["cameras"] if c["camera_id"] in WOODLANDS_CAMERAS]
    entry["cameras"] = []
    for c in cams:
        path = f"cameras/{now:%Y-%m-%d}/{c['camera_id']}/{now:%H%M}.jpg"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img = Image.open(io.BytesIO(get_bytes(c["image"]))).convert("RGB")
        img.thumbnail((640, 640))
        img.save(path, "JPEG", quality=70)
        entry["cameras"].append({
            "camera_id": c["camera_id"],
            "camera_time": c["timestamp"],
            "location": c["location"],
            "file": path,
        })


def record_lta(entry, key):
    h = {"AccountKey": key}
    entry["bus_arrivals"] = {}
    for stop in CHECKPOINT_BUS_STOPS:
        entry["bus_arrivals"][stop] = get_json(f"{LTA_BASE}/v3/BusArrival?BusStopCode={stop}", h).get("Services", [])
    times = get_json(f"{LTA_BASE}/EstTravelTimes", h).get("value", [])
    entry["bke_travel_times"] = [t for t in times if t.get("Name") == "BKE"]


def main():
    now = datetime.now(SGT)
    entry = {"recorded_at": now.isoformat(), "errors": []}
    try:
        record_cameras(now, entry)
    except Exception as e:  # keep going so one failing source doesn't lose the rest
        entry["errors"].append(f"cameras: {e!r}")
    key = os.environ.get("LTA_ACCOUNT_KEY")
    if key:
        try:
            record_lta(entry, key)
        except Exception as e:
            entry["errors"].append(f"lta: {e!r}")
    os.makedirs("log", exist_ok=True)
    with open(f"log/{now:%Y-%m-%d}.jsonl", "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(json.dumps({k: v for k, v in entry.items() if k != "bus_arrivals"}, indent=1))
    if entry["errors"] and not entry.get("cameras"):
        sys.exit(1)


if __name__ == "__main__":
    main()

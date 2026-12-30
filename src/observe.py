"""Track 5 Day 12 observation logic: read cached JSON, compute readings and alerts."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def load_json(name):
    with open(DATA / name, "r", encoding="utf-8") as f:
        return json.load(f)


# --- Proof 1: Kuwait solar irradiance (Open-Meteo) ---
def kuwait_series():
    d = load_json("openmeteo_kuwait.json")
    h = d["hourly"]
    rows = []
    for i, t in enumerate(h["time"]):
        rows.append({
            "time": t,
            "shortwave_w_m2": h["shortwave_radiation"][i],
            "temp_c": h["temperature_2m"][i],
            "wind_kmh": h["wind_speed_10m"][i],
            "cloud_pct": h["cloud_cover"][i],
        })
    return rows


def kuwait_peak():
    rows = kuwait_series()
    return max(rows, key=lambda r: r["shortwave_w_m2"])


def kuwait_at(hour_iso):
    for r in kuwait_series():
        if r["time"] == hour_iso:
            return r
    raise KeyError(hour_iso)


def kuwait_alert(threshold=250.0):
    return kuwait_peak()["shortwave_w_m2"] < threshold


# --- Proof 2: Bahrain marine (Open-Meteo Marine) ---
def bahrain_series():
    d = load_json("marine_bahrain.json")
    h = d["hourly"]
    rows = []
    for i, t in enumerate(h["time"]):
        rows.append({
            "time": t,
            "wave_m": h["wave_height"][i],
            "period_s": h["wave_period"][i],
            "sst_c": h["sea_surface_temperature"][i],
        })
    return rows


def bahrain_stats():
    rows = bahrain_series()
    return {
        "max_wave_m": max(r["wave_m"] for r in rows),
        "min_sst_c": min(r["sst_c"] for r in rows),
        "max_sst_c": max(r["sst_c"] for r in rows),
        "min_period_s": min(r["period_s"] for r in rows),
        "max_period_s": max(r["period_s"] for r in rows),
        "records": len(rows),
    }


def bahrain_alert(threshold=1.0):
    return bahrain_stats()["max_wave_m"] >= threshold


# --- Proof 3: Monaco coastal flood proxy (NOAA CO-OPS The Battery) ---
def coops_reading():
    d = load_json("coops_battery.json")
    row = d["data"][0]
    return {
        "station": d["metadata"]["id"],
        "name": d["metadata"]["name"],
        "time_utc": row["t"],
        "water_level_m": float(row["v"]),
        "sigma_m": float(row["s"]),
        "quality": row["q"],
    }


def coops_alert(threshold=2.0):
    return coops_reading()["water_level_m"] >= threshold


# --- Discovery log ---
def power_latest_valid():
    """NASA POWER daily data. Values -999 mean missing. Return latest complete day."""
    d = load_json("nasa_power_kuwait.json")
    p = d["properties"]["parameter"]
    out = {}
    for key in ("ALLSKY_SFC_SW_DWN", "T2M", "WS2M"):
        valid = [(day, val) for day, val in p[key].items() if val > -900]
        out[key] = {"latest_valid_day": valid[-1][0], "value": valid[-1][1]}
    return out

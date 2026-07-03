# ============================================================
# Elevation Filler — Google Colab version
# Paste this whole cell into a Colab notebook and run it.
# It will prompt you to upload your .xlsx, fetch elevation
# for every row using DECLATITUDE/DECLONGITUDE, and then
# automatically download the completed file.
# ============================================================

!pip install -q requests openpyxl

import time
import requests
import pandas as pd
from google.colab import files

OPEN_ELEVATION_URL = "https://api.open-elevation.com/api/v1/lookup"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/elevation"
BATCH_SIZE = 100


def fetch_open_elevation(coords):
    elevations = [None] * len(coords)
    for start in range(0, len(coords), BATCH_SIZE):
        chunk = coords[start:start + BATCH_SIZE]
        payload = {"locations": [{"latitude": lat, "longitude": lon} for lat, lon in chunk]}
        try:
            resp = requests.post(OPEN_ELEVATION_URL, json=payload, timeout=30)
            resp.raise_for_status()
            for i, r in enumerate(resp.json()["results"]):
                elevations[start + i] = r.get("elevation")
        except Exception as e:
            print(f"  Open-Elevation batch {start}-{start+len(chunk)} failed: {e}")
        time.sleep(0.5)
    return elevations


def fetch_open_meteo(coords):
    elevations = [None] * len(coords)
    for start in range(0, len(coords), BATCH_SIZE):
        chunk = coords[start:start + BATCH_SIZE]
        lats = ",".join(str(c[0]) for c in chunk)
        lons = ",".join(str(c[1]) for c in chunk)
        try:
            resp = requests.get(OPEN_METEO_URL, params={"latitude": lats, "longitude": lons}, timeout=30)
            resp.raise_for_status()
            for i, v in enumerate(resp.json()["elevation"]):
                elevations[start + i] = v
        except Exception as e:
            print(f"  Open-Meteo batch {start}-{start+len(chunk)} failed: {e}")
        time.sleep(0.5)
    return elevations


# ---- 1. Upload your Excel file ----
print("Please choose your .xlsx file to upload...")
uploaded = files.upload()
in_name = list(uploaded.keys())[0]
out_name = in_name.rsplit(".", 1)[0] + "_FILLED.xlsx"

# ---- 2. Read it ----
df = pd.read_excel(in_name)

required = ["DECLATITUDE", "DECLONGITUDE"]
missing_cols = [c for c in required if c not in df.columns]
if missing_cols:
    raise ValueError(f"Missing required column(s): {missing_cols}")

if "ELEVATION" not in df.columns:
    df["ELEVATION"] = pd.NA
if "ELEVATION_SOURCE" not in df.columns:
    df["ELEVATION_SOURCE"] = pd.NA

# COLLSITE is kept/preserved as-is (it's just the site name/description);
# elevation lookup itself is driven by DECLATITUDE / DECLONGITUDE.
needs_fill = df["ELEVATION"].isna() & df["DECLATITUDE"].notna() & df["DECLONGITUDE"].notna()
idx = df.index[needs_fill].tolist()
coords = list(zip(df.loc[idx, "DECLATITUDE"], df.loc[idx, "DECLONGITUDE"]))
print(f"\nRows needing elevation: {len(idx)} out of {len(df)}")

if idx:
    print("Querying Open-Elevation...")
    elevations = fetch_open_elevation(coords)

    missing_after = [i for i, e in enumerate(elevations) if e is None]
    if missing_after:
        print(f"{len(missing_after)} points missing after Open-Elevation, trying Open-Meteo fallback...")
        fallback_coords = [coords[i] for i in missing_after]
        fallback_elev = fetch_open_meteo(fallback_coords)
        for j, i in enumerate(missing_after):
            if fallback_elev[j] is not None:
                elevations[i] = fallback_elev[j]

    filled = 0
    for row_i, elev in zip(idx, elevations):
        if elev is not None:
            df.at[row_i, "ELEVATION"] = round(float(elev), 1)
            df.at[row_i, "ELEVATION_SOURCE"] = "open-elevation/open-meteo (SRTM-based)"
            filled += 1

    print(f"Filled: {filled} / {len(idx)}. Still missing: {len(idx) - filled}")
else:
    print("No rows needed filling.")

# Rows with no lat/lon at all can't be resolved from coordinates alone;
# COLLSITE text (place names) isn't geocoded here since it's free text
# and not reliable enough for automated coordinate lookup.
no_coords = df["DECLATITUDE"].isna() | df["DECLONGITUDE"].isna()
if no_coords.any():
    print(f"\nNote: {no_coords.sum()} row(s) have no DECLATITUDE/DECLONGITUDE "
          f"and were left blank (COLLSITE alone can't be reliably geocoded).")

# ---- 3. Save and download ----
df.to_excel(out_name, index=False)
print(f"\nSaved: {out_name}")
files.download(out_name)

# Elevation Filler from Latitude and Longitude

A Python script designed for **Google Colab** that automatically retrieves **elevation** values from geographic coordinates stored in an Excel file.

The script prompts the user to upload an Excel workbook, extracts latitude and longitude coordinates, retrieves elevation values using the **Open-Elevation API** with **Open-Meteo** as a fallback, and generates a new Excel file containing the completed elevation data for download.

---

## Features

- Upload an Excel (.xlsx) file directly in Google Colab.
- Reads latitude and longitude from:
  - `DECLATITUDE`
  - `DECLONGITUDE`
- Retrieves elevation using:
  - Open-Elevation API
  - Open-Meteo API (fallback)
- Automatically fills missing elevation values.
- Records the elevation source.
- Downloads a completed Excel file automatically.
- Processes large datasets in batches for improved performance.

---

## Input Requirements

The input Excel file must contain the following columns:

| Column | Required | Description |
|---------|----------|-------------|
| DECLATITUDE | Yes | Latitude in decimal degrees |
| DECLONGITUDE | Yes | Longitude in decimal degrees |
| ELEVATION | No | Will be created if missing |
| ELEVATION_SOURCE | No | Will be created if missing |

---

## Output

The script generates a new Excel file named:

```
OriginalFileName_FILLED.xlsx
```

The output file includes:

- Original data
- Filled **ELEVATION** values
- **ELEVATION_SOURCE** indicating the data source used

---

## How to Use

1. Open the notebook in **Google Colab**.
2. Run the script.
3. Upload your Excel (.xlsx) file when prompted.
4. Wait while the script retrieves elevation values.
5. The completed Excel file will automatically download.

---

## APIs Used

- Open-Elevation API
- Open-Meteo Elevation API (fallback)

---

## Dependencies

The script automatically installs the required packages:

```bash
pip install requests openpyxl
```

Libraries used:

- pandas
- requests
- openpyxl
- google.colab

---

## Typical Applications

This tool is useful for:

- Genebank passport data enrichment
- Plant genetic resources documentation
- Biodiversity databases
- GIS preprocessing
- Ecological datasets
- Research datasets containing geographic coordinates

---

## Notes

- Rows without valid latitude or longitude values are skipped.
- Existing elevation values are preserved.
- Coordinates are processed in batches to improve performance and reduce API load.
- The script does not geocode location names (`COLLSITE`); elevation retrieval is based solely on geographic coordinates.

---

## Author

Developed for automated elevation extraction and passport data quality improvement for georeferenced datasets.

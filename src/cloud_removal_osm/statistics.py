from __future__ import annotations

import csv

import numpy as np

import rasterio

from .config import OUTPUT_ROOT, STATISTICS_PATH

from .dataset import MatchedSample


# ---------------------------------------------------------------------
# Statistics
# ---------------------------------------------------------------------


S1_BAND_NAMES = {
    1: "VV",
    2: "VH",
}

S2_BAND_NAMES = {
    1: "B01 - Coastal aerosol",
    2: "B02 - Blue",
    3: "B03 - Green",
    4: "B04 - Red",
    5: "B05 - Red edge 1",
    6: "B06 - Red edge 2",
    7: "B07 - Red edge 3",
    8: "B08 - NIR",
    9: "B8A - Narrow NIR",
    10: "B09 - Water vapour",
    11: "B10 - Cirrus",
    12: "B11 - SWIR 1",
    13: "B12 - SWIR 2",
}

def calculate_band_statistics(
    data: np.ndarray,
    nodata: float | int | None,
) -> dict[str, float | int]:
    """Calculate descriptive statistics for one raster band."""
    values = data.astype(np.float64).ravel()

    valid_mask = np.isfinite(values)

    if nodata is not None:
        valid_mask &= values != nodata

    valid_values = values[valid_mask]

    if valid_values.size == 0:
        return {
            "valid_pixels": 0,
            "minimum": np.nan,
            "maximum": np.nan,
            "mean": np.nan,
            "standard_deviation": np.nan,
            "p02": np.nan,
            "median": np.nan,
            "p98": np.nan,
        }

    return {
        "valid_pixels": int(valid_values.size),
        "minimum": float(np.min(valid_values)),
        "maximum": float(np.max(valid_values)),
        "mean": float(np.mean(valid_values)),
        "standard_deviation": float(np.std(valid_values)),
        "p02": float(np.percentile(valid_values, 2)),
        "median": float(np.median(valid_values)),
        "p98": float(np.percentile(valid_values, 98)),
    }


def collect_file_statistics(
    sample: MatchedSample,
    sensor_name: str,
    path: Path,
    band_names: dict[int, str],
) -> list[dict[str, object]]:
    """Calculate statistics for every band in one GeoTIFF."""
    rows: list[dict[str, object]] = []

    with rasterio.open(path) as src:
        for band_number in range(1, src.count + 1):
            data = src.read(band_number)
            statistics = calculate_band_statistics(data, src.nodata)

            row: dict[str, object] = {
                "roi_id": sample.key.roi_id,
                "patch_id": sample.key.patch_id,
                "sensor": sensor_name,
                "file": str(path),
                "band_number": band_number,
                "band_name": band_names.get(
                    band_number,
                    f"Band {band_number}",
                ),
                "data_type": src.dtypes[band_number - 1],
            }

            row.update(statistics)
            rows.append(row)

    return rows


def print_statistics_table(
    sensor_name: str,
    rows: list[dict[str, object]],
) -> None:
    """Print a compact statistics table to the terminal."""
    print(f"\n{sensor_name} band statistics")
    print("-" * 105)
    print(
        f"{'Band':<28}"
        f"{'Min':>12}"
        f"{'Max':>12}"
        f"{'Mean':>14}"
        f"{'Std':>14}"
        f"{'P02':>12}"
        f"{'P98':>12}"
    )

    for row in rows:
        print(
            f"{str(row['band_name']):<28}"
            f"{float(row['minimum']):>12.3f}"
            f"{float(row['maximum']):>12.3f}"
            f"{float(row['mean']):>14.3f}"
            f"{float(row['standard_deviation']):>14.3f}"
            f"{float(row['p02']):>12.3f}"
            f"{float(row['p98']):>12.3f}"
        )


def save_statistics_csv(rows: list[dict[str, object]]) -> None:
    """Save all calculated statistics into one CSV file."""
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

    if not rows:
        print("No statistics were produced.")
        return

    fieldnames = list(rows[0].keys())

    with STATISTICS_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nStatistics saved to:\n  {STATISTICS_PATH}")
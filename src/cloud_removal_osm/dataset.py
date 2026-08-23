from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .config import SEN12MS_ROOT


# ---------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------


@dataclass(frozen=True)
class SampleKey:
    """A unique SEN12MS-CR patch identifier."""

    roi_id: int
    patch_id: int

    @property
    def display_name(self) -> str:
        return f"ROI {self.roi_id}, patch {self.patch_id}"

    @property
    def filename_name(self) -> str:
        return f"roi_{self.roi_id}_patch_{self.patch_id}"


@dataclass(frozen=True)
class MatchedSample:
    """Paths belonging to one matched S1/S2/S2-cloudy sample."""

    key: SampleKey
    s1_path: Path
    clear_s2_path: Path
    cloudy_s2_path: Path


# ---------------------------------------------------------------------
# File matching
# ---------------------------------------------------------------------

PATCH_PATTERN = re.compile(
    r"_s(?:1|2|2_cloudy)_(?P<roi>\d+)_p(?P<patch>\d+)\.tif$",
    flags=re.IGNORECASE,
)

def extract_sample_key(path: Path) -> SampleKey:
    """
    Extract ROI and patch numbers from a SEN12MS-CR filename.

    Examples:
        ROIs1868_summer_s1_100_p100.tif
        ROIs1868_summer_s2_100_p100.tif
        ROIs1868_summer_s2_cloudy_100_p100.tif
    """
    match = PATCH_PATTERN.search(path.name)

    if match is None:
        raise ValueError(
            "Could not extract ROI and patch ID from filename: "
            f"{path.name}"
        )

    return SampleKey(
        roi_id=int(match.group("roi")),
        patch_id=int(match.group("patch")),
    )

def index_tif_files(root: Path) -> dict[SampleKey, Path]:
    """Create a mapping from sample key to GeoTIFF path."""
    if not root.exists():
        raise FileNotFoundError(f"Dataset directory does not exist: {root}")

    index: dict[SampleKey, Path] = {}

    for path in sorted(root.rglob("*.tif")):
        try:
            key = extract_sample_key(path)
        except ValueError:
            print(f"Warning: skipped unrecognized filename: {path.name}")
            continue

        if key in index:
            raise RuntimeError(
                f"Duplicate sample key {key} found:\n"
                f"  {index[key]}\n"
                f"  {path}"
            )

        index[key] = path

    if not index:
        raise FileNotFoundError(f"No valid GeoTIFF files found inside: {root}")

    return index



def find_matched_samples(
    season: str = "summer",
) -> list[MatchedSample]:

    season_root = SEN12MS_ROOT / season

    s1_root = season_root / "s1"
    s2_root = season_root / "s2"
    s2_cloudy_root = season_root / "s2_cloudy"

    print(f"Indexing {season} dataset files...")

    s1_index = index_tif_files(s1_root)
    clear_index = index_tif_files(s2_root)
    cloudy_index = index_tif_files(s2_cloudy_root)

    shared_keys = sorted(
        set(s1_index)
        & set(clear_index)
        & set(cloudy_index),
        key=lambda key: (key.roi_id, key.patch_id),
    )

    missing_s1 = (
        set(clear_index) | set(cloudy_index)
    ) - set(s1_index)

    missing_clear = (
        set(s1_index) | set(cloudy_index)
    ) - set(clear_index)

    missing_cloudy = (
        set(s1_index) | set(clear_index)
    ) - set(cloudy_index)

    print("\nDataset index summary")
    print("-" * 60)
    print(f"Season:                    {season}")
    print(f"Sentinel-1 files:          {len(s1_index):,}")
    print(f"Cloud-free S2 files:       {len(clear_index):,}")
    print(f"Cloudy S2 files:           {len(cloudy_index):,}")
    print(f"Complete matched triplets: {len(shared_keys):,}")
    print(f"Keys missing S1:           {len(missing_s1):,}")
    print(f"Keys missing clear S2:     {len(missing_clear):,}")
    print(f"Keys missing cloudy S2:    {len(missing_cloudy):,}")

    if not shared_keys:
        raise RuntimeError(
            f"No complete triplets found for season '{season}'."
        )

    return [
        MatchedSample(
            key=key,
            s1_path=s1_index[key],
            clear_s2_path=clear_index[key],
            cloudy_s2_path=cloudy_index[key],
        )
        for key in shared_keys
    ]
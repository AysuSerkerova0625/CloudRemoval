import numpy as np
import rasterio
from rasterio.io import DatasetReader

from .dataset import MatchedSample

# ---------------------------------------------------------------------
# Metadata verification
# ---------------------------------------------------------------------

def transforms_match(
    first: DatasetReader,
    second: DatasetReader,
    tolerance: float = 1e-9,
) -> bool:
    return bool(
        np.allclose(
            np.asarray(first.transform),
            np.asarray(second.transform),
            atol=tolerance,
            rtol=0,
        )
    )


def bounds_match(
    first: DatasetReader,
    second: DatasetReader,
    tolerance: float = 1e-6,
) -> bool:
    return bool(
        np.allclose(
            np.asarray(first.bounds),
            np.asarray(second.bounds),
            atol=tolerance,
            rtol=0,
        )
    )


def resolutions_match(
    first: DatasetReader,
    second: DatasetReader,
    tolerance: float = 1e-9,
) -> bool:
    return bool(
        np.allclose(
            np.asarray(first.res),
            np.asarray(second.res),
            atol=tolerance,
            rtol=0,
        )
    )


def verify_pair(
    reference: DatasetReader,
    candidate: DatasetReader,
    candidate_name: str,
) -> list[str]:
    """Return descriptions of metadata mismatches."""
    errors: list[str] = []

    if reference.width != candidate.width:
        errors.append(
            f"width differs: {reference.width} != {candidate.width}"
        )

    if reference.height != candidate.height:
        errors.append(
            f"height differs: {reference.height} != {candidate.height}"
        )

    if reference.crs != candidate.crs:
        errors.append(f"CRS differs: {reference.crs} != {candidate.crs}")

    if not transforms_match(reference, candidate):
        errors.append(
            f"transform differs between S1 and {candidate_name}"
        )

    if not bounds_match(reference, candidate):
        errors.append(f"bounds differ between S1 and {candidate_name}")

    if not resolutions_match(reference, candidate):
        errors.append(
            f"resolution differs between S1 and {candidate_name}"
        )

    return errors


def verify_sample_metadata(sample: MatchedSample) -> tuple[bool, list[str]]:
    """
    Verify that one triplet covers the same raster grid.

    S1 is used as the reference.
    """
    errors: list[str] = []

    with (
        rasterio.open(sample.s1_path) as s1,
        rasterio.open(sample.clear_s2_path) as clear,
        rasterio.open(sample.cloudy_s2_path) as cloudy,
    ):
        if s1.count != 2:
            errors.append(
                f"Sentinel-1 expected 2 bands, but found {s1.count}"
            )

        if clear.count != 13:
            errors.append(
                f"Cloud-free Sentinel-2 expected 13 bands, "
                f"but found {clear.count}"
            )

        if cloudy.count != 13:
            errors.append(
                f"Cloudy Sentinel-2 expected 13 bands, "
                f"but found {cloudy.count}"
            )

        errors.extend(verify_pair(s1, clear, "cloud-free S2"))
        errors.extend(verify_pair(s1, cloudy, "cloudy S2"))

    return len(errors) == 0, errors


def print_metadata_verification(sample: MatchedSample) -> bool:
    valid, errors = verify_sample_metadata(sample)

    print(f"\nMetadata check: {sample.key.display_name}")

    if valid:
        print("  PASS: all three files use the same raster grid.")
    else:
        print("  FAIL:")
        for error in errors:
            print(f"    - {error}")

    return valid


from __future__ import annotations

import argparse
import random
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SEN12MS_ROOT = PROJECT_ROOT / "data" / "raw" / "SEN12MS-CR"

VALID_SEASONS = ["spring", "summer", "fall", "winter"]
VALID_TYPES = ["s1", "s2", "s2_cloudy"]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Visualize random SEN12MS-CR samples."
    )

    parser.add_argument(
        "--season",
        choices=["all", *VALID_SEASONS],
        default="summer",
        help="Season to visualize.",
    )

    parser.add_argument(
        "--type",
        choices=VALID_TYPES,
        required=True,
        help="Data type: s1, s2, or s2_cloudy.",
    )

    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Number of random images per season.",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed.",
    )

    return parser.parse_args()


def find_tifs(season: str, data_type: str) -> list[Path]:
    root = SEN12MS_ROOT / season / data_type

    if not root.exists():
        print(f"Skipping {season}: {root} does not exist.")
        return []

    return sorted(root.rglob("*.tif"))


def stretch_single(image: np.ndarray) -> np.ndarray:
    image = image.astype(np.float32)

    low, high = np.percentile(image, [2, 98])

    if high <= low:
        return np.zeros_like(image)

    return np.clip((image - low) / (high - low), 0, 1)


def prepare_rgb(src) -> np.ndarray:
    rgb = src.read([4, 3, 2]).astype(np.float32)

    rgb = np.clip(rgb, 0, 3000)
    rgb /= 3000.0
    rgb = np.power(rgb, 0.8)

    return np.moveaxis(rgb, 0, -1)


def visualize_file(path: Path, data_type: str):
    with rasterio.open(path) as src:
        if data_type == "s1":
            vv = stretch_single(src.read(1))
            vh = stretch_single(src.read(2))

            fig, axes = plt.subplots(1, 2, figsize=(8, 4))

            axes[0].imshow(vv, cmap="gray")
            axes[0].set_title("Sentinel-1 VV")

            axes[1].imshow(vh, cmap="gray")
            axes[1].set_title("Sentinel-1 VH")

            for ax in axes:
                ax.axis("off")

        else:
            rgb = prepare_rgb(src)

            fig, ax = plt.subplots(figsize=(5, 5))
            ax.imshow(rgb)

            title = (
                "Cloud-free Sentinel-2"
                if data_type == "s2"
                else "Cloudy Sentinel-2"
            )

            ax.set_title(title)
            ax.axis("off")

    fig.suptitle(
        f"{path.name}",
        fontsize=10,
    )
    plt.tight_layout()

    # IMPORTANT:
    # Do not call plt.show() here.


def main():
    args = parse_args()

    rng = random.Random(args.seed)

    seasons = (
        VALID_SEASONS
        if args.season == "all"
        else [args.season]
    )

    for season in seasons:
        files = find_tifs(season, args.type)

        if not files:
            continue

        count = min(args.count, len(files))
        selected = rng.sample(files, count)

        print(
            f"\n{season}: visualizing "
            f"{count} random {args.type} images"
        )

        for path in selected:
            print(path)
            visualize_file(path, args.type)

    # All figures have now been created.
    # Open them together.
    plt.show()


if __name__ == "__main__":
    main()
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import rasterio

from .config import FIGURE_ROOT
from .dataset import MatchedSample

# ---------------------------------------------------------------------
# Visualization
# ---------------------------------------------------------------------

def percentile_stretch_single(
    image: np.ndarray,
    lower: float = 2,
    upper: float = 98,
) -> np.ndarray:
    """Stretch one 2D image to the range 0–1."""
    image = image.astype(np.float32)
    finite_values = image[np.isfinite(image)]

    if finite_values.size == 0:
        return np.zeros_like(image, dtype=np.float32)

    low, high = np.percentile(finite_values, [lower, upper])

    if high <= low:
        return np.zeros_like(image, dtype=np.float32)

    stretched = (image - low) / (high - low)
    return np.clip(stretched, 0, 1)


def percentile_stretch_multiband(
    image: np.ndarray,
    lower: float = 2,
    upper: float = 98,
    gamma: float = 0.8,
) -> np.ndarray:
    """Apply one shared stretch to all channels to preserve color balance."""
    image = image.astype(np.float32)
    finite_values = image[np.isfinite(image)]

    if finite_values.size == 0:
        return np.zeros(
            (image.shape[1], image.shape[2], image.shape[0]),
            dtype=np.float32,
        )

    low, high = np.percentile(finite_values, [lower, upper])

    if high <= low:
        stretched = np.zeros_like(image, dtype=np.float32)
    else:
        stretched = np.clip((image - low) / (high - low), 0, 1)

    stretched = np.power(stretched, gamma)
    return np.moveaxis(stretched, 0, -1)

def prepare_original_rgb(
    image: np.ndarray,
    scale: float = 10000.0,
) -> np.ndarray:
    """
    Convert raw Sentinel-2 RGB values to 0–1 with minimal processing.

    Input shape:
        (3, height, width)

    Output shape:
        (height, width, 3)
    """
    image = image.astype(np.float32) / scale
    image = np.clip(image, 0, 1)

    return np.moveaxis(image, 0, -1)

def prepare_true_color(
    image: np.ndarray,
    maximum_reflectance: float = 3000.0,
    gamma: float = 0.8,
) -> np.ndarray:
    """Prepare Sentinel-2 RGB bands for a natural-color display."""
    image = image.astype(np.float32)
    image = np.clip(image, 0, maximum_reflectance)
    image = image / maximum_reflectance
    image = np.power(image, gamma)

    return np.moveaxis(image, 0, -1)


def read_s1_channels(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Read Sentinel-1 bands as VV and VH."""
    with rasterio.open(path) as src:
        if src.count != 2:
            raise ValueError(
                f"Expected two Sentinel-1 bands, found {src.count}: {path}"
            )

        vv = src.read(1)
        vh = src.read(2)

    return (
        percentile_stretch_single(vv),
        percentile_stretch_single(vh),
    )


def read_s2_visualizations(
    path: Path,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    with rasterio.open(path) as src:
        if src.count != 13:
            raise ValueError(
                f"Expected 13 Sentinel-2 bands, found {src.count}: {path}"
            )

        true_color = src.read([4, 3, 2])
        false_color = src.read([8, 4, 3])
        nir = src.read(8)

    return (
        prepare_original_rgb(true_color),
        prepare_true_color(true_color),
        percentile_stretch_multiband(false_color),
        percentile_stretch_single(nir),
    )

def visualize_sample(
    sample: MatchedSample,
    show_figure: bool,
) -> Path:
    """Create and save an exploration figure for one matched triplet."""
    vv, vh = read_s1_channels(sample.s1_path)

    cloudy_original_rgb, cloudy_rgb, cloudy_false_color, cloudy_nir = (
    read_s2_visualizations(sample.cloudy_s2_path)
)

    clear_original_rgb, clear_rgb, clear_false_color, clear_nir = (
        read_s2_visualizations(sample.clear_s2_path)
    )

    figure, axes = plt.subplots(
    nrows=2,
    ncols=5,
    figsize=(17, 7),
)

    figure.suptitle(
        f"SEN12MS-CR — {sample.key.display_name}",
        fontsize=16,
    )

    plots = [
    (axes[0, 0], vv, "Sentinel-1 VV", "gray"),
    (axes[0, 1], vh, "Sentinel-1 VH", "gray"),
    (
        axes[0, 2],
        cloudy_original_rgb,
        "Cloudy S2 — Original RGB\nB04/B03/B02",
        None,
    ),
    (
        axes[0, 3],
        cloudy_rgb,
        "Cloudy S2 — Enhanced RGB\nB04/B03/B02",
        None,
    ),
    (
        axes[0, 4],
        clear_original_rgb,
        "Cloud-free S2 — Original RGB\nB04/B03/B02",
        None,
    ),
    (
        axes[1, 0],
        clear_rgb,
        "Cloud-free S2 — Enhanced RGB\nB04/B03/B02",
        None,
    ),
    (
        axes[1, 1],
        cloudy_false_color,
        "Cloudy S2 — False color\nB08/B04/B03",
        None,
    ),
    (
        axes[1, 2],
        clear_false_color,
        "Cloud-free S2 — False color\nB08/B04/B03",
        None,
    ),
    (
        axes[1, 3],
        cloudy_nir,
        "Cloudy S2 — NIR B08",
        "gray",
    ),
    (
        axes[1, 4],
        clear_nir,
        "Cloud-free S2 — NIR B08",
        "gray",
    ),
]

    for axis, image, title, color_map in plots:
        axis.imshow(image, cmap=color_map)
        axis.set_title(title)
        axis.axis("off")

    plt.tight_layout(rect=(0, 0, 1, 0.95))

    FIGURE_ROOT.mkdir(parents=True, exist_ok=True)
    output_path = FIGURE_ROOT / f"{sample.key.filename_name}.png"

    figure.savefig(
        output_path,
        dpi=180,
        bbox_inches="tight",
    )

    if show_figure:
        manager = plt.get_current_fig_manager()
        try:
            # macOS backend
            manager.window.setGeometry(250, 120, 1400, 800)

        except Exception:
            pass
        plt.show()

    plt.close(figure)

    print(f"Figure saved to:\n  {output_path}")
    return output_path

from __future__ import annotations

import argparse
import random

from cloud_removal_osm.dataset import find_matched_samples
from cloud_removal_osm.metadata import print_metadata_verification
from cloud_removal_osm.statistics import (
    S1_BAND_NAMES,
    S2_BAND_NAMES,
    collect_file_statistics,
    print_statistics_table,
    save_statistics_csv,
)
from cloud_removal_osm.visualization import visualize_sample


def explore_sample(sample, show_figure: bool):
    print("\n" + "=" * 100)
    print(f"Exploring {sample.key.display_name}")
    print("=" * 100)

    if not print_metadata_verification(sample):
        print("Skipping sample because metadata does not match.")
        return []

    all_rows = []

    sensor_configurations = [
        ("Sentinel-1", sample.s1_path, S1_BAND_NAMES),
        (
            "Cloud-free Sentinel-2",
            sample.clear_s2_path,
            S2_BAND_NAMES,
        ),
        (
            "Cloudy Sentinel-2",
            sample.cloudy_s2_path,
            S2_BAND_NAMES,
        ),
    ]

    for sensor_name, path, band_names in sensor_configurations:
        rows = collect_file_statistics(
            sample=sample,
            sensor_name=sensor_name,
            path=path,
            band_names=band_names,
        )

        print_statistics_table(sensor_name, rows)
        all_rows.extend(rows)

    visualize_sample(sample, show_figure=show_figure)

    return all_rows


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Explore matched SEN12MS-CR samples."
    )

    parser.add_argument(
        "--samples",
        type=int,
        default=3,
        help="Number of random samples to explore.",
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed.",
    )

    parser.add_argument(
        "--no-show",
        action="store_true",
        help="Save figures without opening them.",
    )

    return parser.parse_args()


def main():
    arguments = parse_arguments()

    matched_samples = find_matched_samples()

    number_to_select = min(
        arguments.samples,
        len(matched_samples),
    )

    random_generator = random.Random(arguments.seed)

    selected_samples = random_generator.sample(
        matched_samples,
        number_to_select,
    )

    all_statistics = []

    for sample in selected_samples:
        rows = explore_sample(
            sample,
            show_figure=not arguments.no_show,
        )
        all_statistics.extend(rows)

    save_statistics_csv(all_statistics)

    print("\nDataset exploration completed.")


if __name__ == "__main__":
    main()
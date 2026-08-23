# Progress Log

## Environment Setup

- Conda environment created: `cloud-removal`
- Python version: 3.11
- Required geospatial and visualization libraries installed
- Development environment: VS Code on Apple Silicon macOS

## SEN12MS-CR Dataset

- Downloaded the SEN12MS-CR summer subset
- Extracted Sentinel-1, cloudy Sentinel-2, and cloud-free Sentinel-2 data
- Inspected GeoTIFF structure, metadata, bands, CRS, resolution, and spatial bounds
- Verified 33,827 matched Sentinel-1 / cloudy Sentinel-2 / cloud-free Sentinel-2 triplets
- Confirmed that matched samples use the same raster grid
- Explored Sentinel-1 VV and VH channels
- Visualized Sentinel-2 RGB, false-color, and NIR bands
- Calculated basic per-band statistics

## Code Organization

- Modularized dataset exploration code under `src/cloud_removal_osm/`
- Added flexible command-line arguments for dataset exploration
- Added `visualize.py` for visualization by season and data type
- Added support for random and reproducible sample selection
- Added README documentation with setup and usage instructions
- Cleaned unnecessary files from the repository

## Current Stage

Dataset exploration and initial code organization are complete.

## Next Task

Obtain and explore OpenStreetMap (OSM) vector data corresponding to the SEN12MS-CR image locations.
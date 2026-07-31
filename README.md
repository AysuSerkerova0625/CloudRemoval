# Cloud Removal with OSM Conditioning

This repository contains code for exploring and preprocessing the
SEN12MS-CR dataset and preparing OpenStreetMap data for cloud-removal
experiments.

## Dataset

The current experiments use the summer subset of SEN12MS-CR:

- Sentinel-1 SAR
- Cloudy Sentinel-2
- Cloud-free Sentinel-2

The dataset itself is not included in this repository.

## Project structure

- `src/cloud_removal_osm/` — reusable Python modules
- `scripts/` — executable scripts
- `data/` — local datasets, excluded from Git
- `outputs/` — generated figures and statistics
- `notes/` — research notes
- `notebooks/` — exploratory notebooks


The SEN12MS-CR dataset is not included in this repository because of its size.


## Requirements

Create and activate the Conda environment:


``` 
conda env create -f environment.yml
conda activate cloud-removal 
```
The main dependencies are:

* Python
* NumPy
* Rasterio
* Matplotlib

## Dataset location

The extracted summer subset must be stored as:
```
data/raw/SEN12MS-CR/summer/
├── s1/
│   └── ROIs1868_summer_s1/
├── s2/
│   └── ROIs1868_summer_s2/
└── s2_cloudy/
    └── ROIs1868_summer_s2_cloudy/

```

## Run dataset exploration

From the project root, run:

``` 
PYTHONPATH=src python scripts/explore_dataset.py --samples 5
```

This randomly selects five matched samples and opens their visualization windows.

To save the figures without opening windows:

```
PYTHONPATH=src python scripts/explore_dataset.py --samples 5 --no-show
```

To use a different reproducible random selection:

```
PYTHONPATH=src python scripts/explore_dataset.py \
    --samples 5 \
    --seed 100
```

## What the script does

The script:

* matches corresponding Sentinel-1, cloudy Sentinel-2, and cloud-free Sentinel-2 patches;
* reports missing or unmatched files;
* verifies CRS, dimensions, resolution, bounds, and raster transform;
* calculates statistics for every spectral band;
* visualizes Sentinel-1 VV and VH;
* visualizes original and enhanced Sentinel-2 RGB;
* visualizes false-color and near-infrared images;
* saves figures and band statistics.

## Outputs

Generated files are saved under:

```
outputs/dataset_exploration/
├── figures/
└── band_statistics.csv
```
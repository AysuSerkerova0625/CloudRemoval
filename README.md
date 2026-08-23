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

The `explore_dataset.py` script explores randomly selected matched Sentinel-1, cloud-free Sentinel-2, and cloudy Sentinel-2 samples from a selected season.

From the project root, run:

```bash
PYTHONPATH=src python scripts/explore_dataset.py \
    --season summer \
    --samples 5
```

This selects five random matched triplets from the summer subset, verifies their metadata, calculates band statistics, and generates visualization figures.

The script supports:

- `--season` — dataset season: `spring`, `summer`, `fall`, or `winter`
- `--samples` — number of random matched samples to explore
- `--seed` — random seed for reproducible sample selection
- `--no-show` — save figures without opening visualization windows

To process and save the figures without opening them:

```bash
PYTHONPATH=src python scripts/explore_dataset.py \
    --season summer \
    --samples 5 \
    --no-show
```

To use a different reproducible random selection:

```bash
PYTHONPATH=src python scripts/explore_dataset.py \
    --season summer \
    --samples 5 \
    --seed 100
```

The same script can be used for other seasons once their data is available by changing the `--season` argument, for example:

```bash
PYTHONPATH=src python scripts/explore_dataset.py \
    --season winter \
    --samples 5
```



## Visualization

The `visualize.py` script can be used to randomly select and visualize individual Sentinel-1, cloud-free Sentinel-2, or cloudy Sentinel-2 images from a selected season.

The script supports the following arguments:

- `--season` — dataset season: `spring`, `summer`, `fall`, `winter`, or `all`
- `--type` — image type: `s1`, `s2`, or `s2_cloudy`
- `--count` — number of random images to visualize per season
- `--seed` — random seed for reproducible image selection

### Examples

Visualize 5 random cloud-free Sentinel-2 images from the summer subset:

```bash
PYTHONPATH=src python scripts/visualize.py \
    --season summer \
    --type s2 \
    --count 5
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
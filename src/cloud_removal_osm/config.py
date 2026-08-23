from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_ROOT = PROJECT_ROOT / "data" / "raw"

SEN12MS_ROOT = DATA_ROOT / "SEN12MS-CR"

OUTPUT_ROOT = PROJECT_ROOT / "outputs" / "dataset_exploration"
FIGURE_ROOT = OUTPUT_ROOT / "figures"
STATISTICS_PATH = OUTPUT_ROOT / "band_statistics.csv"
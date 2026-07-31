from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_ROOT = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "SEN12MS-CR"
    / "summer"
)

S1_ROOT = DATA_ROOT / "s1"
S2_ROOT = DATA_ROOT / "s2"
S2_CLOUDY_ROOT = DATA_ROOT / "s2_cloudy"

OUTPUT_ROOT = PROJECT_ROOT / "outputs" / "dataset_exploration"
FIGURE_ROOT = OUTPUT_ROOT / "figures"
STATISTICS_PATH = OUTPUT_ROOT / "band_statistics.csv"
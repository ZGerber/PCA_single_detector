# -*- coding: utf-8 -*-

from pathlib import Path

# Project root (repo root when running from src)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Configuration Constants
PROCESSED_DATA_PATH = Path('/home/anna/Machine_Learning_Xmax/data/processed_tree_sample.parquet')
OUTPUT_DATA_PATH = Path('/home/anna/Machine_Learning_Xmax/data/PCA_single_detector_25PC.parquet')
N_COMPONENTS_PCA = 128
WAVEFORM_LENGTH = 128
PLOT_PRINCIPLE_COMPONENTS = 25  # must be square for now
PROTON = 14
IRON = 5626
PRIMARY_UNKNOWN = -1  # sentinel when event primary is not set (e.g. real data)

# DST parquet sample (many events per file)
DST_DATA_PATH = _PROJECT_ROOT / "data" / "tasdcalibev_pass2_161102.noCuts.parquet"
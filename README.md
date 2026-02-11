# PCA single-detector pipeline

Event-level PCA on surface-detector waveforms (FADC0/FADC1, 128 bins) to separate **proton** vs **iron** induced showers. One pipeline for data and MC; parquet input is awkward-format, with an optional `primary` (truth) column for MC.

## Install

From the repo root:

```bash
pip install -e .
```

This installs the package and the **pca-single-detector** and **pca-single-detector-dst** entry points (no `PYTHONPATH` needed).

## Run (entry points)

After installing:

```bash
pca-single-detector path1.parquet [path2.parquet ...]
```

Options: `--no-cuts`, `--n-space-cluster N`, `--n-components N`.

Use the default DST path from config (if set):

```bash
pca-single-detector-dst
```

Or run as a module without installing:

```bash
PYTHONPATH=src python -m PCA_single_detector.run path1.parquet [path2.parquet ...]
```

## Data flow

```
parquet file(s) → load_parquet → list[Event] → (optional cuts) → events_to_waveform_set
    → WaveformSet → global_pca_event_aggregation → EventPCAResult → plot_events_by_primary
```

See **EVENT_PIPELINE.md** for module roles and **PIPELINE_PHYSICS_AND_CODE.md** for physics and code details.

## Parquet schema (awkward)

- **rusdraw.fadc**: per-event waveforms, shape `nofwf × 2 × 128` (index 0 = FADC0, 1 = FADC1).
- **rusdraw.nofwf**: number of waveforms per event.
- **rufptn.nsclust**: optional (for cuts).
- **primary**: optional per-event truth (e.g. 14 = proton, 5626 = iron); MC only.

## Layout

```
src/PCA_single_detector/
  types.py       # Hit, Event, WaveformSet, EventPCAResult
  config.py      # Constants, paths
  load.py        # load_parquet(path) → list[Event]
  events.py      # apply_cuts, events_to_waveform_set
  waveform_pca.py # global_pca_event_aggregation
  plotting.py    # plot_events_by_primary, etc.
  run.py         # Single pipeline script
  run_dst.py     # Wrapper with default DST path
  run_events.py  # Wrapper (pass paths on CLI)
```

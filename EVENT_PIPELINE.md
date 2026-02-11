# Event pipeline: data flow

One pipeline for data and MC. Parquet is always awkward; MC files add an optional `primary` (truth) column.

## Data flow (explicit)

```
parquet file(s)  →  load_parquet  →  list[Event]
                        ↓
              apply_cuts (optional)
                        ↓
              events_to_waveform_set  →  WaveformSet
                        ↓
              global_pca_event_aggregation  →  EventPCAResult
                        ↓
              plot_events_by_primary
```

## Modules and roles

| Module | Role |
|--------|------|
| **types** | Data shapes only: Hit, Event, WaveformSet, EventPCAResult. |
| **load** | `load_parquet(path)` → list[Event]. Reads awkward parquet (rusdraw, rufptn; optional primary). |
| **events** | `apply_cuts(events, n_space_cluster_min)`; `events_to_waveform_set(events, drop_zero)` → WaveformSet. |
| **waveform_pca** | `global_pca_event_aggregation(ws, channel, n_components)` → EventPCAResult. |
| **plotting** | `plot_events_by_primary(event_result, x_feature, y_feature)`. |
| **run** | One script: load → cuts → waveform set → PCA aggregation → plot. |

## Types (`types.py`)

- **Hit** – one SD: `fadc0`, `fadc1` (128-bin arrays).
- **Event** – one shower: `event_id`, `hits` (list of Hit), optional `n_space_cluster`, `primary`, `radius`.
- **WaveformSet** – flat waveforms: `fadc0`, `fadc1`, `event_id`, `primary` (length = number of waveforms).
- **EventPCAResult** – one point per event: `event_id`, `primary`, `features`, `feature_names`, `pca`.

## Parquet schema (awkward)

- **rusdraw.fadc**: per-event waveforms, shape nofwf×2×128 (index 0 = FADC0, 1 = FADC1).
- **rusdraw.nofwf**: number of waveforms.
- **rufptn.nsclust**: optional (for cuts).
- **primary**: optional per-event truth (e.g. 14 proton, 5626 iron); MC only.

## Run

From repo root:

```bash
PYTHONPATH=src python -m PCA_single_detector.run path1.parquet [path2.parquet ...]
```

Options: `--no-cuts`, `--n-space-cluster N`, `--n-components N`.

With no path, `run_dst` uses `config.DST_DATA_PATH`:

```bash
PYTHONPATH=src python -m PCA_single_detector.run_dst
```

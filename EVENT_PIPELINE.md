# Event-centric pipeline (branch: event-refactor)

Data flow is organized around **events**: one event = one shower, with a variable number of detector hits. Each hit has FADC0 and FADC1 waveforms (128 bins).

## Types (`types.py`)

- **Hit** – one detector: `fadc0`, `fadc1` (128-bin arrays).
- **Event** – one event: `event_id`, `hits` (list of Hit), optional `n_space_cluster`, `primary`, `radius`.
- **WaveformSet** – flat lists of waveforms (for PCA): `fadc0`, `fadc1`.
- **PCAResult** – PCA output (for later use).

## Flow (`events.py` + `run_events.py`)

1. **DataFrame → list[Event]**  
   - Real data: `dataframe_to_events(df)` (uses NHits).  
   - MC: `dataframe_to_events_mc(df, primary_id=...)` (infers hits from length).

2. **Cuts (real data)**  
   - `apply_cuts_events(events, n_space_cluster_min=5)` → list[Event].

3. **Events → flat waveforms (for PCA)**  
   - `events_to_waveform_set(events, drop_zero=True)` → WaveformSet.  
   - Use `ws.fadc0` / `ws.fadc1` with existing PCA and plotting.

4. **PCA and plots**  
   - Unchanged: `PCA_single_detector(ws.fadc0)` etc., then plotting.

## Run

From repo root (with `src` on path):

```bash
PYTHONPATH=src python -m PCA_single_detector.run_events
```

## Extending

- **7×7 grid:** Add a function that takes one `Event` and returns a 7×7 array (e.g. centered on max signal), with zeros for empty cells.
- **Per-event analysis:** Keep working with `list[Event]`; only call `events_to_waveform_set` when you need a flat list for PCA.
- **Ignore no-signal counters:** Either don’t add them to `Event.hits` when building events, or use `drop_zero=True` in `events_to_waveform_set` (current behavior).

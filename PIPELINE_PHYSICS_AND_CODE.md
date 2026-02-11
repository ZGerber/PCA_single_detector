# PCA single-detector pipeline: physics and code

This document describes the science goal, the physics context, and the code that implements the analysis from raw waveforms to event-level separation of proton- and iron-induced air showers.

---

## 1. Physics goal and motivation

### 1.1 Cosmic-ray composition

High-energy cosmic rays are mostly atomic nuclei (protons, helium, and heavier nuclei such as nitrogen, silicon, and iron). Knowing the **composition** (relative fractions of different elements) as a function of energy is a central goal of cosmic-ray physics: it constrains sources, propagation, and the transition from Galactic to extragalactic origin.

We cannot detect the primary particle directly. Instead we observe the **extensive air shower**: a cascade of secondary particles produced when the primary hits the atmosphere. The shower is sampled at ground level by an array of **surface detectors (SDs)**. Each SD records the time-dependent signal (waveform) in one or more layers. The **shape and distribution** of these signals depend on the type of primary (e.g. proton vs iron) because:

- **Proton showers** tend to have a more gradual longitudinal development and a smoother lateral distribution.
- **Iron showers** (heavier nucleus) develop faster and can look more “clumpy” in the detector plane, with larger fluctuations from sub-showers.

So the **waveform shape** at each SD, and the **pattern of shapes across SDs in one event**, carry information about the primary. The aim of this pipeline is to use that information to separate proton-induced from iron-induced events.

### 1.2 What we measure: SD waveforms

Each surface detector has two readout channels (e.g. upper and lower layer), each digitized into a fixed number of time bins. In this analysis:

- **FADC0** and **FADC1**: two 128-bin waveforms per detector (one per channel).
- One **event** = one shower = many SDs that fired, each contributing one **hit** (one FADC0 and one FADC1 waveform of length 128).

So the raw data are **high-dimensional**: each hit is a 128-dimensional vector (per channel). We want to reduce this to a lower-dimensional representation that still captures shape information useful for composition, and then **aggregate at the event level** so we can ask: do **events** separate by primary (proton vs iron)?

### 1.3 Why PCA?

- **Dimensionality reduction:** 128 bins per waveform is too many for simple visualization and for many classifiers. PCA finds a small set of orthogonal directions (principal components) in the 128-dimensional space that capture the most variance in the data. The first few components often capture global shape (e.g. overall amplitude, peak position, width).
- **Unsupervised:** We do not need to label individual waveforms; we learn a common basis from all waveforms, then use **event-level labels** (primary from simulation) to see if events separate in the reduced space.
- **Interpretability:** Principal components can be plotted as waveforms (weight vs bin index), so we can relate the new coordinates to physical shape features.

### 1.4 Why “global PCA + per-event aggregation”?

- **Global PCA:** One PCA is fit on **all** waveforms (from many events, both proton and iron). That gives a **single coordinate system**: “PC1”, “PC2”, etc. mean the same thing for every waveform. The basis is mixed (proton + iron + other sources of variance), but the **scores** (coordinates) in that space can still differ systematically between primaries.
- **Per-event aggregation:** The scientific question is “proton vs iron **per event**”. So for each event we:
  1. Project that event’s SD waveforms onto the global PCA.
  2. Summarize the event by simple statistics over those scores (e.g. **mean** and **std** of PC1, PC2, … across the event’s SDs).
- **Event-level space:** Each event becomes **one point** in a low-dimensional feature space (e.g. mean_PC1, mean_PC2, std_PC1, …), with a label **primary** (proton or iron from MC). We then plot or classify in this space to evaluate separation.

This design matches the physics: SD-level waveform analysis, event-level labels, and event-level decision.

---

## 2. Data flow (high level)

1. **Load** raw data (parquet: real data or MC with primary ID) → table/DataFrame or DST awkward array.
2. **Build events** → each row becomes one `Event`: `event_id`, list of `Hit`s (each Hit = FADC0, FADC1), and optional `primary`, `n_space_cluster`, etc.
3. **Cuts** (optional, for real data) → e.g. keep events with `n_space_cluster > 5`.
4. **Flatten to waveform set** → one long list of 128-bin waveforms (per channel), with parallel arrays `event_id` and `primary` so each waveform is tied to its event and primary.
5. **Global PCA** → fit PCA on the waveform matrix; project all waveforms to get PC scores.
6. **Per-event aggregation** → for each event, compute mean and std of the first few PC scores across its SDs → event-level feature vector.
7. **Output** → `EventPCAResult`: one point per event (features + primary), plus the fitted PCA. Plot events in (e.g. mean_PC1, mean_PC2) colored by primary.

---

## 3. Code: types and data structures

**File:** `src/PCA_single_detector/types.py`

All pipeline stages use a small set of dataclasses. No physics or I/O logic lives here—only shapes and names.

| Type | Role |
|------|------|
| **Hit** | One detector: `fadc0`, `fadc1` (each a 128-bin `np.ndarray`). |
| **Event** | One shower: `event_id` (int), `hits` (list of Hit), optional `n_space_cluster`, `primary` (particle ID, e.g. 14 = proton, 5626 = iron), `radius`. |
| **WaveformSet** | Flat list of waveforms for PCA: `fadc0`, `fadc1` (lists of 128-bin arrays), and `event_id`, `primary` (arrays of length = number of waveforms) so each waveform is labeled by event and primary. |
| **PCAResult** | Legacy: fitted PCA + transformed data + optional label. |
| **EventPCAResult** | Event-level PCA output: `event_id`, `primary` (one per event), `features` (e.g. mean/std of PCs), `feature_names`, and the fitted `pca` for projecting new data. |

**Config constants** (`config.py`): `WAVEFORM_LENGTH = 128`, `N_COMPONENTS_PCA = 128` (for full PCA fits), `PROTON = 14`, `IRON = 5626`, `PRIMARY_UNKNOWN = -1` (real data or unlabeled).

---

## 4. Code: loading and events

**File:** `src/PCA_single_detector/load.py`

- **`load_parquet(path)`**  
  - Reads one parquet file with `awkward.from_parquet(path)`. Same schema for data and MC.  
  - Expects **rusdraw.fadc** (nofwf×2×128 per event), **rusdraw.nofwf**, **rufptn.nsclust** (optional).  
  - If present, **primary** (per-event truth, e.g. 14 or 5626) is read; otherwise `Event.primary` is None.  
  - Returns **list[Event]**.

**File:** `src/PCA_single_detector/events.py`

- **`apply_cuts(events, n_space_cluster_min=5)`**  
  - Returns only events with `n_space_cluster > n_space_cluster_min`.

- **`events_to_waveform_set(events, drop_zero=True)`**  
  - Flattens all events to one list of waveforms per channel; each waveform keeps `event_id` and `primary` (or `PRIMARY_UNKNOWN`).  
  - Returns **WaveformSet**.

---

## 5. Code: global PCA and per-event aggregation

**File:** `src/PCA_single_detector/waveform_pca.py`

- **`fit_pca(waveforms, n_components=None)`**  
  - Fits PCA on a list of 128-bin waveforms; returns `(pca, scores)`. For exploratory use.

- **`global_pca_event_aggregation(ws, channel="fadc0", n_components=10)`**  
  - **Input:** WaveformSet (with `event_id` and `primary`).  
  - Stack waveforms for `channel` → matrix X; fit PCA; get scores.  
  - For each event: mean and std of the first `n_components` PC scores → one feature vector per event.  
  - **Output:** EventPCAResult (`event_id`, `primary`, `features`, `feature_names`, `pca`).

---

## 6. Code: plotting

**File:** `src/PCA_single_detector/plotting.py`

- **`plot_events_by_primary(event_result, x_feature="mean_PC1", y_feature="mean_PC2", primary_labels=None)`**  
  - `event_result`: **EventPCAResult** from `global_pca_event_aggregation`.  
  - Plots a 2D scatter: x = `event_result.features[:, xi]`, y = `event_result.features[:, yi]`, where `xi`/`yi` are the indices of `x_feature` and `y_feature` in `event_result.feature_names`.  
  - Points are colored by `event_result.primary` (proton, iron, unknown by default; overridable via `primary_labels`).  
  - Used to visually assess separation of proton vs iron events in the event-level PCA feature space.

Other functions in the same file (e.g. scree plot, component shapes, 3D variance plot) support exploratory waveform-level PCA and are independent of the event-aggregation pipeline.

---

## 7. Code: run script

**File:** `src/PCA_single_detector/run.py`

Single pipeline for data and MC:

1. **Load:** `load_parquet(path)` for each path; merge event lists with unique `event_id`.  
2. **Cuts:** `apply_cuts(events, n_space_cluster_min)` (unless `--no-cuts`).  
3. **Waveform set:** `events_to_waveform_set(events, drop_zero=True)`.  
4. **PCA aggregation:** `global_pca_event_aggregation(ws, channel="fadc0", n_components=10)` (and fadc1).  
5. **Plot:** `plot_events_by_primary(result, "mean_PC1", "mean_PC2")`.

Run from repo root:

```bash
PYTHONPATH=src python -m PCA_single_detector.run path1.parquet [path2.parquet ...]
```

Options: `--no-cuts`, `--n-space-cluster N`, `--n-components N`.  
`run_dst` is a thin wrapper that defaults to `config.DST_DATA_PATH` when no path is given.

---

## 8. Summary diagram

```
Parquet file(s) (awkward; MC may have primary column)
        │
        ▼
  load_parquet → list[Event]   (event_id, hits[], primary if MC)
        │
        ├── Cuts (real data): n_space_cluster > min
        │
        ▼
  events_to_waveform_set(events) → WaveformSet (fadc0, fadc1, event_id, primary)
        │
        ▼
  global_pca_event_aggregation(ws, channel, n_components)
        │
        ├── Fit PCA on all waveforms → common basis
        ├── Project waveforms → PC scores
        ├── Per event: mean & std of first n_components PCs
        │
        ▼
  EventPCAResult (event_id, primary, features, feature_names, pca)
        │
        ▼
  plot_events_by_primary(event_result) → 2D scatter colored by primary
```

---

## 9. File reference

| File | Purpose |
|------|--------|
| `types.py` | Hit, Event, WaveformSet, EventPCAResult. |
| `config.py` | WAVEFORM_LENGTH, N_COMPONENTS_PCA, PROTON, IRON, PRIMARY_UNKNOWN, paths. |
| `load.py` | load_parquet(path) → list[Event]; awkward parquet, optional primary. |
| `events.py` | apply_cuts, events_to_waveform_set. |
| `waveform_pca.py` | fit_pca, global_pca_event_aggregation. |
| `plotting.py` | plot_events_by_primary, variance_plot, component plots. |
| `run.py` | Single pipeline: load → cuts → waveform set → PCA aggregation → plot. |

This document and the code together give a full picture of the physics (why we do global PCA and event-level aggregation), the data structures, and the exact functions and files that implement each step.

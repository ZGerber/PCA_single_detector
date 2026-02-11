#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Single pipeline: load parquet → cuts → waveform set → PCA aggregation → plot.
Install with pip and run: pca-single-detector path1.parquet [path2.parquet ...]
"""

import argparse
from pathlib import Path

from .load import load_parquet
from .events import apply_cuts, events_to_waveform_set
from .waveform_pca import global_pca_event_aggregation
from . import plotting
from .types import Event


def main():
    parser = argparse.ArgumentParser(description="PCA pipeline: parquet → events → PCA → plot by primary")
    parser.add_argument("paths", nargs="+", type=Path, help="Parquet file(s); MC may have 'primary' column")
    parser.add_argument("--no-cuts", action="store_true", help="Skip n_space_cluster cut")
    parser.add_argument("--n-space-cluster", type=int, default=5, metavar="N", help="Keep events with nsclust > N")
    parser.add_argument("--n-components", type=int, default=10, help="Number of PCs for event aggregation")
    args = parser.parse_args()

    # 1. Load: one list[Event] per file; merge with unique event_id
    all_events = []
    for path in args.paths:
        events = load_parquet(path)
        if all_events:
            offset = max(e.event_id for e in all_events) + 1
            events = [_reid(e, offset + i) for i, e in enumerate(events)]
        all_events.extend(events)

    print(f"Loaded {len(all_events)} events from {len(args.paths)} file(s).")

    # 2. Cuts (optional)
    if not args.no_cuts:
        all_events = apply_cuts(all_events, n_space_cluster_min=args.n_space_cluster)
        print(f"After cut (nsclust > {args.n_space_cluster}): {len(all_events)} events.")

    # 3. Flatten to waveform set (one row per SD, with event_id and primary)
    ws = events_to_waveform_set(all_events, drop_zero=True)
    print(f"WaveformSet: {len(ws.fadc0)} waveforms.")

    if len(ws.fadc0) == 0:
        print("No waveforms; nothing to do.")
        return

    # 4. Global PCA + per-event aggregation
    result_fadc0 = global_pca_event_aggregation(ws, channel="fadc0", n_components=args.n_components)
    result_fadc1 = global_pca_event_aggregation(ws, channel="fadc1", n_components=args.n_components)

    # 5. Plot: 2D (mean_PC1 vs mean_PC2) and 3D (mean_PC1, mean_PC2, mean_PC3) by primary
    plotting.plot_events_by_primary(result_fadc0, "mean_PC1", "mean_PC2")
    plotting.plot_events_by_primary(result_fadc1, "mean_PC1", "mean_PC2")
    if args.n_components >= 3:
        plotting.plot_events_by_primary_3d(result_fadc0, "mean_PC1", "mean_PC2", "mean_PC3")
        plotting.plot_events_by_primary_3d(result_fadc1, "mean_PC1", "mean_PC2", "mean_PC3")
    # 6. Feature separation strength (proton vs iron); only when both labels present (e.g. MC)
    plotting.plot_feature_separation_strength(result_fadc0)
    plotting.plot_feature_separation_strength(result_fadc1)


def _reid(ev: Event, new_id: int) -> Event:
    """Return a copy of the event with event_id = new_id."""
    return Event(
        event_id=new_id,
        hits=ev.hits,
        n_space_cluster=ev.n_space_cluster,
        primary=ev.primary,
        radius=ev.radius,
    )


if __name__ == "__main__":
    main()

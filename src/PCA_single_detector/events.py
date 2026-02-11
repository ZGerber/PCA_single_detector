# -*- coding: utf-8 -*-
"""
Events → flat WaveformSet for PCA.
Input is always list[Event] (from load.load_parquet).
"""

import numpy as np

from . import config
from .types import Event, WaveformSet


def apply_cuts(events: list[Event], n_space_cluster_min: int = 5) -> list[Event]:
    """Keep events with n_space_cluster > n_space_cluster_min (skip if nsclust missing)."""
    return [
        e for e in events
        if e.n_space_cluster is not None and e.n_space_cluster > n_space_cluster_min
    ]


def events_to_waveform_set(events: list[Event], drop_zero: bool = True) -> WaveformSet:
    """
    Flatten all events to one list of waveforms per channel.
    Each waveform keeps its event_id and primary (for later PCA aggregation).
    """
    fadc0 = []
    fadc1 = []
    event_ids = []
    primaries = []
    for ev in events:
        for hit in ev.hits:
            a0, a1 = hit.fadc0, hit.fadc1
            if drop_zero and np.sum(a0) == 0 and np.sum(a1) == 0:
                continue
            fadc0.append(a0)
            fadc1.append(a1)
            event_ids.append(ev.event_id)
            primaries.append(ev.primary if ev.primary is not None else config.PRIMARY_UNKNOWN)

    return WaveformSet(
        fadc0=fadc0,
        fadc1=fadc1,
        event_id=np.array(event_ids, dtype=np.int64),
        primary=np.array(primaries, dtype=np.int64),
    )

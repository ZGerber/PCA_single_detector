# -*- coding: utf-8 -*-
"""
Event-centric loading and conversion.
Build Event list from DataFrame; convert events to flat WaveformSet for PCA.
"""

import numpy as np
import pandas as pd

import config
from .types import Event, Hit, WaveformSet


def dataframe_to_events(
    df: pd.DataFrame,
    waveform_length: int | None = None,
) -> list[Event]:
    """
    Build list[Event] from a DataFrame that has NHits (real data).
    Each event has one row; FADC0/FADC1 are concatenated waveforms for all hits.
    """
    wlen = waveform_length or config.WAVEFORM_LENGTH
    events: list[Event] = []
    n_space_cluster = df["NSpaceCluster"].values if "NSpaceCluster" in df.columns else None

    for ev_idx in range(len(df)):
        n_hits = int(df["NHits"].iloc[ev_idx])
        raw_fadc0 = np.asarray(df["FADC0"].iloc[ev_idx])
        raw_fadc1 = np.asarray(df["FADC1"].iloc[ev_idx])
        hits: list[Hit] = []
        for hit_idx in range(n_hits):
            start = hit_idx * wlen
            end = (hit_idx + 1) * wlen
            h = Hit(
                fadc0=raw_fadc0[start:end].copy(),
                fadc1=raw_fadc1[start:end].copy(),
            )
            hits.append(h)
        nsc = int(n_space_cluster[ev_idx]) if n_space_cluster is not None else None
        events.append(
            Event(
                event_id=ev_idx,
                hits=hits,
                n_space_cluster=nsc,
                primary=None,
                radius=None,
            )
        )
    return events


def dataframe_to_events_mc(
    df: pd.DataFrame,
    waveform_length: int | None = None,
    primary_id: int | None = None,
) -> list[Event]:
    """
    Build list[Event] from MC DataFrame (no NHits).
    Number of hits per event = len(FADC0) // waveform_length.
    """
    wlen = waveform_length or config.WAVEFORM_LENGTH
    events: list[Event] = []
    radius_col = df["radius"].values if "radius" in df.columns else None

    for ev_idx in range(len(df)):
        raw_fadc0 = np.asarray(df["FADC0"].iloc[ev_idx])
        raw_fadc1 = np.asarray(df["FADC1"].iloc[ev_idx])
        n_hits = len(raw_fadc0) // wlen
        hits = []
        for hit_idx in range(n_hits):
            start = hit_idx * wlen
            end = (hit_idx + 1) * wlen
            hits.append(
                Hit(
                    fadc0=raw_fadc0[start:end].copy(),
                    fadc1=raw_fadc1[start:end].copy(),
                )
            )
        rad = radius_col[ev_idx] if radius_col is not None else None
        events.append(
            Event(
                event_id=ev_idx,
                hits=hits,
                n_space_cluster=None,
                primary=primary_id,
                radius=rad,
            )
        )
    return events


def apply_cuts_events(
    events: list[Event],
    n_space_cluster_min: int = 5,
) -> list[Event]:
    """Keep only events with n_space_cluster > n_space_cluster_min (real data)."""
    return [
        e for e in events
        if e.n_space_cluster is not None and e.n_space_cluster > n_space_cluster_min
    ]


def events_to_waveform_set(
    events: list[Event],
    drop_zero: bool = True,
) -> WaveformSet:
    """
    Flatten all events into one list of 128-bin waveforms per channel.
    For PCA we need a flat list; event identity is lost here (use per-event
    analysis if you need it).
    """
    fadc0: list[np.ndarray] = []
    fadc1: list[np.ndarray] = []
    for ev in events:
        for hit in ev.hits:
            a0 = hit.fadc0
            a1 = hit.fadc1
            if drop_zero and (np.sum(a0) == 0 and np.sum(a1) == 0):
                continue
            fadc0.append(a0)
            fadc1.append(a1)
    return WaveformSet(fadc0=fadc0, fadc1=fadc1)

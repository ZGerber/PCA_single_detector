# -*- coding: utf-8 -*-
"""
Event-centric data types for the PCA pipeline.
Each type describes the shape of data at one stage; no logic here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from sklearn.decomposition import PCA


@dataclass
class Hit:
    """One detector hit: 128-bin waveforms for FADC0 and FADC1 (one layer each)."""
    fadc0: np.ndarray  # shape (128,) or (n_windows * 128,)
    fadc1: np.ndarray


@dataclass
class Event:
    """
    One event (e.g. one shower): event-level metadata + list of hits.
    All SDs identified as part of the event are in hits (variable length).
    """
    event_id: int
    hits: list[Hit]
    n_space_cluster: int | None = None  # from real data; None for MC
    primary: int | None = None           # particle ID for MC (e.g. 14 proton, 5626 iron)
    radius: np.ndarray | list | None = None  # per-hit or per-event radius for MC


@dataclass
class WaveformSet:
    """
    Flat list of 128-bin waveforms (for PCA input). Built from many events.
    When built from list[Event], event_id and primary (length = len(fadc0))
    label each waveform for global PCA + per-event aggregation.
    """
    fadc0: list[np.ndarray]
    fadc1: list[np.ndarray]
    event_id: np.ndarray | None = None   # shape (n_waveforms,); which event each waveform belongs to
    primary: np.ndarray | None = None   # shape (n_waveforms,); primary particle ID (e.g. 14 proton, 5626 iron)


@dataclass
class PCAResult:
    """Result of PCA: fitted model + transformed data + optional label."""
    pca: PCA
    transformed: np.ndarray
    label: str = ""


@dataclass
class EventPCAResult:
    """
    Event-level summary of global PCA: one point per event in feature space.
    Used for proton vs iron separation (color by primary).
    """
    event_id: np.ndarray       # shape (n_events,)
    primary: np.ndarray | None  # shape (n_events,); None if unlabeled
    features: np.ndarray       # shape (n_events, n_features), e.g. mean PC1, std PC1, mean PC2, ...
    feature_names: list[str]   # e.g. ["mean_PC1", "std_PC1", "mean_PC2", ...]
    pca: "PCA"                 # the fitted global PCA (for projecting new data)

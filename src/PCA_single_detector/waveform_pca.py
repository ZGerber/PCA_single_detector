# -*- coding: utf-8 -*-
"""
Global PCA on all waveforms, then per-event summary (mean and std of PC scores).
Output: one feature vector per event, for proton vs iron separation.
"""

import numpy as np
from sklearn.decomposition import PCA

from . import config
from .types import EventPCAResult, WaveformSet


def fit_pca(waveforms: list, n_components: int | None = None) -> tuple[PCA, np.ndarray]:
    """Fit PCA on waveform array; return (fitted PCA, transformed scores)."""
    X = np.array(waveforms, dtype=np.float64)
    n = n_components or min(config.N_COMPONENTS_PCA, X.shape[0], X.shape[1])
    pca = PCA(n_components=n)
    scores = pca.fit_transform(X)
    return pca, scores


def global_pca_event_aggregation(
    ws: WaveformSet,
    channel: str = "fadc0",
    n_components: int = 10,
) -> EventPCAResult:
    """
    Fit one PCA on all waveforms, then for each event take mean and std
    of the first n_components PC scores. Result: one point per event.
    """
    waveforms = getattr(ws, channel)
    X = np.array(waveforms, dtype=np.float64)
    n_components = min(n_components, X.shape[0], X.shape[1])
    pca = PCA(n_components=n_components)
    scores = pca.fit_transform(X)

    event_ids = ws.event_id
    primaries = ws.primary

    unique_ev, ev_inverse = np.unique(event_ids, return_inverse=True)
    n_events = len(unique_ev)
    n_feat = 2 * n_components
    features = np.zeros((n_events, n_feat), dtype=np.float64)
    feature_names = [f"mean_PC{k+1}" for k in range(n_components)] + [f"std_PC{k+1}" for k in range(n_components)]
    event_primary = np.full(n_events, config.PRIMARY_UNKNOWN, dtype=np.int64)

    for i, ev in enumerate(unique_ev):
        mask = ev_inverse == i
        event_primary[i] = primaries[mask][0]
        for k in range(n_components):
            col = scores[mask, k]
            features[i, 2 * k] = np.mean(col)
            features[i, 2 * k + 1] = np.std(col) if col.size > 1 else 0.0

    return EventPCAResult(
        event_id=unique_ev,
        primary=event_primary,
        features=features,
        feature_names=feature_names,
        pca=pca,
    )

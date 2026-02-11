# -*- coding: utf-8 -*-
"""
Load parquet (awkward) → list[Event].
Same schema for data and MC; MC files have an extra "primary" (truth) column.
"""

from pathlib import Path

import numpy as np
import awkward as ak

from .types import Event, Hit


def load_parquet(path: Path | str) -> list[Event]:
    """
    Read one parquet file and return list[Event].
    Expects awkward-style columns:
      - rusdraw.fadc: waveforms per event (nofwf x 2 x 128); index 0 = FADC0, 1 = FADC1
      - rusdraw.nofwf: number of waveforms
      - rufptn.nsclust: optional (for cuts)
      - primary: optional per-event truth (e.g. 14 proton, 5626 iron); MC only
    """
    path = Path(path)
    table = ak.from_parquet(path)
    n_events = len(table)
    has_primary = "primary" in table.fields

    events = []
    for i in range(n_events):
        rd = table["rusdraw"][i]
        rp = table["rufptn"][i] if "rufptn" in table.fields else None

        if rd is None:
            events.append(_event(i, [], None, None))
            continue

        nofwf_val = ak.to_list(rd["nofwf"])
        nofwf = int(nofwf_val[0] if isinstance(nofwf_val, list) else nofwf_val)
        if nofwf == 0:
            nsc = _nsclust(rp)
            primary = table["primary"][i] if has_primary else None
            events.append(_event(i, [], nsc, primary))
            continue

        fadc = rd["fadc"]
        hits = []
        for j in range(nofwf):
            a0 = np.asarray(ak.to_numpy(fadc[j][0]), dtype=np.float64)
            a1 = np.asarray(ak.to_numpy(fadc[j][1]), dtype=np.float64)
            hits.append(Hit(fadc0=a0, fadc1=a1))

        nsc = _nsclust(rp)
        primary = int(table["primary"][i]) if has_primary else None
        events.append(_event(i, hits, nsc, primary))

    return events


def _nsclust(rufptn) -> int | None:
    """One event's nsclust from rufptn; None if missing."""
    if rufptn is None:
        return None
    val = getattr(rufptn, "nsclust", None)
    if val is None:
        return None
    lst = ak.to_list(val)
    if lst is None:
        return None
    if isinstance(lst, list):
        return int(lst[0]) if lst else None
    return int(lst)


def _event(event_id: int, hits: list[Hit], n_space_cluster: int | None, primary: int | None) -> Event:
    return Event(
        event_id=event_id,
        hits=hits,
        n_space_cluster=n_space_cluster,
        primary=primary,
        radius=None,
    )

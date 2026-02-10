#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run pipeline using event-centric data: load -> events -> cuts -> waveform set -> PCA -> plot.
This script shows the flow: we work with list[Event] until we need flat arrays for PCA.
"""

import config
from get_data import iron_data, parquet_file, proton_data

from .events import (
    apply_cuts_events,
    dataframe_to_events,
    dataframe_to_events_mc,
    events_to_waveform_set,
)
from waveform_pca import PCA_single_detector
from plotting import (
    upper_and_lower_waveform_PCA_visualization,
    variance_plot,
)

# --- 1) Real data: DataFrame -> Events -> Cuts -> WaveformSet
raw_events = dataframe_to_events(parquet_file)
events_real = apply_cuts_events(raw_events, n_space_cluster_min=5)
ws_real = events_to_waveform_set(events_real, drop_zero=True)
print(f"Real data: {len(events_real)} events -> {len(ws_real.fadc0)} waveforms.")

# --- 2) MC: DataFrame -> Events -> WaveformSet (no NHits cut for MC)
events_proton = dataframe_to_events_mc(proton_data, primary_id=config.PROTON)
events_iron = dataframe_to_events_mc(iron_data, primary_id=config.IRON)
ws_proton = events_to_waveform_set(events_proton, drop_zero=True)
ws_iron = events_to_waveform_set(events_iron, drop_zero=True)
print(f"Proton: {len(events_proton)} events -> {len(ws_proton.fadc0)} waveforms.")
print(f"Iron: {len(events_iron)} events -> {len(ws_iron.fadc0)} waveforms.")

# --- 3) PCA (unchanged: flat list of 128-bin arrays)
Ppca_fadc0, transformed_Ppca_fadc0 = PCA_single_detector(ws_proton.fadc0)
Ppca_fadc1, transformed_Ppca_fadc1 = PCA_single_detector(ws_proton.fadc1)
Ipca_fadc0, transformed_Ipca_fadc0 = PCA_single_detector(ws_iron.fadc0)
Ipca_fadc1, transformed_Ipca_fadc1 = PCA_single_detector(ws_iron.fadc1)

# --- 4) Plot
upper_and_lower_waveform_PCA_visualization(Ppca_fadc0, Ppca_fadc1, "Proton FADC", "blue")
upper_and_lower_waveform_PCA_visualization(Ipca_fadc0, Ipca_fadc1, "Iron FADC", "r")
variance_plot(transformed_Ppca_fadc0, "proton fadc0", "red")
variance_plot(transformed_Ipca_fadc0, "iron fadc0", "blue")
variance_plot(transformed_Ppca_fadc1, "proton fadc1", "red")
variance_plot(transformed_Ipca_fadc1, "iron fadc1", "blue")

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#Scree plot and PC visualization
#may want to add a comparison between multiple PCAs (probably a different script that
#   uses the ones before this)

"""Need to simplify these to make a single def more versatile"""

# Importing
import matplotlib.pyplot as plt
import numpy as np
from .config import PLOT_PRINCIPLE_COMPONENTS as NumPC

#Plot of a single PCA: Scree plot and visualization of the first 25 PCs
def waveform_PCA_visualization(pca, label, color):
    
    # Make Scree plot (FADC0)
    fig, ax = plt.subplots()
    x = np.arange(1, pca.n_components_+1)
    ax.bar(x, pca.explained_variance_ratio_, align="center", color='darkorange', alpha=0.6)
    ax.set_title(label+' Scree Plot')
    ax.set_xlabel('n-th component')
    ax.set_ylabel('Explained variance ratio (per component)', color='darkorange')
    ax.set_ylim(0, 1.05)
    ax.grid()

    ax2 = ax.twinx()
    ax2.plot(x, np.cumsum(pca.explained_variance_ratio_), color=color, lw=2)
    ax2.set_ylabel('Explained variance ratio (cumulative)', color=color)
    ax2.axline((0,1),(200,1), linewidth = 0.5, color='black')
    ax2.set_ylim(0, 1.05);
    ax2.set_xlim(0,25);
    plt.show()

    # Visualize the first 25 PCs
    fig, ax = plt.subplots(int(np.sqrt(NumPC)), int(np.sqrt(NumPC)), figsize=(10, 10),sharey=True, constrained_layout=True)
    for i, ax_this in enumerate(ax.flat):
        ax_this.axhline(0,c='k',linewidth=0.5,alpha=0.5)
        ax_this.plot(pca.components_[i], c=color)
        #ax_this.axes.get_yaxis().set_visible(False)
        ax_this.axes.get_xaxis().set_visible(False)
        ax_this.set_ylim(-0.5,0.5)
        ax_this.set_xlim(0,128)
        ax_this.set_title(f"PC{i+1}")
    #fig.suptitle(label+f" Principle Components\n From {len(extract.fadc0_singdec)} detector waveforms") #need to figure out how to make this data specific
    fig.suptitle(label+" Principle Components")
    plt.show()


#Plots upper and lower trace single PCA together for one dataset
#!!!techincally, I could combine all the definitions together, but that's a clean up thing for later.
def upper_and_lower_waveform_PCA_visualization(upper_pca, lower_pca, label, color):
    # Visualize the first 25 PCs
    fig, ax = plt.subplots(int(np.sqrt(NumPC)), int(np.sqrt(NumPC)), figsize=(10, 10),sharey=True, constrained_layout=True)
    for i, ax_this in enumerate(ax.flat):
        ax_this.axhline(0,c='k',linewidth=0.5,alpha=0.5)
        ax_this.plot(upper_pca.components_[i], c=color,label='Upper')
        ax_this.plot(lower_pca.components_[i], c='k',label='Lower')
        #ax_this.axes.get_yaxis().set_visible(False)
        ax_this.axes.get_xaxis().set_visible(False)
        ax_this.set_ylim(-0.5,0.5)
        ax_this.set_xlim(0,128)
        ax_this.set_title(f"PC{i}")
    handles, labels = ax_this.get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper left')
    fig.suptitle(label+" Principle Components\n")
    plt.show()
    
#Plotting 2 different PCA for comparison
def PCA_comparisons(pca1, pca2, ID1, ID2, label, color1, color2):
    fig, ax = plt.subplots(int(np.sqrt(NumPC)), int(np.sqrt(NumPC)), figsize=(10, 10),sharey=True, constrained_layout=True)
    for i, ax_this in enumerate(ax.flat):
        ax_this.axhline(0,c='k',linewidth=0.5,alpha=0.5)
        ax_this.plot(pca2.components_[i], c=color2,label=ID2)
        ax_this.plot(pca1.components_[i], c=color1,label=ID1)
        ax_this.axes.get_xaxis().set_visible(False)
        ax_this.set_ylim(-0.5,0.5)
        ax_this.set_xlim(0,128)
        ax_this.set_title(f"PC{i}")
    handles, labels = ax_this.get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper left')
    fig.suptitle(label+" Principle Components")
    plt.show()

#Plotting 3 PCA for comparison
def PCA3_comparisons(pca1, pca2, pca3,label):
    fig, ax = plt.subplots(int(np.sqrt(NumPC)), int(np.sqrt(NumPC)), figsize=(10, 10),sharey=True, constrained_layout=True)
    for i, ax_this in enumerate(ax.flat):
        ax_this.axhline(0,c='k',linewidth=0.5,alpha=0.5)
        ax_this.plot(pca1.components_[i], c='k',label='General')
        ax_this.plot(pca2.components_[i], c='red',label="Proton")
        ax_this.plot(pca3.components_[i], c='blue',label="Iron")
        ax_this.axes.get_xaxis().set_visible(False)
        ax_this.set_ylim(-0.5,0.5)
        ax_this.set_xlim(0,128)
        ax_this.set_title(f"PC{i}")
    handles, labels = ax_this.get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper left')
    fig.suptitle(label+" Principle Components")
    plt.show()

# Project the PCA data in the first 3 PCs and display them in a 3D scatter plot
def variance_plot(data_after_pca, label, color):
    fig = plt.figure(figsize=(7,6))
    ax = fig.add_subplot(projection='3d')
    cs = ax.scatter(data_after_pca[:,0], data_after_pca[:,1], data_after_pca[:,2], color=color)

    ax.view_init(30, -60)  # change these two numbers to rotate the view 
                           # TO DO: MAKE THIS A USER CHOSE IN TERMINAL
    
    ax.set_xlabel("PC 1")
    ax.set_ylabel("PC 2")
    ax.set_zlabel("PC 3")
    plt.colorbar(cs, label=" ", shrink=0.7)
    plt.title(label)
    fig.tight_layout()


def _primary_labels(primary_labels, config):
    if primary_labels is not None:
        return primary_labels
    return {
        config.PROTON: "proton",
        config.IRON: "iron",
        config.PRIMARY_UNKNOWN: "unknown",
    }


def plot_events_by_primary(
    event_result,
    x_feature: str = "mean_PC1",
    y_feature: str = "mean_PC2",
    primary_labels: dict | None = None,
):
    """Scatter events in (x_feature, y_feature), colored by primary."""
    from . import config
    labels = _primary_labels(primary_labels, config)
    names = event_result.feature_names
    xi = names.index(x_feature)
    yi = names.index(y_feature)
    x = event_result.features[:, xi]
    y = event_result.features[:, yi]
    primary = event_result.primary
    fig, ax = plt.subplots(figsize=(7, 6))
    for pid in np.unique(primary):
        mask = primary == pid
        label = labels.get(int(pid), str(pid))
        ax.scatter(x[mask], y[mask], label=label, alpha=0.6)
    ax.set_xlabel(x_feature)
    ax.set_ylabel(y_feature)
    ax.legend()
    ax.set_title("Events by primary (global PCA + per-event aggregation)")
    fig.tight_layout()
    plt.show()


def plot_events_by_primary_3d(
    event_result,
    x_feature: str = "mean_PC1",
    y_feature: str = "mean_PC2",
    z_feature: str = "mean_PC3",
    primary_labels: dict | None = None,
):
    """3D scatter of events in (x_feature, y_feature, z_feature), colored by primary."""
    from . import config
    labels = _primary_labels(primary_labels, config)
    names = event_result.feature_names
    xi = names.index(x_feature)
    yi = names.index(y_feature)
    zi = names.index(z_feature)
    x = event_result.features[:, xi]
    y = event_result.features[:, yi]
    z = event_result.features[:, zi]
    primary = event_result.primary
    fig = plt.figure(figsize=(8, 7))
    ax = fig.add_subplot(projection="3d")
    for pid in np.unique(primary):
        mask = primary == pid
        label = labels.get(int(pid), str(pid))
        ax.scatter(x[mask], y[mask], z[mask], label=label, alpha=0.6)
    ax.set_xlabel(x_feature)
    ax.set_ylabel(y_feature)
    ax.set_zlabel(z_feature)
    ax.legend()
    ax.set_title("Events by primary (3D)")
    ax.view_init(30, -60)
    fig.tight_layout()
    plt.show()


def plot_feature_separation_strength(
    event_result,
    primary_labels: dict | None = None,
):
    """Bar chart of separation strength (Cohen's d) per feature: proton vs iron. Skips if no labeled events."""
    from . import config
    labels = _primary_labels(primary_labels, config)
    primary = event_result.primary
    features = event_result.features
    names = event_result.feature_names

    mask_p = primary == config.PROTON
    mask_i = primary == config.IRON
    if not np.any(mask_p) or not np.any(mask_i):
        return

    X_p = features[mask_p]
    X_i = features[mask_i]
    n_p, n_i = X_p.shape[0], X_i.shape[0]
    mean_p = np.mean(X_p, axis=0)
    mean_i = np.mean(X_i, axis=0)
    var_p = np.var(X_p, axis=0, ddof=1)
    var_i = np.var(X_i, axis=0, ddof=1)
    pooled_std = np.sqrt(((n_p - 1) * var_p + (n_i - 1) * var_i) / (n_p + n_i - 2))
    pooled_std[pooled_std == 0] = np.nan
    cohens_d = (mean_p - mean_i) / pooled_std
    cohens_d = np.nan_to_num(cohens_d, nan=0.0)

    fig, ax = plt.subplots(figsize=(8, max(6, len(names) * 0.25)))
    colors = np.where(cohens_d >= 0, "C0", "C1")
    y_pos = np.arange(len(names))[::-1]
    ax.barh(y_pos, cohens_d, color=colors, alpha=0.8)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(names, fontsize=9)
    ax.set_xlabel("Cohen's d (proton − iron)")
    ax.axvline(0, color="k", linewidth=0.5)
    ax.set_title("Feature separation strength (proton vs iron)")
    fig.tight_layout()
    plt.show()
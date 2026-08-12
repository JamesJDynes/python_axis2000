# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
from scipy.cluster.vq import kmeans2
import scipy.spatial
from scipy.ndimage import median_filter

class PCACALogic:
    """
    Handles Principal Component Analysis (PCA) and Cluster Analysis (CA)
    for spectral image stacks.
    """
    def __init__(self, data_3d, energies):
        """
        :param data_3d: 3D numpy array (nx, ny, nz)
        :param energies: 1D numpy array of energies
        """
        self.nx, self.ny, self.nz = data_3d.shape
        self.energies = energies
        self.data_raw = data_3d.copy()
        
        # Internal state
        self.eigenvals = None
        self.eigenvecs = None
        self.eigenimages = None
        self.variance_ratios = None
        self.mean_spectrum = None
        
        self.cluster_map = None
        self.cluster_spectra = None
        self.cluster_sizes = None
        self.clusters_calculated = False

    def calculate_pca(self, use_normalization=True, mean_center=True, use_sqrt=False, smooth_spatial=False):
        """
        Calculates PCA using the covariance matrix with optional preprocessing.
        """
        # 1. Start with raw data
        working_data = self.data_raw.copy()
        
        # 2. XRF Poisson Scaling (Square Root)
        if use_sqrt:
            # Shift positive if needed, but OD/Counts usually are
            working_data = np.sqrt(np.maximum(working_data, 0))
            
        # 3. Spatial Smoothing (Median Filter 3x3)
        if smooth_spatial:
            for i in range(self.nz):
                working_data[:, :, i] = median_filter(working_data[:, :, i], size=3)
        
        # 4. Flatten
        data_flat = np.reshape(working_data, (self.nx * self.ny, self.nz))
        
        # 5. Spectral Normalization (Unit Norm per pixel)
        if use_normalization:
            norms = np.linalg.norm(data_flat, axis=1)
            norms[norms == 0] = 1e-10
            data_flat = data_flat / norms[:, np.newaxis]
            
        # 6. Mean centering
        if mean_center:
            self.mean_spectrum = np.mean(data_flat, axis=0)
            data_proc = data_flat - self.mean_spectrum
        else:
            self.mean_spectrum = np.zeros(self.nz)
            data_proc = data_flat
            
        # Covariance matrix (unscaled)
        cov = np.dot(data_proc.T, data_proc) / max(1, (data_proc.shape[0] - 1))
        
        # Eigen decomposition
        evals, evecs = np.linalg.eigh(cov)
        
        # Sort in descending order
        idx = np.argsort(evals)[::-1]
        self.eigenvals = evals[idx]
        self.eigenvecs = evecs[:, idx]
        
        # Calculate Eigenimages by projecting data onto eigenvectors
        eigenimages_flat = np.dot(data_proc, self.eigenvecs)
        self.eigenimages = np.reshape(eigenimages_flat, (self.nx, self.ny, self.nz))
        
        # Variance ratio
        total_var = np.sum(self.eigenvals)
        self.variance_ratios = self.eigenvals / total_var if total_var > 0 else np.zeros_like(self.eigenvals)
            
        return self.eigenvals, self.variance_ratios

    def calculate_clusters(self, n_clusters, n_components=5, use_weighting=True, gamma=0.0, smooth_spatial=False):
        """
        Performs K-means clustering on a subset of PCA components.
        
        :param n_clusters: Number of clusters to find.
        :param n_components: Number of PCA components to use for clustering.
        :param use_weighting: If True, weight components by their eigenvalue ratio (Mantis style).
        :param gamma: Mantis scaling factor (0.0 means unweighted).
        """
        if self.eigenimages is None:
            self.calculate_pca()
            
        nc = min(n_components, self.nz)
        npixels = self.nx * self.ny
        
        # Extract components and apply weighting
        od_reduced = np.zeros((npixels, nc))
        for i in range(nc):
            eimage_2d = self.eigenimages[:, :, i]
            
            # Additional smoothing on the component map itself for cluster coherence
            if smooth_spatial:
                eimage_2d = median_filter(eimage_2d, size=3)
                
            eimage = np.reshape(eimage_2d, (npixels,))
            
            if use_weighting and self.eigenvals[0] > 0 and self.eigenvals[i] > 0:
                # Mantis weighting: subtract DC and scale by eigenvalue ratio
                dc_offset = np.mean(eimage)
                weight = (self.eigenvals[0] / self.eigenvals[i])**gamma
                od_reduced[:, i] = (eimage - dc_offset) * weight
            else:
                od_reduced[:, i] = eimage

        # Perform K-means
        centroids, label_indices = kmeans2(od_reduced, n_clusters, iter=100, minit='points')
        
        # Reshape labels to map
        self.cluster_map = np.reshape(label_indices, (self.nx, self.ny))
        
        # Calculate cluster average spectra (from original RAW data)
        self.cluster_spectra = np.zeros((n_clusters, self.nz))
        self.cluster_sizes = np.zeros(n_clusters, dtype=int)
        
        data_flat_raw = np.reshape(self.data_raw, (npixels, self.nz))
        
        for i in range(n_clusters):
            mask = (label_indices == i)
            self.cluster_sizes[i] = np.sum(mask)
            if self.cluster_sizes[i] > 0:
                self.cluster_spectra[i, :] = np.mean(data_flat_raw[mask, :], axis=0)
        
        # Sort clusters by size (descending) like Mantis
        sort_idx = np.argsort(self.cluster_sizes)[::-1]
        
        # Re-map labels
        new_map = np.zeros_like(self.cluster_map)
        new_spectra = np.zeros_like(self.cluster_spectra)
        new_sizes = np.zeros_like(self.cluster_sizes)
        for new_val, old_val in enumerate(sort_idx):
            new_map[self.cluster_map == old_val] = new_val
            new_spectra[new_val, :] = self.cluster_spectra[old_val, :]
            new_sizes[new_val] = self.cluster_sizes[old_val]
            
        self.cluster_map = new_map
        self.cluster_spectra = new_spectra
        self.cluster_sizes = new_sizes
        self.clusters_calculated = True
        
        return self.cluster_map, self.cluster_spectra

    def get_scree_elbow(self):
        """
        Finds the 'elbow' in the scree plot using distance to a line between endpoints.
        """
        if self.eigenvals is None:
            return 0
            
        max_p = min(20, self.nz - 1)
        if max_p < 2: return 1
        
        y = np.log10(np.maximum(self.eigenvals[:max_p+1], 1e-10))
        x = np.arange(max_p + 1)
        
        # Endpoints
        p1 = np.array([x[0], y[0]])
        p2 = np.array([x[-1], y[-1]])
        
        # Distances from each point to the line p1-p2
        distances = []
        for i in range(len(x)):
            p0 = np.array([x[i], y[i]])
            d = np.abs(np.cross(p2-p1, p1-p0)) / np.linalg.norm(p2-p1)
            distances.append(d)
            
        return np.argmax(distances) + 1

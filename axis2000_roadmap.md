# aXis2000 Enhancements Roadmap

This document outlines proposed features and tool improvements to further modernize and enhance the aXis2000 image processing suite.

## 1. Advanced Stack Alignment [COMPLETED]
Upgraded the stack alignment tool with:
- **Sub-pixel Tracking**: Using Phase Cross-Correlation for precise drift detection.
- **Error Tracking**: Visual RMS error plots to identify "problem" slices.
- **Outlier Smoothing**: Median filtering tools to clean up noisy drift data.
- **Interactive Navigation**: Click plots to jump the image stack to specific problem areas.

## 2. Advanced Image Repair [COMPLETED]
Created a unified dashboard including:
- **Point Repair (Despiking)**: Interactive healing of single-pixel artifacts.
- **Region Healing (Inpaint)**: Rectangular selection for larger damaged areas.
- **Automated Despiking**: Bulk removal of statistical outliers (salt-and-pepper noise).
- **Line Repair**: Modernized horizontal and vertical line fixing.

## 3. Data Visualization & Exploration
- **2D Overplot/Transparency**: Overlaying maps (e.g., fit results) over thermal/OD images with adjustable transparency.
- **Advanced 3D Slicer**: A multi-pane viewer showing XY, XZ, and YZ planes simultaneously with synchronized cursors.
- **Interactive 1D Labeling**: Ability to add annotations and legends directly to spectra for publication-ready exports.

## 4. Batch Processing
- **Directory-wide Operations**: Applying a saved operation sequence (e.g., Load -> Normalize -> Subtract Background -> Save) to all files in a folder.
- **Automated Summary Reports**: Generating a single PDF or HTML report with thumbnails and key metrics for a large set of folders.

## 5. Advanced Analysis
- **Peak Fitting (1D)**: A new interactive module for fitting Gaussian, Lorentzian, or Voigt profiles to spectral features.
    - **Linear Benchmarking**: Baseline subtraction (Linear, Polynomial).
    - **Interactive Picking**: Click to set initial guesses for peak centers and widths.
    - **Multi-Peak Support**: Fitting complex overlapping features (e.g., L3/L2 edges).
- **Deconvolution**: Improving image or spectral resolution using known point-spread functions (PSF).
- **Cluster Analysis 2.0**: Speeding up CA logic and adding more diagnostic plots (e.g., Elbow plots for cluster number selection).

---
*Created: April 2026*

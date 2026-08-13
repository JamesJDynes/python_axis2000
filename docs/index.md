# Welcome to aXis2000

**aXis2000** is a specialized tool for the analysis of X-ray images and spectra. It is widely used in the synchrotron radiation community for processing data from Scanning Transmission X-ray Microscopy (STXM), Photoemission Electron Microscopy (PEEM), and Scanning Gradient Microscopy (SGM).

This manual provides comprehensive guides for everything from initial installation to advanced chemical phase mapping.

---

## 🛠️ Where to Start?

If you are a new user, start with the [Getting Started](getting_started.md) guide to set up your Python environment and launch the software.

### 🌊 Core Workflows
*   **[Stack Processing](stack_processing.md)**: Learn how to load data and convert transmitted intensity to Optical Density (OD).
*   **[Alignment](alignment_guide.md)**: Correct for sample drift during long acquisitions using sub-pixel tracking.
*   **[Image Repair](image_repair.md)**: Clean up artifacts, "zits," and line noise in your raw data.
*   **[Filters & Smoothing](filters_and_smoothing.md)**: Comparison of Point-binning, Savitzky-Golay, Median, and Lee filtering methods.

### 🧪 Advanced Analysis
*   **[PCA & Cluster Analysis](pca_ca_analysis.md)**: Decompose complex hyperspectral stacks into chemical components.

---

## 🧬 Scientific Background
aXis2000 was originally developed by **Adam P. Hitchcock** at McMaster University. This Python version continues that legacy, providing an open-source, modernized framework for the next generation of X-ray science.

For a deep dive into the underlying physics and traditional workflows, you can also refer to the original [axis2000.pdf](../axis2000.pdf) included in the repository.

---
!!! note
    This documentation is a work in progress. If you encounter issues or have feature requests, please contribute via the [GitHub Repository](https://github.com/JamesJDynes/python_axis2000).

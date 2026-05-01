# aXis2000 (Python Version)
### Analysis of X-ray images and Spectra

![aXis2000 Logo](aXis2000.ico)

**aXis2000** is a comprehensive software suite designed for the processing and analysis of Spectromicroscopy data, including **STXM** (Scanning Transmission X-ray Microscopy), **PEEM** (Photoemission Electron Microscopy), and **SGM** (Scanning Gradient Microscopy). 

Originally developed in IDL by Adam P. Hitchcock (McMaster University), this Python version modernizes the codebase, offering a responsive, open-source alternative for the X-ray science community.

---

## 🚀 Key Features

### 🛠️ Data Processing & Alignment
*   **Multi-Format Loading**: Currently optimized for **CLS** beamline data, with planned future support for major light sources such as ALS, NSLS-II, and BESSY. Supports formats including NCB, HDF5/Nexus, XIM, and TIFF.
*   **Sub-pixel Stack Alignment**: Professional-grade drift correction using Phase Cross-Correlation with interactive RMS error tracking.
*   **Normalized Workflows**: Easy conversion of transmission stacks to Optical Density (OD) using flexible I0 selection methods.

### 🩹 Image Repair Suite
*   **Interactive Despiking**: Heal single-pixel artifacts or "zits" with a single click.
*   **Region Inpainting**: Recover larger damaged areas using intelligent mask-based healing.
*   **Automated Filters**: Apply bulk salt-and-pepper noise removal and optimized line-clearing algorithms.

### 📊 Advanced Analysis
*   **PCA (Principal Component Analysis)**: Decompose complex stacks into significant eigenimages and eigenvectors.
*   **Cluster Analysis (CA)**: Automatically identify and map distinct chemical phases with coverage statistics and average cluster spectra.
*   **ROI Extraction**: Multiple ROI selection tools (Polygons, Rectangles) for quantitative spectral retrieval.

---

## 📦 Installation

### Prerequisites
*   **Python 3.8+**
*   **Dependencies**: NumPy, SciPy, Matplotlib, Pillow (PIL), h5py.

### Quick Start
1.  **Clone the repository**:
    ```bash
    git clone https://github.com/JamesJDynes/python_axis2000.git
    cd python_axis2000
    ```
2.  **Install requirements**:
    ```bash
    pip install numpy scipy matplotlib pillow h5py
    ```
3.  **Run the application**:
    ```bash
    python aXis2000.py
    ```

---

## 📖 Using aXis2000

### The Workflow
1.  **Load Data**: Use the main dashboard to open your stack or image files.
2.  **Process/Align**: Open the **Stack Process** or **Align Stack** dialogs to prepare your data.
3.  **Analyze**: Launch **PCA / Cluster Analysis** to explore chemical distribution.
4.  **Save**: Export your results as publication-ready PNGs, CSVs, or optimized NCB volumes.

---

## 🗺️ Roadmap
Check the [axis2000_roadmap.md](axis2000_roadmap.md) for upcoming features, including 1D Peak Fitting and Deconvolution tools.

---

## 🤝 Contributing
Contributions from the SpectroMicroscopy community are welcome!
*   **Bug Reports**: Please open an Issue on GitHub with a description of the error and example data if possible.
*   **Feature Requests**: Use the Roadmap to suggest new analysis tools.

---

## ❤️ Credits & Acknowledgments
*   **Lead Developer**: James J. Dynes (CLS)
*   **Original Author**: Adam P. Hitchcock (McMaster University)
*   **Community Support**: Based on decades of evolution and feedback from X-ray researchers globally.

---
*aXis2000 is specialized software for scientific research. Use responsibly and cite accordingly.*

# aXis2000 (Python Version)
### Analysis of X-ray images and Spectra

![aXis2000 Logo](aXis2000.ico)

James J. Dynes from the Canadian Light Source (Saskatoon, SK, Canada) is the creator of python axis2000. He developed it starting from Adam Hitchcock axis2000 IDL version with the assistance of gemini in an antigravity framework.

**aXis2000** is a comprehensive software suite designed for the processing and analysis of Spectromicroscopy data, including **STXM** (Scanning Transmission X-ray Microscopy), **PEEM** (Photoemission Electron Microscopy), and **SGM** (Scanning Gradient Microscopy). 

Originally developed in IDL by Adam P. Hitchcock (McMaster University), this Python version modernizes the codebase, offering a responsive, open-source alternative for the X-ray science community. The Python version is compatible with both Mac and PC.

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

## 📦 Installation & Getting Started

### ⚡ Quick Launch (Windows Standalone Executable)
No Python installation required!
1. Go to the [aXis2000 GitHub Releases](https://github.com/JamesJDynes/python_axis2000/releases) page.
2. Under **Assets**, click **`aXis2000.exe`** to download.
3. Double-click **`aXis2000.exe`** to run.

---

### 🐍 Running from Python Source Code

### Prerequisites
*   **Python 3.8+**
*   **Dependencies**: NumPy, SciPy, Matplotlib, Pillow (PIL), h5py.

### Quick Start
1.  **Get the code**:
    *   **Option A (Git)**: Clone the repository via terminal:
        ```bash
        git clone https://github.com/JamesJDynes/python_axis2000.git
        cd python_axis2000
        ```
    *   **Option B (ZIP Download)**: Go to the GitHub repository page, click the green "**<> Code**" button, and select "**Download ZIP**". Extract the folder to your desired location and open a terminal inside that folder.

2.  **Install requirements**:
    ```bash
    pip install numpy scipy matplotlib pillow h5py
    ```
3.  **Run the application**:
    ```bash
    python aXis2000.py
    ```

### Creating a Standalone Executable (.exe)
If you wish to distribute aXis2000 as a single executable file that can be run without installing Python:
1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build the executable:
   ```bash
   pyinstaller --onefile --windowed --icon=aXis2000.ico aXis2000.py
   ```
The newly created `aXis2000.exe` will be located in the `dist` folder.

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

For errors, bugs, and if you want something added, contact the author at james.dynes@lightsource.ca. If you add functions to python axis2000 we would appreciate it if you would contribute to the github.

---

## ❤️ Credits & Acknowledgments
*   **Lead Developer**: James J. Dynes (CLS)
*   **Original Author**: Adam P. Hitchcock (McMaster University)
*   **Community Support**: Based on decades of evolution and feedback from X-ray researchers globally.

## 📄 License
This project is licensed under the **GNU General Public License v3.0 (GPLv3)** - see the [LICENSE](file:///c:/Users/dynesj/PycharmProjects/PythonProject/aXis2000/LICENSE) file for details.

---
*aXis2000 is specialized software for scientific research. Use responsibly and cite accordingly.*

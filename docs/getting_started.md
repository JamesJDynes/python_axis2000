# Getting Started

This guide covers how to set up your environment and launch aXis2000 for the first time.

---

## 💻 System Requirements

*   **Operating System**: Windows, macOS, or Linux.
*   **Python**: Version 3.8 or higher is recommended.

## 🛠️ Installation & Launch

### Option 1: Standalone Windows Executable (No Python Required)
If you are on Windows and do not want to install Python or manage dependencies:
1. Visit the [aXis2000 GitHub Releases](https://github.com/JamesJDynes/python_axis2000/releases) page.
2. Under the latest Release (e.g., `v1.1.0`), navigate to the **Assets** section.
3. Download **`aXis2000.exe`**.
4. Double-click **`aXis2000.exe`** to launch the application immediately!

---

### Option 2: Running from Python Source Code

#### 1. Environment Setup
It is highly recommended to use a virtual environment or a Conda environment to avoid dependency conflicts.

**Using venv:**
```bash
python -m venv axis_env
axis_env\Scripts\activate  # Windows
source axis_env/bin/activate  # macOS/Linux
```

### 2. Install Dependencies
aXis2000 relies on several high-performance scientific libraries. Install them via `pip`:

```bash
pip install numpy scipy matplotlib pillow h5py scikit-image
```

| Package | Purpose |
| --- | --- |
| `numpy` | Matrix manipulation and data arrays |
| `scipy` | Signal processing and filtering |
| `matplotlib` | 2D and 3D plotting |
| `pillow` | Image file handling (PNG, TIFF, JPG) |
| `h5py` | HDF5 and Nexus data support |
| `scikit-image`| Advanced image registration (Alignment) |

---

## 🚀 Launching aXis2000

Once the environment is ready, you can launch the main application from your terminal:

```bash
python aXis2000.py
```

Upon launch, you will see the main cockpit. The first step is typically loading a data volume or image using the **File** menu or the **Load Image** button.

---

## 📂 Project Structure

For advanced users and developers, here is a quick guide to the primary files:

*   `aXis2000.py`: The entry point and main GUI manager.
*   `stack_process.py`: Handles stack-wide operations and OD conversion.
*   `pca_ca_gui.py`: The PCA and Cluster Analysis interface.
*   `ax_file_load.py`: Core logic for importing various beamline formats.
*   `ax_image_repair.py`: Algorithms for data cleaning and healing.

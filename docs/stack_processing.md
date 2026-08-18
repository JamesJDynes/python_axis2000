# Stack Processing & OD Conversion

The **Stack Process** dialog is the primary tool for preparing hyperspectral data for analysis. This guide covers how to load, crop, and convert your data to Optical Density (OD).

---

## 📥 Loading a Stack

1.  Click **Process Stack** in the main menu.
2.  In the dialog that appears, click **Load Stack**.
3.  Select your file (e.g., `.ncb`, `.hdf5`, or a series of `.xim` files).
4.  aXis2000 will load the volume and display the first slice in the main viewer.

## ✂️ Using Export Ranges

If your data volume is large or contains regions of "dead space," you should use **Export Ranges** to focus your analysis.

*   **X & Y Ranges**: Restrict the spatial area of the stack.
*   **Energy (E) Range**: Restrict the spectral range to specific absorption edges.

!!! tip
    Set these ranges *before* opening the PCA or Cluster Analysis tools. The analysis tools will automatically detect these ranges and only process the selected subset of pixels, significantly improving calculation speed.

---

## 🌓 Converting to Optical Density (OD)

Quantitative analysis requires data in Optical Density ($OD = -\ln(I/I_0)$), where $I$ is the transmitted intensity and $I_0$ is the incident intensity.

### Method 1: Selecting an $I_0$ Region
1.  Navigate to a slice in the stack where you can see a clear region of "background" (no sample).
2.  In the Stack Process dialog, click **Select I0 (Rectangle/Polygon)**.
3.  Draw the area on the image.
4.  Click **Convert Stack to OD**.

### Method 2: Loading an $I_0$ Spectrum
1.  If you have a pre-measured $I_0$ file (often ending in `.spc` or `.txt`), click **Load I0 Spectrum**.
2.  aXis2000 will interpolate this spectrum to match your stack's energy grid.
3.  Click **Convert Stack to OD**.

---

## ⚡ Energy Calibration

Energy Calibration allows you to adjust the energy scale (Z-axis) of a stack to match known reference peak energies (e.g. calibration standards or gas lines):

1. Click **Energy Cal** in the Stack Process GUI panel.
2. In the modal dialog, specify:
   - **Initial / Measured Energy (eV)**: The current position of a reference peak in your stack (e.g., `1570.0 eV`).
   - **True / Calibrated Energy (eV)**: The true physical energy of that peak (e.g., `1573.3 eV`).
3. Click **Apply Calibration**.
4. **1-Point Rigid Shift**: The entire Z-axis shifts rigidly by $\Delta E = E_{\text{true}} - E_{\text{measured}}$ without stretching or compressing the energy step sizes.
5. The **Export Range** (`E min` and `E max`) entry fields automatically update to match the new calibrated bounds.

---

## 📐 Spectrum Calibration

For 1D extracted spectra, spectrum calibration is available via **Operations -> Spectrum Calibration**:
- **1-Point Shift**: Adds a uniform energy offset $\Delta E$ to all points.
- **2-Point Scale & Shift**: Applies scale factor and offset when two reference peaks are known ($E_{\text{new}} = m \cdot E_{\text{old}} + c$).

---

## 🎭 Loading Saved Masks & ROIs into Buffers

Saved ROI threshold files (`.roi`) and 2D binary mask images (`.axb`, `.png`, `.tif`) can be loaded directly into any image buffer (Buffers 1–9):

1. Go to **Read -> Images -> Mask / ROI File (.axb, .roi)** or **Images -> Generate Mask -> Read Saved Mask/ROI to Buffer**.
2. Select your saved `.roi` text file or `.axb` mask image.
3. Select which target **Buffer (1–9)** to load it into.
4. For `.roi` files: aXis2000 parses the `Min` and `Max` threshold limits and applies them to your active base image (or stack) to construct the 2D binary mask image ($0.0$ / $1.0$).

!!! tip
    **Base Image Requirement for `.roi` Files**:
    - **`.axb` Mask Images** contain complete 2D spatial pixel data and can be loaded anytime into any buffer.
    - **`.roi` Threshold Files** contain intensity limits (`Min` / `Max`), so your base 2D image (`.axb`) or stack must be opened in your buffers *before* applying the `.roi` threshold file.

---

## 💾 Saving Your Progress
The processed stack can be saved as an `.ncb` (Network Common Data Form) binary file for future sessions. 

!!! warning
    When saving, the **Export Ranges** will be applied. The saved file will only contain the data within the selected subsets.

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

## 💾 Saving Your Progress
The processed stack can be saved as an `.ncb` (Network Common Data Form) binary file for future sessions. 

!!! warning
    When saving, the **Export Ranges** will be applied. The saved file will only contain the data within the selected subsets.

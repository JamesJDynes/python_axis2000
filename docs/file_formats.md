# File Formats & Technical Reference

aXis2000 supports a wide range of spectral and image formats, ensuring compatibility with major light sources and third-party analysis tools.

---

## 📦 Core Stack Formats

| Format | Extension | Description |
| --- | --- | --- |
| **NCB** | `.ncb` | **Network Common Data Form (Binary)**. The native high-performance format for aXis2000 stacks. Preserves all metadata and 3D volume data. |
| **HDF5 / Nexus** | `.hdf5`, `.nxs` | The modern international standard for synchrotron data. Supports multi-detector and multi-scan entries. |
| **AXB** | `.axb` | Legacy aXis2000 binary format used for individual images and processed spectral results. |

---

## 📷 Supported Image Formats

*   **XIM (.xim)**: Standard format for many STXM beamlines.
*   **TIFF (.tif, .tiff)**: Universal image format. supports 16-bit and 32-bit float data.
*   **PNG / JPG**: Supported for display and export.
*   **MRC (.mrc)**: Standard format for electron microscopy (Cryo-EM) data.
*   **ALS (.als)**: Legacy Advanced Light Source image format.

---

## 📉 Spectral Formats

*   **SPC (.spc)**: Standard aXis2000 spectral format. ASCII based, compatible with most plotting tools.
*   **CSV (.csv)**: Comma-separated values for easy import into Excel, Origin, or Python/Pandas.
*   **XAS (.xas)**: Specialized X-ray Absorption Spectroscopy format.

---

## 🔍 Metadata & Scaling
When loading data, aXis2000 attempts to automatically retrieve:
1.  **Pixel Size (Scale)**: Extracted from headers to provide accurate $\mu m$ measurements.
2.  **Energy Axis**: Wavelength or Energy (eV) values for each slice in a stack.
3.  **Beamline Parameters**: Dwell time, detector settings, and sample orientation.

!!! note
    If scale or energy info is missing from a raw file, you can manually override these values in the **Process Stack -> Scale** dialog.

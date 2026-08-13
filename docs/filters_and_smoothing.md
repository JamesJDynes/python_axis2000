# Filters and Smoothing Methods in aXis2000

This document provides a comprehensive guide to the filtering and smoothing methods in aXis2000, including their mathematical foundations, operational differences, use cases, and direct equivalence to legacy IDL routines.

---

> [!IMPORTANT]
> **IDL Compatibility Note**:
> In the legacy IDL version of aXis2000 (`axis_c.pro`), the single `Filter.Smooth` menu item executed:
> ```idl
> tmp.d = smooth(tmp.d, nsmooth, /edge_truncate, /NaN)
> ```
> In Python aXis2000, **`Filters -> Convolve (Boxcar)`** is the **exact 1:1 equivalent** of the IDL `Filter.Smooth` routine. Both perform an equal-weighted sliding boxcar moving average over a window of $W$ pixels.

---

## 📊 Summary Comparison Matrix

| Method | Target Data | Edge & Peak Preservation | Point Count ($N$) | Primary Scientific Application |
| :--- | :--- | :--- | :--- | :--- |
| **Convolve (Boxcar)** *(IDL Smooth)* | 1D & 2D | Low (blurs sharp features) | Unchanged ($N$) | Simple unweighted moving average |
| **Point-Binning** | 1D Spectra | Low (blurs edges) | **Downsampled** ($N/k$) | Downsampling oversampled, noisy spectra |
| **Savitzky-Golay** | 1D Spectra | **High** (Preserves peaks & shapes) | Unchanged ($N$) | XANES/NEXAFS spectral noise reduction |
| **Median Filter** | 1D & 2D | **High** (Preserves step boundaries) | Unchanged ($N$) | Non-linear impulse noise & spike removal |
| **Lee Filter** | 2D Images | **High** (Adaptive MMSE edge retention) | Unchanged ($N$) | Spatial image denoising with edge retention |
| **Deglitch (1D)** | 1D Spectra | **Maximum** (Modifies outliers only) | Unchanged ($N$) | $N\sigma$ statistical spike removal |
| **Despike (2D)** | 2D Images | **Maximum** (Modifies outliers only) | Unchanged ($N$) | 2D single-pixel "zit" removal |

---

## 1. Convolve (Boxcar) — *Original IDL `SMOOTH` Equivalent*

### 🔬 Overview & Method
The **Convolve (Boxcar)** routine applies an equal-weighted **sliding running mean (moving average)** across a window of width $W$:

$$\text{1D Boxcar: } Y_{\text{smooth}}[i] = \frac{1}{W} \sum_{j = -\lfloor W/2 \rfloor}^{\lfloor W/2 \rfloor} Y[i + j]$$

For 2D images, it applies a $W \times W$ spatial moving average (`scipy.ndimage.uniform_filter`).

### 🎯 Key Characteristics
- **Exact IDL Match**: In legacy IDL aXis2000, this was the standard `smooth()` function (`/edge_truncate`, `/NaN`).
- **Equal Weighting**: Every point inside the window $W$ contributes equally ($1/W$) to the output.
- **Blurring Effect**: While effective at reducing high-frequency noise, large window sizes will flatten narrow spectral peaks and blur sharp spatial edges in images.

### 💡 Best Used For
- General-purpose continuous noise reduction when preserving peak amplitudes is not strictly required.

---

## 2. Point-Binning (Block Averaging)

### 🔬 Overview & Method
Point-binning combines non-overlapping blocks of $k$ consecutive data points into single averaged points:
$$X_{new}[j] = \frac{1}{k} \sum_{m=0}^{k-1} X[j \cdot k + m], \quad Y_{new}[j] = \frac{1}{k} \sum_{m=0}^{k-1} Y[j \cdot k + m]$$

### 🎯 Key Characteristics
- **Reduces Point Count**: Output array length is reduced by a factor of $k$ ($N \rightarrow \lfloor N / k \rfloor$).
- **Noise Reduction**: Random Gaussian noise is reduced by a factor of $\sqrt{k}$.

### 💡 Best Used For
- Oversampled spectra with very high point density where reducing dataset size is desirable.

---

## 3. Savitzky-Golay Filter (Polynomial Smoothing)

### 🔬 Overview & Method
The Savitzky-Golay filter fits a low-degree polynomial of order $p$ (e.g., $p = 2$ or $3$) to a sliding window of $W$ data points ($W$ must be odd, e.g., $W = 5, 7, 9$) using unweighted linear least squares.

### 🎯 Key Characteristics
- **Preserves Spectral Shape**: Unlike boxcar moving averages or binning, Savitzky-Golay preserves line shape properties such as peak height, peak width, area, and inflection points.
- **Constant Point Count**: Output spectrum has the exact same number of data points $N$ as the input.

### 💡 Best Used For
- **XANES / NEXAFS Spectra**: Essential for spectroscopic data where white line intensity, peak splitting, and sub-eV spectral features must not be artificially broadened or flattened.

---

## 4. Median Filter

### 🔬 Overview & Method
The Median filter replaces each data point (or image pixel) with the **median** value of neighboring points in a local window of size $W$ (1D) or $W \times W$ (2D):
$$Y_{filtered}[i] = \text{median}\Big(Y[i - \lfloor W/2 \rfloor], \dots, Y[i + \lfloor W/2 \rfloor]\Big)$$

### 🎯 Key Characteristics
- **Non-Linear Impulse Filter**: Exceptional at removing extreme single-point spikes ("zits", cosmic rays, or detector glitches) without smearing them into surrounding data points.
- **Edge Preservation**: Step edges and sharp intensity boundaries remain crisp and unblurred.

### 💡 Best Used For
- Removing single-pixel spikes or detector glitches in 1D spectra.
- Removing isolated high-intensity impulse artifacts in STXM/PEEM 2D images prior to spatial alignment.

---

## 5. Lee Filter (Adaptive Local Variance Filter)

### 🔬 Overview & Method
The Lee filter is an adaptive minimum mean-square error (MMSE) local-statistic filter. It computes the local mean $\bar{I}$ and local variance $\sigma_L^2$ within a $W \times W$ window, comparing it to the overall image variance $\sigma_N^2$:

$$I_{filtered} = \bar{I} + W_{weight} \cdot (I - \bar{I}), \quad W_{weight} = \frac{\sigma_L^2}{\sigma_L^2 + \sigma_N^2}$$

### 🎯 Key Characteristics
- **Spatially Adaptive**:
  - **Flat/Uniform Regions** ($\sigma_L^2 \approx 0 \implies W_{weight} \approx 0$): Strong spatial averaging ($I_{filtered} \approx \bar{I}$) to eliminate background noise.
  - **Edge/Boundary Regions** ($\sigma_L^2 \gg \sigma_N^2 \implies W_{weight} \approx 1$): Retains raw data values ($I_{filtered} \approx I$), preventing edge blurring.

### 💡 Best Used For
- Denoising 2D STXM optical density maps or PEEM images where fine structural details and clear boundaries between regions are critical.

---

## 6. Deglitch (1D) & Despike (2D)

### 🔬 Overview & Method
Unlike general smoothing filters that modify every pixel in a dataset, **Deglitch** and **Despike** target **only statistical outliers**:

1. **Deglitch (1D Spectra)**:
   - Computes a local 3-point median filter $\text{med}[i]$.
   - Calculates absolute residuals $|Y[i] - \text{med}[i]|$ and their standard deviation $\sigma$.
   - Replaces **only** data points where $|Y[i] - \text{med}[i]| > \text{Threshold} \cdot \sigma$ (e.g. $5\sigma$).
   - All other valid data points remain 100% untouched.

2. **Despike (2D Images)**:
   - Uses `ax_image_repair.auto_despike` to evaluate each pixel relative to its $3 \times 3$ neighborhood.
   - Replaces isolated single-pixel intensity spikes exceeding the $N\sigma$ threshold with local neighborhood median values.

### 🎯 Key Characteristics
- **Zero Distortion**: Leaves $>99\%$ of valid spectral data or image pixels completely un-smoothed.

### 💡 Best Used For
- Cleaning raw STXM data containing detector glitches, cosmic ray strikes, or electronic spikes before quantitative analysis.

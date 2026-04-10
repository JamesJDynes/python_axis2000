# Alignment & Drift Correction

Sample drift is a common issue in X-ray microscopy due to thermal expansion or mechanical instabilities during long spectral acquisitions. aXis2000 provides professional tools to correct this drift with sub-pixel precision.

---

## 🔍 The Alignment Workflow

1.  Open the **Align Stack** dialog from the main menu.
2.  Choose a **Reference Image**. This is the image that all other slices will be shifted to match. Usually, a slice with high contrast and clear features is best.
3.  **Cross-Correlation Settings**:
    *   **Upsample Factor**: Controls sub-pixel precision. A factor of 10-20 is usually sufficient for most data.
    *   **Preprocessing**: Apply a Sobel or Prewitt filter to enhance edges before alignment. This is very helpful for "flat" images.

## 🔄 Direct vs. Sequential (Neighbor) Alignment

### Direct (Reference) Mode
Every slice in the stack is compared directly to the single Reference Image. 
*   **Best for**: Stacks where features don't change much across the energy range (e.g., non-resonant imaging).

### Sequential (Neighbor) Mode
Each slice is compared to its immediate neighbor. The total shift is then accumulated relative to the reference.
*   **Best for**: Hyperspectral stacks where the contrast significantly changes or even inverts across an absorption edge. Comparing neighboring slices ensures a higher correlation at each step.

---

## 📈 Error Tracking & Smoothing

The alignment tool provides an **RMS Error Plot** and a **Shift Plot**. 

*   **Identifying Outliers**: Spikes in the Error Plot indicate slices that were poorly aligned (possibly due to a cosmic ray or a blank image).
*   **Smoothing**: Use the **Median Filter** tool on the shifts to remove sudden jumps and enforce a realistic drift trajectory.

## ✂️ Finalizing the Alignment
Once the shifts look smooth and the error is low:
1.  Click **Apply Shifts**.
2.  **Auto-Crop**: If selected, the software will automatically crop the edges of the stack to remove the "black bars" created by the shifting process.
3.  Click **Save Aligned Stack** to preserve your results.

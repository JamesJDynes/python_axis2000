# Image Repair & Cleaning

Experimental data often contains artifacts such as cosmic ray spikes ("zits"), detector readout lines, or missing regions. aXis2000 provides an interactive **Image Repair Dashboard** to clean your data professionally.

---

## 🩹 Point Repair (Despiking)

Used for removing isolated bad pixels.
1.  Open the **Image Repair** tool.
2.  Go to the **Point** tab.
3.  Choose a method: **Local Median** (most common) or **Local Average**.
4.  Click **Pick Point on Image**.
5.  Click on any bright/dark artifact in the main viewer to "heal" it using the neighborhood pixels.

## 🧵 Line Repair

Used for removing horizontal or vertical readout streaks.
1.  Go to the **Line** tab.
2.  Set the orientation (**Horizontal** for rows, **Vertical** for columns).
3.  Choose how to fill the line: **Average Neighbors** or **Copy Prev/Next**.
4.  Click **Pick Line on Image** and click on the artifact in the viewer.

---

## 🖼️ Region Healing (Inpaint)

Used for larger damaged areas or obscuring features.
1.  Go to the **Region** tab.
2.  Click **Select Region (Box)**.
3.  Drag a rectangle over the damaged area in the main viewer.
4.  aXis2000 will "inpaint" the area using the median value of its boundary pixels.

---

## ⚡ Automated Despiking

For large stacks with widespread statistical noise (salt-and-pepper noise):
1.  Go to the **Auto** tab.
2.  Set the **Z-Threshold (Sigma)**. Typical values are between 3.0 and 6.0.
    *   *Lower Sigma* = more aggressive cleaning (risk of blurring real features).
    *   *Higher Sigma* = only the most extreme spikes are removed.
3.  Click **Run Auto Despike**.

!!! warning
    Automated despiking applies to the currently displayed image or the filtered subset. Always check a few slices before applying to a large saved volume.

# PCA & Cluster Analysis

Principal Component Analysis (PCA) and Cluster Analysis (CA) are powerful unsupervised learning tools used to identify and map chemical phases in hyperspectral stacks without requiring pre-existing standards.

---

## 🧬 Principal Component Analysis (PCA)

PCA reduces the dimensionality of your data, identifying the primary sources of spectral variation.

### Workflow
1.  Open **PCA / Cluster Analysis** from the main menu.
2.  Check **Spectral Normalization** if you want to focus on spectral shape rather than absolute intensity.
3.  Click **Calculate PCA**.
4.  Examine the **Scree Plot**: It shows the variance explained by each component. The "Elbow" indicates where components transition from "real signal" to "random noise."
5.  Use the slider to browse **Eigenimages** (spatial distribution) and **Eigenvectors** (spectral signatures).

---

## 🧪 Cluster Analysis (CA)

CA groups pixels with similar spectral signatures into "clusters," effectively creating a chemical map of your sample.

### Workflow
1.  Set the **Number of Clusters** (typically 3-8).
2.  Set **PCA Components to Use**: Usually, the first 3-6 components capture the majority of the chemical signal.
3.  **Mantis Weighting (Gamma)**: Adjust this to emphasize subtle features. A value of 0.0 is unweighted; higher values (0.1–0.5) weight lower-variance components more heavily.
4.  Click **Calculate Clusters**.

### Interpreting Results
*   **Cluster Map**: Shows the spatial distribution of each phase.
*   **Average Cluster Spectra**: Shows the averaged spectral signature for all pixels in a given cluster.
*   **Pixel Percentages**: The legend displays the percentage of the total sample area covered by each cluster (e.g., `C1 (45.2%)`).

---

## 💡 Pro Tips for Analysis

*   **Export Ranges**: Always crop your stack in the **Stack Process** dialog *before* running PCA. Analyzing "empty space" outside the sample adds noise and degrades component separation.
*   **OD Conversion**: PCA/CA should almost always be performed on **Optical Density (OD)** data, not raw intensity, to ensure a linear relationship between concentration and signal.
*   **Individual Masks**: Use the **Display Cluster** slider to view binary masks for each phase. These can be exported as individual PNGs for figure preparation.

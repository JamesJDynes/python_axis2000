# User Guidance & Help System Proposals for aXis2000

This proposal outlines three architectural options for providing user help, feature guidance, and scientific documentation in **aXis2000**.

---

## 📊 Summary Comparison Table

| Criteria | Option A: Hover Tooltips | Option B: Full User Manual | Option C: Hybrid Architecture *(Recommended)* |
| :--- | :--- | :--- | :--- |
| **Primary Location** | Inside GUI (mouse hover popups) | External Web Browser / PDF | Both (In-app quick buttons linked to Manual) |
| **Scientific Depth** | Low (1-2 sentences only) | **Maximum** (Math, plots, equations) | **Maximum** (Full theory 1 click away) |
| **User Friction** | Zero-click (Instant) | Requires window switching | 1-click context sensitive (`Help` button) |
| **Visual Clutter** | High (Can block plots/controls) | None (Separate window) | Low & Clean (On-demand help) |
| **Searchability** | None | **High** (Global keyword search) | **High** (Global keyword search) |
| **OS Compatibility** | Limited in Tkinter native menus | 100% Cross-platform | 100% Cross-platform |

---

## Option A: In-App Hover Tooltips & Popups

### 🔬 How it Works
Hovering the mouse cursor over buttons, entry fields, sliders, or canvas controls triggers a small floating text box after a 500ms delay.

### ✅ Advantages
- **Instant Context**: Users get immediate feedback on what a specific button or parameter input does without leaving the application.
- **Low Effort**: Ideal for simple input rules (e.g., *"Must be an odd integer, e.g., 3, 5, 7"*).

### ⚠️ Limitations
- **No Scientific Depth**: Cannot fit mathematical equations (LaTeX), before/after plot comparisons, or multi-paragraph scientific background (e.g., explaining MMSE local variance in Lee filtering).
- **Tkinter Menu Restrictions**: OS-native menu bars in Tkinter (`File`, `Filters`, `Images`) do not natively support hover tooltips across Windows, macOS, and Linux.
- **Visual Clutter**: Floating popups can obscure underlying plot data or cursor profiles during rapid mouse navigation.

---

## Option B: Comprehensive User Manual (MkDocs / Web / PDF)

### 🔬 How it Works
Expand the existing `docs/` Markdown manual suite (powered by **MkDocs**) into a fully indexed, searchable web and PDF user manual.

### ✅ Advantages
- **Complete Scientific Rigor**: Can host complex mathematical formulas, physical definitions (Optical Density, Absorption Edges, EXAFS), before/after figures, and step-by-step analytical workflows.
- **Searchable Index**: Users can search for any keyword across the entire manual (e.g. *"Savitzky-Golay vs Boxcar"*, *"Stack Alignment"*, *"PCA Cluster Analysis"*).
- **Already Partially Built**: The repository already includes `mkdocs.yml` and the `docs/` structure (`stack_processing.md`, `filters_and_smoothing.md`, `alignment_guide.md`, `pca_ca_analysis.md`).

### ⚠️ Limitations
- **Window Switching**: Requires the user to switch from the aXis2000 application window to a web browser or PDF reader.

---

## Option C: Hybrid Architecture (Recommended Gold Standard)

### 🔬 How it Works
Combines lightweight in-app guidance for quick parameters with direct 1-click context-sensitive access to the comprehensive User Manual.

### 🎯 Core Components
1. **Context-Sensitive `Help` Buttons (`?`)**:
   - Place a small `?` or `Help` button inside complex dialog windows (Savitzky-Golay, Normalization, PCA/Cluster Analysis, FFT Clean).
   - Clicking `Help` automatically opens the user's default web browser directly to the corresponding section of the user manual (e.g. `docs/filters_and_smoothing.md#savitzky-golay`).
2. **Main Menu Help Entry**:
   - Add a **`Help -> Open User Manual`** menu command to aXis2000 that launches `docs/index.md`.
3. **Status Bar & Log Line**:
   - Display a clean 1-sentence description in the bottom log box whenever a user selects a menu function or tool mode.
4. **Targeted Input Field Tooltips**:
   - Use hover tooltips **sparingly** for specific dialog entry boxes (e.g. showing valid numerical range or integer requirements).

### ✅ Advantages
- **Best of Both Worlds**: Gives quick parameter hints directly in the GUI without cluttering the screen, while keeping full mathematical theory and step-by-step guides just 1 click away.
- **Standard in Scientific Software**: Follows established UI patterns used by software like PyMCA, Demeter/Athena, Mantis, and ImageJ.

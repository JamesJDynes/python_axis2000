# aXis2000 Mixin Architecture Overview

`axis_app_mixins_1.py` and `axis_app_mixins_2.py` are both "Mixin" classes designed to help organize the main `aXis2000` application codebase.

Because the main application (`axis_app.py`) manages a vast array of features, placing all methods into a single class file would result in a massive, unreadable monolithic file. To solve this, the developers employed the **Mixin Pattern**, splitting the functionality into these two smaller files that are combined via multiple inheritance when the application runs.

Here is how the application logic is divided based on the feature sets they handle:

## `axis_app_mixins_1.py`
This file focuses primarily on **Data Manipulation, Mathematics, and Plot Formatting**.

Key responsibilities include:
* **Math Operations**: Houses the logic for spectra math and 2D image math (e.g., Adding, Subtracting, Multiplying, and Dividing buffers).
* **Overplotting**: Contains the logic for rendering multiple 1D spectra overlaid on top of each other.
* **Calibration**: Manages the application of X/Y scale and offset adjustments to data.
* **RGB Composites**: Responsible for combining 3 separate dataset images into a single Red-Green-Blue image buffer.

## `axis_app_mixins_2.py`
This file is significantly larger and handles **Advanced Analysis, Metadata, and Exporting**.

Key responsibilities include:
* **Stack & Curve Fitting**: Functions for fitting reference spectra to 3D stacks and 1D lines.
* **Masking & Alignment**: Applying threshold masks to datasets and aligning spatial Z-stacks.
* **Saving & Exporting**: The core logic for saving buffer data into various external formats like PNG, JPG, TIFF, CSV, XAS, and SPC.
* **Clipboard Functionality**: Contains the `_copy_to_clipboard` and `_copy_data_to_clipboard` logic for moving plots and text out of the application.
* **Transformations & Metadata**: Fixing image distortion, transposing axes, setting visual aspect ratios, converting images to Optical Density (OD), and viewing structural metadata.

## Summary
While both files serve the exact same structural purpose for the application framework, they are carefully separated to keep standard mathematical and plotting routines (Mixin 1) decoupled from complex analysis algorithms and file I/O exporting (Mixin 2).

import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import zoom

def look(image, histogram=False, noplot=False, nodisplay=False, nostats=False,
         noscale=False, fit_screen=None, zoom_factor=1.0, scroll=False,
         window=0, hwindow=1):
    """
    Displays an image and relevant statistics on it.

    This is a Python conversion of the IDL procedure LOOK.

    Args:
        image (np.ndarray): The image to be displayed.
        histogram (bool or int): If True, plot histogram. Can be bin size or number of bins.
        noplot (bool): If True, compute histogram but do not plot.
        nodisplay (bool): If True, do not display the image.
        nostats (bool): If True, do not print statistics.
        noscale (bool): If True, scale from 0 to max.
        fit_screen (int): 1=shrink, 2=fit, 3=stretch.
        zoom_factor (float or tuple): Zoom factor for display.
        scroll (bool): (Not implemented) For scrollable windows.
        window (int): Figure number for the image.
        hwindow (int): Figure number for the histogram.

    Returns:
        tuple: (output, rev_ind)
               - output: Scaled image or histogram data.
               - rev_ind: (Not implemented) Reverse indices from histogram.
    """

    image = np.asarray(image)

    # --- Initial Checks ---
    if image.ndim != 2:
        nodisplay = True
        if not histogram: histogram = True

    # --- Calculate Stats ---
    min_val = 0 if noscale else np.min(image)
    max_val = np.max(image)

    # --- Prepare Image for Display ---
    display_img = image
    if not nodisplay:
        # Zooming logic (simplified from IDL)
        if isinstance(zoom_factor, (list, tuple)):
            zoom_y, zoom_x = zoom_factor
        else:
            zoom_y = zoom_x = zoom_factor

        if zoom_y != 1.0 or zoom_x != 1.0:
            display_img = zoom(image, (zoom_y, zoom_x), order=1) # order=1 is bilinear

    # --- Display Image ---
    if not nodisplay:
        plt.figure(num=window)
        plt.imshow(display_img, cmap='gray', vmin=min_val, vmax=max_val)
        plt.title(f"Image (Window {window})")
        plt.colorbar()

    # --- Print Statistics ---
    if not nostats:
        mean_val = np.mean(image)
        std_val = np.std(image)
        median_val = np.median(image)

        print(f"Image size:    {image.shape[1]} x {image.shape[0]}")
        if not nodisplay and display_img.shape != image.shape:
            print(f"Displayed size: {display_img.shape[1]} x {display_img.shape[0]}")
        print("Image statistics:")
        print(f"Min = {min_val}, Mean   = {mean_val:.2f}, Standard deviation = {std_val:.2f}")
        print(f"Max = {max_val}, Median = {median_val}")

    # --- Handle Histogram ---
    output_data = None
    rev_ind = None # Not implemented

    if histogram:
        # Determine bins
        if np.issubdtype(image.dtype, np.integer):
            bins = int(histogram) if isinstance(histogram, int) and histogram > 1 else 256
        else: # Float
            bins = int(histogram) if isinstance(histogram, int) and histogram > 1 else 256

        counts, bin_edges = np.histogram(image, bins=bins, range=(min_val, max_val))
        bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

        output_data = np.vstack([bin_centers, counts])

        if not noplot:
            if not nodisplay and hwindow == window:
                hwindow += 1
            plt.figure(num=hwindow)
            plt.plot(bin_centers, counts, drawstyle='steps-mid')
            plt.title(f"Histogram (Window {hwindow})")
            plt.xlabel("Image Intensity")
            plt.ylabel("Frequency")
            plt.grid(True)

    # --- Prepare Output ---
    if output_data is None:
        # Scale image to 0-255 for output if no histogram
        scaled_img = 255 * (display_img - min_val) / (max_val - min_val)
        output_data = scaled_img.astype(np.float32)

    # Show plots if any were created
    if not nodisplay or (histogram and not noplot):
        plt.show()

    return output_data, rev_ind

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing look ---")

    # Create a dummy image
    img = np.random.rand(100, 120) * 150 + 50
    img[10, 10] = 255 # Add a hot pixel

    # --- Test 1: Display image and stats ---
    print("\n1. Displaying image, stats, and histogram...")
    look(img, histogram=True, window=1, hwindow=2)

    # --- Test 2: No display, just stats and histogram plot ---
    print("\n2. No image display, just stats and histogram...")
    output, _ = look(img, nodisplay=True, histogram=True, hwindow=3)
    print(f"  Histogram output shape: {output.shape}")
    assert output.shape[0] == 2

    # --- Test 3: Zoomed image output ---
    print("\n3. Zoomed image output...")
    output, _ = look(img, nostats=True, zoom_factor=0.5)
    print(f"  Original shape: {img.shape}")
    print(f"  Zoomed output shape: {output.shape}")
    assert output.shape == (50, 60)

    print("\nTest complete.")

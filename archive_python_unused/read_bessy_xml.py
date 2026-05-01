import numpy as np
import os
import xml.etree.ElementTree as ET
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_bessy_xml(file=None, nof=False, **kwargs):
    """
    Reads a BESSY TXM image, which consists of an XML metadata file
    and a separate raw data file.
    """
    if not file:
        fltr = "*.xml"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select BESSY XML file",
            filetypes=[("XML files", fltr)]
        )
    if not file:
        return 0

    try:
        # --- Parse XML Metadata File ---
        tree = ET.parse(file)
        root = tree.getroot()

        # Find the 'Image' element
        image_element = root.find('Image')
        if image_element is None:
            raise ValueError("Could not find 'Image' element in XML file.")

        # Extract metadata
        width = int(image_element.get('width'))
        height = int(image_element.get('height'))
        bpp = int(image_element.get('BPP')) # Bits Per Pixel
        raw_file_name = image_element.get('File')
        
        # Find energy
        energy_element = root.find('.//Parameter[@name="energy"]')
        energy = float(energy_element.get('value')) if energy_element is not None else 0.0
        
        # Find pixel size
        pixelsize_element = root.find('.//Parameter[@name="pixelsize"]')
        pixel_size = float(pixelsize_element.get('value')) if pixelsize_element is not None else 1.0

        # --- Read Raw Data File ---
        data_path = os.path.dirname(file)
        raw_file_path = os.path.join(data_path, raw_file_name)

        # Determine numpy data type from bits per pixel
        if bpp == 32:
            dtype = np.float32
        elif bpp == 16:
            dtype = np.uint16
        elif bpp == 8:
            dtype = np.uint8
        else:
            raise ValueError(f"Unsupported BPP: {bpp}")

        # Read the raw binary data
        d = np.fromfile(raw_file_path, dtype=dtype)
        
        # Reshape and transpose
        if len(d) >= width * height:
            # Reshape to (height, width) as is standard, then transpose for aXis (width, height)
            d = d[:width*height].reshape(height, width).T
        else:
            raise ValueError("Raw data file size does not match dimensions in XML.")

        # --- Create Axes and Structure ---
        x_axis = np.arange(width) * pixel_size
        y_axis = np.arange(height) * pixel_size

        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': d.astype(float),
            'e': energy,
            'xl': f'X (um, pixel size: {pixel_size:.3f})',
            'yl': 'Y (um)',
            'dl': os.path.basename(file)
        }
        
        return s

    except Exception as e:
        print(f"Error reading BESSY XML/RAW file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_bessy_xml ---")

    # Create dummy files
    xml_file = "test.xml"
    raw_file = "test.raw"
    
    # Create XML metadata file
    with open(xml_file, "w") as f:
        f.write('<ROOT>\n')
        f.write('  <Image width="3" height="2" BPP="32" File="test.raw" />\n')
        f.write('  <Parameters>\n')
        f.write('    <Parameter name="energy" value="500.123" />\n')
        f.write('    <Parameter name="pixelsize" value="0.025" />\n')
        f.write('  </Parameters>\n')
        f.write('</ROOT>\n')

    # Create dummy raw data file (3x2 image, float32)
    data = np.array([1.1, 2.2, 3.3, 4.4, 5.5, 6.6], dtype=np.float32)
    data.tofile(raw_file)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: xml_file

    # Run the function
    result = read_bessy_xml()

    if result:
        print("\nSuccessfully read BESSY XML/RAW file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['e']}")
        print(f"  Data at (0,1): {result['d'][0,1]}")

        # Verification
        assert result['d'].shape == (3, 2)
        assert np.isclose(result['e'], 500.123)
        # Data is read row-by-row, reshaped to (h,w), then transposed to (w,h)
        # Original 1D: [1.1, 2.2, 3.3, 4.4, 5.5, 6.6]
        # Reshaped (2,3): [[1.1, 2.2, 3.3], [4.4, 5.5, 6.6]]
        # Transposed (3,2): [[1.1, 4.4], [2.2, 5.5], [3.3, 6.6]]
        assert np.isclose(result['d'][0, 1], 4.4)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(xml_file): os.remove(xml_file)
    if os.path.exists(raw_file): os.remove(raw_file)

    print("\nTest complete.")

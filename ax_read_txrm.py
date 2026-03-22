from PIL import Image, TiffTags
import numpy as np
from tkinter import filedialog
import os

def ax_read_txrm(filename=None, silent=False):
    """
    Reads a Zeiss TXRM file (.txrm), which is a TIFF file with specific metadata tags.
    
    Args:
        filename (str, optional): The path to the .txrm file. If not provided,
                                  a file dialog is opened.
        silent (bool): If True, suppress print statements.
        
    Returns:
        dict: An aXis-compatible 2D data structure, or None on failure.
    """
    
    if not filename:
        filename = filedialog.askopenfilename(
            title="Select TXRM file",
            filetypes=[("TXRM files", "*.txrm"), ("TIFF files", "*.tif"), ("All files", "*.*")]
        )
        
    if not filename:
        if not silent:
            print("File selection cancelled.")
        return None

    try:
        with Image.open(filename) as img:
            # --- Read Image Data ---
            # Convert to a numpy array
            data = np.array(img)
            
            # --- Read Metadata from TIFF Tags ---
            meta = {TiffTags.lookup(key).name: value for key, value in img.tag.items()}
            
            # Extract specific values needed for the aXis structure
            # The tag IDs (like 34118 for 'Zeiss_Header') are specific to the format.
            
            # ImageWidth and ImageLength are standard TIFF tags
            nx = meta.get('ImageWidth', data.shape[1])
            ny = meta.get('ImageLength', data.shape[0])
            
            # Pixel size is often in a custom header string.
            # We need to parse the 'Zeiss_Header' tag (ID 34118).
            zeiss_header_str = meta.get('Zeiss_Header', '')
            
            pixel_size_nm = 1.0 # Default
            energy_ev = 0.0
            
            if zeiss_header_str:
                # This is a simplified parser. A real one would be more robust.
                lines = zeiss_header_str.split('\\r\\n')
                for line in lines:
                    if 'PixelSize' in line:
                        try:
                            # Example: "PixelSize=6.35e-08" (in meters)
                            val_str = line.split('=')[1]
                            pixel_size_m = float(val_str)
                            pixel_size_nm = pixel_size_m * 1e9
                        except (IndexError, ValueError):
                            pass
                    if 'Energy' in line:
                        try:
                            # Example: "Energy=5400" (in eV)
                            val_str = line.split('=')[1]
                            energy_ev = float(val_str)
                        except (IndexError, ValueError):
                            pass
            
            # --- Create aXis Structure ---
            # Create coordinate axes in micrometers (um)
            x_axis = np.arange(nx) * (pixel_size_nm / 1000.0)
            y_axis = np.arange(ny) * (pixel_size_nm / 1000.0)
            
            # The data array from Pillow is (height, width), which is (ny, nx).
            # aXis often expects (cols, rows), so we might need to transpose.
            # Let's stick to (rows, cols) for numpy convention and adjust plotting if needed.
            
            axis_struct = {
                't': '2d',
                'd': data,
                'x': x_axis,
                'y': y_axis,
                'e': energy_ev,
                'xl': 'X (um)',
                'yl': 'Y (um)',
                'dl': os.path.basename(filename)
            }
            
            if not silent:
                print(f"Successfully read {filename}")
                print(f"  Dimensions: {nx} x {ny}")
                print(f"  Pixel Size: {pixel_size_nm:.2f} nm")
                print(f"  Energy: {energy_ev} eV")
                
            return axis_struct
            
    except Exception as e:
        if not silent:
            print(f"An error occurred while reading the TXRM file: {e}")
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_read_txrm ---")
    
    # 1. Create a dummy TXRM/TIFF file with the necessary tags
    dummy_file = "test.txrm"
    
    # Create some image data
    image_data = np.arange(100 * 50, dtype=np.uint16).reshape(50, 100) # (rows, cols)
    
    # Create the custom Zeiss header string
    zeiss_header = (
        "Version=1\\r\\n"
        "PixelSize=1.0e-08\\r\\n" # 10 nm
        "Energy=850.5\\r\\n"
        "ExposureTime=2.0\\r\\n"
    )
    
    # Define the custom tag info
    # Tag ID 34118 is for the Zeiss header
    zeiss_tag_id = 34118
    
    try:
        # Save the image as a TIFF with the custom tag
        img_to_save = Image.fromarray(image_data)
        
        # Pillow's save method can take an argument for custom tags
        tiffinfo = {zeiss_tag_id: zeiss_header}
        
        img_to_save.save(dummy_file, tiffinfo=tiffinfo)
        
        print(f"Created dummy file '{dummy_file}' for testing.")
        
        # 2. Test the function
        # Mock the file dialog to return our dummy file
        filedialog.askopenfilename = lambda **kwargs: dummy_file
        
        loaded_data = ax_read_txrm()
        
        # 3. Verify the results
        if loaded_data:
            print("\nVerification:")
            assert loaded_data['d'].shape == (50, 100)
            assert np.isclose(loaded_data['e'], 850.5)
            # Check pixel size (x-axis length should be nx * pixel_size_um)
            expected_x_range = 100 * (10 / 1000.0)
            assert np.isclose(loaded_data['x'][-1], expected_x_range, atol=0.01)
            
            print("Test passed.")
        else:
            print("Test failed.")
            
    except Exception as e:
        print(f"Test harness failed: {e}")
        
    finally:
        # 4. Cleanup
        if os.path.exists(dummy_file):
            os.remove(dummy_file)

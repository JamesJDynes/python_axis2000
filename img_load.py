# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
from PIL import Image
import tkinter as tk
from tkinter import filedialog
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def ax_color():
    """Placeholder for setting a standard color scheme."""
    pass

def img_load(file=None, nof=False, values=False, silent=False, 
             tif=False, bmp=False, gif=False, jpg=False, png=False, 
             elmitec=False, lox=False, **kwargs):
    """
    Reads an image from various formats and returns it as an aXis structure.
    
    Args:
        file (str, optional): Filename to read.
        values (bool or int): If True, return a 2D structure (grayscale).
                              If > 1, use only the Red channel.
        ... (other format flags)
        
    Returns:
        dict: An aXis 2d or 3d structure, or 0 on failure.
    """
    
    if not file:
        # Build file types for dialog
        filetypes = [
            ("Image files", "*.tif *.bmp *.gif *.jpg *.png *.lox"),
            ("TIFF", "*.tif"), ("BMP", "*.bmp"), ("GIF", "*.gif"),
            ("JPEG", "*.jpg"), ("PNG", "*.png"), ("LOX", "*.lox"),
            ("All files", "*.*")
        ]
        file = filedialog.askopenfilename(title='Select image file', filetypes=filetypes)
    
    if not file: return 0
    
    try:
        # --- Read Image using Pillow ---
        img = Image.open(file)
        
        # --- Handle LOX format (special TIFF) ---
        if lox or file.lower().endswith('.lox'):
            # The IDL code reads a .tif file with the same base name.
            base, _ = os.path.splitext(file)
            tif_file = base + '.tif'
            if not os.path.exists(tif_file):
                print(f"Error: Corresponding TIF file not found for {file}")
                return 0
            
            img = Image.open(tif_file)
            # Lox format seems to be 16-bit data stored in R and G channels
            img_arr = np.array(img)
            r_ch = img_arr[:, :, 0].astype(np.uint16)
            g_ch = img_arr[:, :, 1].astype(np.uint16)
            data = r_ch + 256 * g_ch
            # IDL reverses vertically
            data = np.flipud(data)
            
        else:
            # --- Standard Image Formats ---
            # Convert to a numpy array
            data = np.array(img)
            # IDL code often reverses images vertically
            if data.ndim >= 2:
                data = np.flipud(data)

        # --- Structure Creation ---
        fileshort = os.path.basename(file)
        
        if data.ndim == 3 and data.shape[2] >= 3: # RGB or RGBA image
            ny, nx, nc = data.shape
            
            if values:
                if values > 1: # Use only Red channel
                    d = data[:, :, 0].astype(float)
                else: # Convert to grayscale
                    # Using standard luminance conversion
                    d = (0.299 * data[:, :, 0] + 
                         0.587 * data[:, :, 1] + 
                         0.114 * data[:, :, 2]).astype(float)
                
                s = {
                    't': '2d', 'x': np.arange(nx), 'y': np.arange(ny),
                    'e': 5.0, 'd': d.T, # Transpose to match IDL (x,y)
                    'xl': '', 'yl': '', 'dl': fileshort
                }
            else: # Return 3D structure
                # Axis2000 (Python) convention for stacks is (nx, ny, nz).
                # Pillow array is (ny, nx, 3).
                # Transpose to (nx, ny, 3).
                d_axis = data[:, :, :3].transpose(1, 0, 2)
                s = {
                    't': '3d', 'x': np.arange(nx), 'y': np.arange(ny), 'z': np.arange(3),
                    'e': 5.0, 'd': d_axis,
                    'r': np.arange(256), 'g': np.arange(256), 'b': np.arange(256),
                    'xl': 'X-pixels', 'yl': 'Y-pixels', 'zl': 'Channel',
                    'dl': fileshort
                }
        else: # Grayscale or single-channel image
            ny, nx = data.shape
            s = {
                't': '2d', 'x': np.arange(nx), 'y': np.arange(ny),
                'e': 5.0, 'd': data.astype(float).T, # Transpose
                'xl': '', 'yl': '', 'dl': fileshort
            }
            
        if not silent:
            axis_log(f'image read from: {fileshort}')
            
        ax_color()
        return s

    except Exception as e:
        print(f"Error loading image {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing img_load ---")
    
    # Create a dummy image file
    dummy_file = "test_image.png"
    dummy_img_data = (np.random.rand(100, 100, 3) * 255).astype(np.uint8)
    Image.fromarray(dummy_img_data).save(dummy_file)
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # --- Test 1: Load as 3D (RGB) ---
    print("\n1. Loading as 3D (RGB)...")
    result_3d = img_load()
    if result_3d:
        print(f"  Result type: {result_3d['t']}")
        print(f"  Data shape: {result_3d['d'].shape}")
        assert result_3d['t'] == '3d'
        assert result_3d['d'].shape == (3, 100, 100)
        
    # --- Test 2: Load as 2D (grayscale) ---
    print("\n2. Loading as 2D (grayscale)...")
    result_2d = img_load(values=True)
    if result_2d:
        print(f"  Result type: {result_2d['t']}")
        print(f"  Data shape: {result_2d['d'].shape}")
        assert result_2d['t'] == '2d'
        assert result_2d['d'].shape == (100, 100)
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
        
    print("\nTest complete.")

import numpy as np
from numpy.fft import fftn, fftshift
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def axb_load(file=None, title=''):
    print(f"Loading AXB file: {file}")
    # Return dummy data
    nx, ny = 100, 100
    return {'t': '2d', 'd': np.random.rand(nx, ny), 'x': np.arange(nx), 'y': np.arange(ny), 'dl': 'Test Image'}

def make_square(data_struct):
    """Placeholder to make an image square."""
    print("Making image square...")
    return data_struct

def axis_log(message):
    print(f"LOG: {message}")

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def splot(s, **kwargs):
    print(f"Plotting {s.get('dl', 'spectrum')}")

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def savgol_filter(y, window_length, polyorder):
    """A simple wrapper for scipy's Savitzky-Golay filter if available."""
    try:
        from scipy.signal import savgol_filter as sp_savgol
        return sp_savgol(y, window_length, polyorder)
    except ImportError:
        print("Warning: Scipy not found. Smoothing is disabled.")
        return y

def ax_find_ring_area(map_dist, r, width_ring):
    """Finds indices of pixels within a specified annulus."""
    ring_area_indices = np.where((map_dist >= r) & (map_dist <= r + width_ring))
    # Return indices in a format that can be used to index a 2D array
    return ring_area_indices

def ax_frc(image=None, file=None, check=False, group=None):
    """
    Computes the Fourier Ring Correlation of an image to estimate spatial resolution.
    """
    
    # --- Load Image ---
    if image is not None:
        if image.get('t') == '2d':
            tmp = image
            im = image['d']
            fileshort = image.get('dl', 'image').split()[0]
        else:
            axis_log('FRC: only works with images')
            return None
    else:
        if not file:
            file = pickfile2(title="Select image file", filetypes=[("AXB files", "*.axb"), ("All files", "*.*")])
        if not file: return None
        
        tmp = axb_load(file=file)
        im = tmp['d']
        fileshort = os.path.splitext(os.path.basename(file))[0]

    # --- Preprocessing ---
    # Ensure image is square
    if im.shape[0] != im.shape[1]:
        tmp = make_square(tmp)
        im = tmp['d']
        
    nx, ny = im.shape
    axis_log(f'Image size is {nx} * {ny}')
    
    pixnm = (tmp['x'][1] - tmp['x'][0]) * 1000.0 if len(tmp['x']) > 1 else 1.0
    axis_log(f'pixel size (nm) is {pixnm}')

    # Split into even and odd subsets
    hx, hy = nx // 2, ny // 2
    imo = im[1::2, 1::2] # Odd rows, odd columns
    ime = im[0::2, 0::2] # Even rows, even columns
    
    # The IDL code shifts one of the images. This is crucial for FRC.
    # image2 = shift(ime, -1, 0) -> shift left by 1
    image1 = imo
    image2 = np.roll(ime, -1, axis=1)
    
    # Ensure they are square
    maxSize = min(image1.shape)
    image1 = image1[:maxSize, :maxSize]
    image2 = image2[:maxSize, :maxSize]
    
    # --- Fourier Grid ---
    freq_nyq = int(np.floor(maxSize / 2.0))
    
    x = np.arange(-np.floor(maxSize / 2.0), np.ceil(maxSize / 2.0))
    y = np.arange(-np.floor(maxSize / 2.0), np.ceil(maxSize / 2.0))
    xx, yy = np.meshgrid(x, y)
    map_dist = np.sqrt(xx**2 + yy**2)
    
    # --- FFTs ---
    fft_image1 = fftshift(fftn(image1))
    fft_image2 = fftshift(fftn(image2))
    
    # --- FRC Calculation ---
    width_ring = get_num(prompt='FRC - ring width (0.2 - 1)', val=0.8, group=group)
    radius = 3.0
    
    C1, C2, C3, n = [], [], [], []
    
    while radius + width_ring < freq_nyq:
        ring_indices = ax_find_ring_area(map_dist, radius, width_ring)
        
        aux1 = fft_image1[ring_indices]
        aux2 = fft_image2[ring_indices]
        
        if aux1.size > 0:
            C1.append(np.sum(aux1 * np.conj(aux2)))
            C2.append(np.sum(np.abs(aux1)**2))
            C3.append(np.sum(np.abs(aux2)**2))
            n.append(len(aux1))
            
        radius += width_ring
        
    C1, C2, C3, n = np.array(C1), np.array(C2), np.array(C3), np.array(n)
    
    FRC = np.abs(C1) / np.sqrt(C2 * C3)
    
    # Smooth FRC curve
    FRCs = savgol_filter(FRC, 3, 1) # Window size 3, polyorder 1
    
    # Half-bit curve
    half_bit = (0.2071 + 1.9102 / np.sqrt(n)) / (1.2071 + 0.9102 / np.sqrt(n))
    
    # --- Prepare for plotting ---
    nbins = len(FRC)
    xmax = 1.414 / pixnm # This seems to be a specific scaling factor
    x_axis = np.linspace(0, xmax, nbins)
    half_height = np.ones(nbins) * 0.5
    
    FRCaxb = {'t': '1d', 'x': x_axis, 'd': FRC, 'dl': f"{fileshort} FRC"}
    FRCaxbs = {'t': '1d', 'x': x_axis, 'd': FRCs, 'dl': f"{fileshort} FRC-S"}
    halfh = {'t': '1d', 'x': x_axis, 'd': half_height, 'dl': "Half-height"}
    halfb = {'t': '1d', 'x': x_axis, 'd': half_bit, 'dl': "Half-bit"}
    
    # --- Display ---
    if group: # If called from AXIS
        HANDLE_VALUE(7, FRCaxb, set_val=True)
        PlotBuf(7)
        HANDLE_VALUE(8, halfh, set_val=True)
        PlotBuf(8)
        HANDLE_VALUE(9, halfb, set_val=True)
        PlotBuf(9)
        HANDLE_VALUE(0, FRCaxbs, set_val=True)
        AXIS_STATE['CurBuf'] = 0
        PlotBuf(0)
    else:
        # Standalone plot
        try:
            import matplotlib.pyplot as plt
            plt.figure(figsize=(8, 6))
            plt.plot(x_axis, FRC, 'o-', label='FRC')
            plt.plot(x_axis, FRCs, 'r-', lw=2, label='FRC Smoothed')
            plt.plot(x_axis, half_height, 'k--', label='0.5 Threshold')
            plt.plot(x_axis, half_bit, 'g-', label='Half-bit Threshold')
            plt.ylim(0, 1.05)
            plt.xlabel("Spatial Frequency (1/nm)")
            plt.ylabel("Fourier Ring Correlation")
            plt.title(f"FRC of {fileshort}")
            plt.legend()
            plt.grid(True)
            plt.show()
        except ImportError:
            print("Matplotlib not found. Cannot create standalone plot.")
            
    return FRCaxbs

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_frc ---")
    
    # Create a dummy image
    img_data = np.random.rand(128, 128)
    img_struct = {'t': '2d', 'd': img_data, 'x': np.arange(128), 'y': np.arange(128), 'dl': 'TestImage'}
    
    ax_frc(image=img_struct)
    
    print("\nTest complete.")

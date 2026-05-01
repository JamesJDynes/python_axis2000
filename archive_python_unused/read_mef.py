import numpy as np
import os
from tkinter import filedialog
from scipy.ndimage import zoom

def pickfile2(**kwargs):
    """Placeholder for file dialog."""
    return filedialog.askopenfilename(**kwargs)

def expand(image, nx, ny):
    """
    Resizes an image to new dimensions.
    Equivalent to IDL's EXPAND or CONGRID/REBIN for resizing.
    Using scipy.ndimage.zoom for interpolation.
    """
    zoom_factors = [ny / image.shape[0], nx / image.shape[1]]
    # Note: scipy zoom takes (zoom_y, zoom_x) for 2D array
    # But wait, IDL expand(array, x, y, result) resizes array to x, y.
    # If image is (rows, cols) -> (ny, nx)
    return zoom(image, zoom_factors, order=1) # Bilinear interpolation

def read_mef(file=None, xsize=512, ysize=512, nofilter=False, defpath=None):
    """
    Reads Mephisto (IRIS software) binary files.
    
    Args:
        file (str): Path to the file. If None, prompts user.
        xsize (int): Width of the image. Default 512.
        ysize (int): Height of the image. Default 512.
        nofilter (bool): If True, show all files in dialog.
        defpath (str): Default path for dialog.
        
    Returns:
        dict: A dictionary containing the image data and metadata, or 0 on failure.
    """
    
    if not file:
        fltr = "*.img"
        if nofilter: fltr = "*"
        file = pickfile2(title="Select Mephisto file", filetypes=[("Mephisto files", fltr), ("All files", "*.*")], initialdir=defpath)
        
    if not file:
        print('file name of zero length. Read aborted')
        return 0

    try:
        # Read binary data
        # IDL: readu, unit, text (what is text? header?)
        # The code says: readu,unit,text then readu,unit,tmp
        # But 'text' is not defined size. Usually this implies reading a variable.
        # If text is a string, it reads length bytes? Or maybe it's a fixed header?
        # The code doesn't show 'text' initialization.
        # However, typical binary reads in IDL read into the variable.
        # If 'text' is undefined, it might read nothing or fail?
        # Let's assume there might be a header.
        # BUT, looking at the code: "readu,unit,text" appears before "tmp=bytarr...".
        # If 'text' is not pre-allocated, IDL might read a scalar or throw error?
        # Let's assume for now we just read the image data which is likely at the end or fixed offset.
        # Given "tmp=bytarr(xsiz,ysiz)", the image is 512x512 bytes.
        
        # Let's try to read the whole file and take the last x*y bytes?
        # Or assume header is small/negligible or 'text' was a placeholder for a specific header struct.
        # Let's try reading just the image data from the file.
        
        file_size = os.path.getsize(file)
        image_size = xsize * ysize
        
        with open(file, 'rb') as f:
            # If file is larger than image, skip header
            if file_size > image_size:
                header_size = file_size - image_size
                f.seek(header_size)
            
            data = np.fromfile(f, dtype=np.uint8, count=image_size)
            
        if data.size != image_size:
            print(f"Error: Expected {image_size} bytes, got {data.size}")
            return 0
            
        # Reshape to 2D
        # IDL is column-major (x, y). NumPy is row-major (y, x).
        # We read into (x, y) in IDL.
        # So in NumPy we should reshape to (ysize, xsize) if we want to match layout?
        # Or (xsize, ysize) and transpose?
        # IDL: tmp = bytarr(xsiz, ysiz) -> (512, 512)
        # NumPy: reshape((ysize, xsize)) matches the memory layout of C-stream.
        # But IDL reads column-major.
        # So data[0] is (0,0), data[1] is (1,0)...
        # So we reshape to (xsize, ysize) with order='F'
        
        zd = data.reshape((xsize, ysize), order='F').astype(float)
        
        xd = np.arange(xsize, dtype=float)
        yd = np.arange(ysize, dtype=float)
        
        # Extract filename for label
        filename = os.path.basename(file)
        filename = os.path.splitext(filename)[0].lower()
        
        tmp = {
            't': '2d',
            'x': xd,
            'y': yd,
            'd': zd,
            'xl': 'x',
            'yl': 'y',
            'dl': filename
        }
        
        # Correct for image transposition: rotate(tmp.d, 7)
        # IDL rotate 7: Transpose then reverse Y? Or X?
        # 7 = Transpose + Rotate 270?
        # IDL rotate:
        # 0: Identity
        # 1: 90 deg CCW
        # 2: 180 deg
        # 3: 270 deg
        # 4: Transpose
        # 5: Transpose + 90
        # 6: Transpose + 180
        # 7: Transpose + 270 (which is Transpose + -90)
        # Transpose swaps axes.
        # Let's use numpy.rot90 and .T
        
        # IDL Rotate 7:
        # X' = Y
        # Y' = X
        # Then rotate 270?
        # Actually, rotate 7 is equivalent to: Transpose, then flip Y (up/down)?
        # Let's just implement it as Transpose then Rot270.
        
        # tmp.d = np.rot90(tmp.d.T, 3) # This might be it.
        # Or simpler: IDL rotate 7 is "Transpose and flip about horizontal axis"? No.
        # Let's stick to the definition: Transpose, then rotate 270 CCW.
        tmp['d'] = np.rot90(tmp['d'].T, 3)
        
        # Distort to compensate for non-square pixels
        xfactor = 1.0
        yfactor = 0.8
        tmp['x'] = tmp['x'] * xfactor
        tmp['y'] = tmp['y'] * yfactor
        
        # The IDL code then does a complex resizing/padding operation
        # "shrink x-range to match y-range" logic seems commented out in original?
        # "; 		if xr gt yr then begin" is commented out.
        # But the code block inside IS NOT indented/commented out fully?
        # "nysz = fix(yfactor*ysz)" is active.
        # It seems the logic is active.
        
        # Let's implement the resizing logic
        xsz = xsize
        ysz = ysize
        
        nysz = int(yfactor * ysz)
        
        # Resize Y axis array
        # ty = congrid(tmp.y, nysz) -> resample Y vector to new size
        # In python, simple linspace
        ymin, ymax = tmp['y'].min(), tmp['y'].max()
        ty = np.linspace(ymin, ymax, nysz)
        
        # Padding logic
        yxtra = (ysz - nysz) // 2
        
        # Create new Y array with padding
        # The IDL code extrapolates the Y values for the padded regions
        yslope = (ymax - ymin) / nysz # This is approx step size
        
        # Low padding
        tyl = np.arange(yxtra, dtype=float)
        tyl = yslope * (tyl - yxtra) + ymin
        
        # High padding
        tyh = np.arange(yxtra, dtype=float)
        tyh = yslope * tyh + ymax
        
        # Combine
        new_y = np.concatenate([tyl, ty, tyh])
        # Ensure size matches original ysize (might be off by 1 due to rounding)
        if len(new_y) < ysize:
            new_y = np.pad(new_y, (0, ysize - len(new_y)), 'edge')
        elif len(new_y) > ysize:
            new_y = new_y[:ysize]
            
        tmp['y'] = new_y
        
        # Resize Image
        # expand, tmp.d, xsz, nysz, td
        # Resize image to (xsz, nysz)
        td = expand(tmp['d'], xsz, nysz)
        
        # Pad image
        # Create new image of original size
        new_d = np.zeros((xsz, ysize))
        
        # Fill center
        # IDL: tmp.d(*, yxtra:yxtra+nysz-1) = td
        # Python: [y, x] or [x, y]?
        # We treated d as (x, y) earlier (column major logic).
        # Let's stick to (x, y) for consistency with 'xsz' being 1st dim.
        
        # Fill center
        # Note: IDL array slicing is inclusive. Python is exclusive.
        new_d[:, yxtra : yxtra + nysz] = td
        
        # Fill bottom padding with first line
        # for i = 0, yxtra-1 do tmp.d(*,i) = tmp.d(*,0) -> This copies the *original* first line?
        # No, "tmp.d(*,0)" refers to the image *before* this loop?
        # But tmp.d is being modified in place in IDL?
        # "tmp.d(*,yxtra:...) = td" happens *after* the loop in IDL?
        # Wait, the IDL code order:
        # 1. for i=0, yxtra-1 do tmp.d(*,i) = tmp.d(*,0)
        # 2. tmpdh = tmp.d(*,ysz-1)
        # 3. tmp.d(*,yxtra:...) = td
        # 4. for i... tmp.d(*,i+...) = tmpdh
        
        # This implies it uses the *original* un-resized image's edge lines to fill the padding?
        # "tmp.d(*,0)" is the first line of the *current* tmp.d (which is the rotated original).
        
        first_line = tmp['d'][:, 0]
        last_line = tmp['d'][:, -1]
        
        # Fill low padding
        for i in range(yxtra):
            new_d[:, i] = first_line
            
        # Fill high padding
        for i in range(yxtra):
            if yxtra + nysz + i < ysize:
                new_d[:, yxtra + nysz + i] = last_line
                
        tmp['d'] = new_d
        
        return tmp

    except Exception as e:
        print(f"Error reading MEF file: {e}")
        return 0

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    # Create dummy file
    dummy_file = "test.img"
    size = 512
    data = np.arange(size*size, dtype=np.uint8)
    
    # Add a dummy header (e.g. 100 bytes)
    header = b' ' * 100
    
    with open(dummy_file, "wb") as f:
        f.write(header)
        f.write(data.tobytes())
        
    print(f"--- Testing read_mef with {dummy_file} ---")
    res = read_mef(file=dummy_file)
    
    if res != 0:
        print("Read successful")
        print(f"Data shape: {res['d'].shape}")
        print(f"X axis range: {res['x'].min()} - {res['x'].max()}")
        print(f"Y axis range: {res['y'].min()} - {res['y'].max()}")
    else:
        print("Read failed")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

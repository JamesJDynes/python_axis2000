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

import os
import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def axb_load(file='', silent=False):
    print(f"Loading AXB file: {file}")
    # Return a dummy structure
    dummy_data = np.ones((100, 100))
    return {'t': '2d', 'd': dummy_data}

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def axis_log(message):
    # In a real app, this would write to the Uprompt widget
    print(message)

def get_num(prompt='', title='', group=None):
    return simpledialog.askfloat(title, prompt)

def ax_9pad():
    """
    Evaluates signal in each pad of a 9-pad pattern and returns the results.
    """
    mask_file = pickfile2(filetypes=[("AXB files", "*.axb")], title='Select pad mask file (e.g., ...mask0.axb)')
    if not mask_file:
        return None, None

    tmp_mask = axb_load(file=mask_file, silent=True)
    if not tmp_mask:
        return None, None

    npixel = np.zeros(10)
    average = np.zeros(10)
    stand_dev = np.zeros(10)

    cur_buf_a = AXIS_STATE.get('CurBuf', 0)
    damage_data_struct = AXIS_STATE.get('Data', [])[cur_buf_a]
    if not damage_data_struct or damage_data_struct.get('t') != '2d':
        axis_log("Current buffer does not contain a valid 2D image.")
        return None, None
        
    damage = damage_data_struct['d']
    fileshort = damage_data_struct.get('dl', 'image')
    
    t = ax_name(mask_file)
    base = os.path.join(t[0], t[1][:-1]) 

    axis_log('Pad   area    mean (std dev)')
    
    for i in range(10):
        file = f"{base}{i}.axb"
        if not os.path.exists(file):
            axis_log(f"Warning: Mask file not found, skipping: {file}")
            continue
            
        tmp = axb_load(file=file, silent=True)
        mask = tmp['d']
        
        masked_damage = damage * mask
        
        nz_indices = np.where(masked_damage != 0)
        n_pix = len(nz_indices[0])
        
        if n_pix > 0:
            dat_tmp = masked_damage[nz_indices]
            mean_val = np.mean(dat_tmp)
            sdev = np.std(dat_tmp)
        else:
            mean_val, sdev = 0, 0
            
        npixel[i] = n_pix
        average[i] = mean_val
        stand_dev[i] = sdev

        text = f"{i:<2}  {n_pix:<8} px   {mean_val:11.3g} ({sdev:11.3g})"
        axis_log(text)

    tm = get_num(prompt='Time multiplier (ms)', title='9-pad generation time multiplier')
    if tm is None: return None, None

    x = np.array([0, 0.0125, 0.025, 0.05, 0.1, 0.25, 0.375, 0.5, 0.75, 1.0])
    x = x * tm / 1000.0 # Convert to seconds

    damage_spec = {
        't': '1d', 'd': average, 'x': x, 
        'yl': 'Damage signal', 'xl': 'Pad exposure time (s)',
        'dn': average, 'dl': f"{fileshort} 9-pad"
    }
    
    sdev_spec = {
        't': '1d', 'd': stand_dev, 'x': x, 
        'yl': 'Std Dev', 'xl': 'Pad exposure time (s)',
        'dn': stand_dev, 'dl': f"{fileshort} 9-pad std_dev"
    }
    
    return damage_spec, sdev_spec

if __name__ == "__main__":
    # This test demonstrates the function's return values.
    # It requires mocking the file dialog and the AXIS state.
    print("This module is intended to be called from aXis2000.")
    
    # Example of how to call it:
    # AXIS_STATE['CurBuf'] = 1
    # AXIS_STATE['Data'][1] = {'t': '2d', 'd': np.random.rand(100,100), 'dl': 'test_img'}
    # filedialog.askopenfilename = lambda **kwargs: "dummy_mask0.axb"
    # simpledialog.askfloat = lambda **kwargs: 1000.0
    # dmg_spec, sdev_spec = ax_9pad()
    # if dmg_spec:
    #     print("Damage Spectrum:", dmg_spec['d'])
    #     print("Std Dev Spectrum:", sdev_spec['d'])

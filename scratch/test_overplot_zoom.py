import numpy as np
import os
import sys

# Add root directory to python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock Tkinter and matplotlib backends before importing modules that use them
import tkinter as tk
from unittest.mock import MagicMock

# Create a mock master / window
root = tk.Tk()
root.withdraw() # hide window

from axis_com import AXIS_STATE, BUFFER_COLORS
from plotbuf import PlotBuf

# Initialize fake matplotlib Figure and Canvas
import matplotlib.pyplot as plt
fig = plt.figure()
ax = fig.add_subplot(111)

canvas = MagicMock()
AXIS_STATE['fig_main'] = fig
AXIS_STATE['canvas_main'] = canvas
AXIS_STATE['ax_main'] = ax
AXIS_STATE['master'] = root
AXIS_STATE['option_vars'] = {
    'Axes': tk.BooleanVar(value=True),
    'Symbols': tk.BooleanVar(value=False),
    'ScaleBar': tk.BooleanVar(value=True),
    'Equal': tk.BooleanVar(value=True),
}

# Set up some dummy 1D data in buffers 1 and 2
AXIS_STATE['Data'] = [None] * 10
AXIS_STATE['Data'][1] = {
    't': '1d',
    'x': np.linspace(0, 10, 100),
    'd': np.sin(np.linspace(0, 10, 100)),
    'dl': 'Sin Wave',
    'xl': 'X',
    'yl': 'Y'
}
AXIS_STATE['Data'][2] = {
    't': '1d',
    'x': np.linspace(0, 10, 100),
    'd': np.cos(np.linspace(0, 10, 100)),
    'dl': 'Cos Wave',
    'xl': 'X',
    'yl': 'Y'
}

print("Running PlotBuf on buffer 1 (no overplot)...")
PlotBuf(1)
lines_before = AXIS_STATE['ax_main'].get_lines()
print(f"Number of lines on plot: {len(lines_before)} (Expected: 1)")
assert len(lines_before) == 1, f"Expected 1 line, got {len(lines_before)}"

print("\nSetting up overplot: Buffer 2 overlaid on Buffer 1...")
AXIS_STATE['overplot_list'] = [2]
AXIS_STATE['overplot_configs'] = {
    2: {'offset': 0.0, 'scale_factor': None, 'rescale': False}
}

PlotBuf(1)
lines_after = AXIS_STATE['ax_main'].get_lines()
print(f"Number of lines on plot: {len(lines_after)} (Expected: 2)")
assert len(lines_after) == 2, f"Expected 2 lines, got {len(lines_after)}"
assert lines_after[0].get_label() == "Buf 1", f"Expected first line label 'Buf 1', got {lines_after[0].get_label()}"
assert lines_after[1].get_label() == "Buf 2", f"Expected second line label 'Buf 2', got {lines_after[1].get_label()}"

print("\nApplying zoom limits...")
AXIS_STATE['Xrng'] = [2.0, 5.0]
AXIS_STATE['Yrng'] = [-0.5, 0.5]
PlotBuf(1)
print(f"Plot limits: X={AXIS_STATE['ax_main'].get_xlim()}, Y={AXIS_STATE['ax_main'].get_ylim()}")
assert np.allclose(AXIS_STATE['ax_main'].get_xlim(), [2.0, 5.0]), f"Expected X limit [2.0, 5.0], got {AXIS_STATE['ax_main'].get_xlim()}"
assert np.allclose(AXIS_STATE['ax_main'].get_ylim(), [-0.5, 0.5]), f"Expected Y limit [-0.5, 0.5], got {AXIS_STATE['ax_main'].get_ylim()}"

# Verify overplots are still drawn in zoom
lines_zoom = AXIS_STATE['ax_main'].get_lines()
print(f"Number of lines on plot during zoom: {len(lines_zoom)} (Expected: 2)")
assert len(lines_zoom) == 2, f"Expected 2 lines in zoom, got {len(lines_zoom)}"

print("\nALL TESTS PASSED!")
root.destroy()

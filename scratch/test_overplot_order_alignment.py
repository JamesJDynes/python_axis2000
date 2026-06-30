import numpy as np
import os
import sys
import tkinter as tk
from unittest.mock import MagicMock

# Add root directory to python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Mock Tkinter and matplotlib backends
root = tk.Tk()
root.withdraw()

from axis_com import AXIS_STATE, BUFFER_COLORS
from axis_app_mixins_1 import AxisAppMixin1

# Initialize mock matplotlib resources
import matplotlib.pyplot as plt
fig = plt.figure()
ax = fig.add_subplot(111)
canvas = MagicMock()

AXIS_STATE.update({
    'fig_main': fig,
    'canvas_main': canvas,
    'ax_main': ax,
    'master': root,
    'CurBuf': 1,
    'option_vars': {
        'Axes': tk.BooleanVar(value=True),
        'Symbols': tk.BooleanVar(value=False),
        'ScaleBar': tk.BooleanVar(value=True),
        'Equal': tk.BooleanVar(value=True),
    },
    'Data': [None] * 10,
    'Label': [f" {i}  Empty" for i in range(10)],
    'overplot_list': [],
    'overplot_configs': {},
    'overplot_mode': None,
    'overplot_buffers': [],
    'overplot_current_idx': 0,
    'overplot_clicks': []
})

# Setup 1D dummy data in buffers 1, 2, 3, 4
for i in range(1, 5):
    AXIS_STATE['Data'][i] = {
        't': '1d',
        'x': np.linspace(0, 10, 10),
        'd': np.sin(np.linspace(0, 10, 10)) * i,
        'dl': f'Buf {i} Data',
        'xl': 'X',
        'yl': 'Y'
    }
    AXIS_STATE['Label'][i] = f" {i}  Buf {i} Data"

class DummyApp(AxisAppMixin1):
    def __init__(self, master):
        self.master = master
        # Stub out messagebox to avoid hanging
        from tkinter import messagebox
        messagebox.showinfo = MagicMock()
        messagebox.showwarning = MagicMock()

app = DummyApp(root)

print("Starting verification tests...")

# --- Test Case 1: Initial overplot selection with custom order [3, 2] ---
print("Test Case 1: Selecting [3, 2] in scale_shift mode")
app._do_overplot([3, 2], "scale_shift", False)

assert AXIS_STATE['overplot_mode'] == 'scale_shift', f"Expected mode 'scale_shift', got {AXIS_STATE['overplot_mode']}"
assert AXIS_STATE['overplot_buffers'] == [3, 2], f"Expected buffers to align [3, 2], got {AXIS_STATE['overplot_buffers']}"
assert AXIS_STATE['overplot_selected_order'] == [3, 2], f"Expected selected order [3, 2], got {AXIS_STATE['overplot_selected_order']}"
assert AXIS_STATE['overplot_list'] == [], f"Expected overplot list to be empty initially, got {AXIS_STATE['overplot_list']}"
print("PASSED: Test Case 1")

# --- Test Case 2: Simulating alignment clicks for Buffer 3, then Buffer 2 ---
print("\nTest Case 2: Simulating alignment of Buffer 3, then Buffer 2")
# Align Buffer 3
app._plot_overlaid(None, offset=1.0, scale_factor=2.0, single_buffer=3)
assert AXIS_STATE['overplot_list'] == [3], f"Expected overplot list to have [3], got {AXIS_STATE['overplot_list']}"
assert 3 in AXIS_STATE['overplot_configs'], "Expected Buffer 3 config to be stored"

# Align Buffer 2
app._plot_overlaid(None, offset=0.5, scale_factor=1.5, single_buffer=2)
assert AXIS_STATE['overplot_list'] == [3, 2], f"Expected overplot list to preserve selection order [3, 2], got {AXIS_STATE['overplot_list']}"
assert 2 in AXIS_STATE['overplot_configs'], "Expected Buffer 2 config to be stored"
print("PASSED: Test Case 2")

# --- Test Case 3: Incremental addition [3, 2, 4] ---
print("\nTest Case 3: Adding Buffer 4 incrementally ([3, 2, 4])")
# Open dialog and select [3, 2, 4]
app._do_overplot([3, 2, 4], "scale_shift", False)
# Since 3 and 2 are already aligned, only 4 should need alignment
assert AXIS_STATE['overplot_buffers'] == [4], f"Expected only Buffer 4 to align, got {AXIS_STATE['overplot_buffers']}"
assert AXIS_STATE['overplot_list'] == [3, 2], f"Expected existing aligned buffers to remain in overplot_list, got {AXIS_STATE['overplot_list']}"
assert 3 in AXIS_STATE['overplot_configs'] and 2 in AXIS_STATE['overplot_configs'], "Configs for 3 and 2 should be preserved"

# Align Buffer 4
app._plot_overlaid(None, offset=0.0, scale_factor=1.0, single_buffer=4)
assert AXIS_STATE['overplot_list'] == [3, 2, 4], f"Expected overplot list to be [3, 2, 4], got {AXIS_STATE['overplot_list']}"
print("PASSED: Test Case 3")

# --- Test Case 4: Reordering and unselecting without new alignments ---
print("\nTest Case 4: Reordering and unselecting ([4, 3])")
# Select only 4 and 3, and change order to [4, 3]
app._do_overplot([4, 3], "scale_shift", False)
# Since both are already aligned, no new clicks should be needed
assert AXIS_STATE['overplot_mode'] is None or AXIS_STATE['overplot_mode'] == 'scale_shift' and not AXIS_STATE['overplot_buffers'], "Expected no new alignment needed"
assert AXIS_STATE['overplot_list'] == [4, 3], f"Expected overplot list to be re-ordered to [4, 3], got {AXIS_STATE['overplot_list']}"
assert 2 not in AXIS_STATE['overplot_configs'], "Expected Buffer 2 to be removed from configs"
print("PASSED: Test Case 4")

# --- Test Case 5: Empty selection clears everything ---
print("\nTest Case 5: Clearing overplot selection")
app._do_overplot([], "scale_shift", False)
assert AXIS_STATE['overplot_list'] == [], f"Expected empty overplot list, got {AXIS_STATE['overplot_list']}"
assert AXIS_STATE['overplot_configs'] == {}, f"Expected empty overplot configs, got {AXIS_STATE['overplot_configs']}"
print("PASSED: Test Case 5")

print("\nALL VERIFICATION TESTS PASSED SUCCESSFULLY!")
root.destroy()

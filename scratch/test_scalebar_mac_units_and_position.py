import unittest
import numpy as np
import tkinter as tk
from unittest.mock import MagicMock

from axis_com import AXIS_STATE, detect_axis_units
from plotbuf import PlotBuf

class TestScalebarUnitsAndPosition(unittest.TestCase):
    def test_unit_detection(self):
        # Mac / Unicode micro symbol test cases
        self.assertEqual(detect_axis_units("X (µm)", 8.0), "um")
        self.assertEqual(detect_axis_units("X (μm)", 8.0), "um")
        self.assertEqual(detect_axis_units("X (um)", 8.0), "um")
        self.assertEqual(detect_axis_units("X (Microns)", 8.0), "um")
        self.assertEqual(detect_axis_units("X (nm)", 15.0), "nm")
        self.assertEqual(detect_axis_units("X (mm)", 1.2), "mm")
        self.assertEqual(detect_axis_units("X (pixels)", 500), "pixels")
        # Physical extent fallback
        self.assertEqual(detect_axis_units("X", 8.0), "um")

    def test_scalebar_custom_position(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        fig = MagicMock()
        ax = MagicMock()
        canvas = MagicMock()
        fig.add_subplot.return_value = ax

        AXIS_STATE.clear()
        AXIS_STATE.update({
            'fig_main': fig,
            'ax_main': ax,
            'canvas_main': canvas,
            'CurBuf': 1,
            'Data': [None] * 10,
            'scalebar_pos': (2.5, 4.0),
            'option_vars': {
                'Axes': tk.BooleanVar(value=True),
                'Symbols': tk.BooleanVar(value=False),
                'ScaleBar': tk.BooleanVar(value=True),
                'Equal': tk.BooleanVar(value=True)
            }
        })

        img_data = np.ones((10, 10), dtype=np.float32)
        s_2d = {
            't': '2d',
            'd': img_data,
            'x': np.linspace(0, 10, 10),
            'y': np.linspace(0, 10, 10),
            'xl': 'X (µm)',
            'yl': 'Y (µm)',
            'dl': 'Test Mac Image'
        }
        AXIS_STATE['Data'][1] = s_2d

        # Render 2D image
        PlotBuf(1)

        # Check that scalebar artist was added to ax
        self.assertTrue(ax.add_artist.called)
        
        self.root.destroy()

if __name__ == '__main__':
    unittest.main()

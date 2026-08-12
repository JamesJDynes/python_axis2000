import unittest
import numpy as np
import tkinter as tk
from unittest.mock import MagicMock

from axis_com import AXIS_STATE
from plotbuf import PlotBuf
from axis_app_mixins_2 import AxisAppMixin2

class MockApp(AxisAppMixin2):
    def __init__(self):
        pass

class TestColorScaleReset(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.fig = MagicMock()
        self.ax = MagicMock()
        self.canvas = MagicMock()
        self.fig.add_subplot.return_value = self.ax
        
        self.ent_cmin = tk.Entry(self.root)
        self.ent_cmax = tk.Entry(self.root)
        
        AXIS_STATE.clear()
        AXIS_STATE.update({
            'fig_main': self.fig,
            'ax_main': self.ax,
            'canvas_main': self.canvas,
            'ent_cmin': self.ent_cmin,
            'ent_cmax': self.ent_cmax,
            'CurBuf': 1,
            'Data': [None] * 10,
            'option_vars': {
                'Axes': tk.BooleanVar(value=True),
                'Symbols': tk.BooleanVar(value=False),
                'ScaleBar': tk.BooleanVar(value=False),
                'Equal': tk.BooleanVar(value=False)
            }
        })
        self.app = MockApp()

    def tearDown(self):
        self.root.destroy()

    def test_custom_scale_apply_and_reset(self):
        # 2D image with raw values from 5.0 to 100.0
        img_data = np.array([[5.0, 50.0], [75.0, 100.0]], dtype=np.float32)
        s_2d = {
            't': '2d',
            'd': img_data,
            'x': np.array([0, 1]),
            'y': np.array([0, 1]),
            'dl': 'Test Scale Reset'
        }
        AXIS_STATE['Data'][1] = s_2d

        # Render original image
        PlotBuf(1)
        self.assertAlmostEqual(AXIS_STATE['cmin'], 5.0)
        self.assertAlmostEqual(AXIS_STATE['cmax'], 100.0)

        # Apply custom scale (e.g. 20.0 to 80.0)
        self.ent_cmin.delete(0, tk.END)
        self.ent_cmin.insert(0, "20.0")
        self.ent_cmax.delete(0, tk.END)
        self.ent_cmax.insert(0, "80.0")

        self.app._apply_color_scale()

        self.assertAlmostEqual(s_2d['cmin'], 20.0)
        self.assertAlmostEqual(s_2d['cmax'], 80.0)
        self.assertAlmostEqual(AXIS_STATE['cmin'], 20.0)
        self.assertAlmostEqual(AXIS_STATE['cmax'], 80.0)

        # Now test Reset
        self.app._reset_color_scale()

        # Custom keys removed
        self.assertNotIn('cmin', s_2d)
        self.assertNotIn('cmax', s_2d)

        # State and text entries restored to original data range (5.0 to 100.0)
        self.assertAlmostEqual(AXIS_STATE['cmin'], 5.0)
        self.assertAlmostEqual(AXIS_STATE['cmax'], 100.0)
        self.assertIn("5", self.ent_cmin.get())
        self.assertIn("100", self.ent_cmax.get())

if __name__ == '__main__':
    unittest.main()

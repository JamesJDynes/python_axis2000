import unittest
import numpy as np
import tkinter as tk
from unittest.mock import MagicMock

from axis_com import AXIS_STATE
from plotbuf import PlotBuf

class TestIntensityScaleDisplay(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        # Setup mock figures and canvases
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

    def tearDown(self):
        self.root.destroy()

    def test_intensity_scale_populates_state_and_entries(self):
        # 2D image with values from 10.5 to 95.2
        img_data = np.array([[10.5, 20.0], [50.0, 95.2]], dtype=np.float32)
        s_2d = {
            't': '2d',
            'd': img_data,
            'x': np.array([0, 1]),
            'y': np.array([0, 1]),
            'dl': 'Test Image'
        }
        AXIS_STATE['Data'][1] = s_2d

        # Render 2D image
        PlotBuf(1)

        # Check AXIS_STATE intensity values
        self.assertAlmostEqual(AXIS_STATE['cmin'], 10.5, places=2)
        self.assertAlmostEqual(AXIS_STATE['cmax'], 95.2, places=2)
        self.assertAlmostEqual(AXIS_STATE['CMin_Actual'], 10.5, places=2)
        self.assertAlmostEqual(AXIS_STATE['CMax_Actual'], 95.2, places=2)

        # Check text entries in GUI
        self.assertIn("10.5", self.ent_cmin.get())
        self.assertIn("95.2", self.ent_cmax.get())

        # Check plot title includes scale string
        title_calls = self.ax.set_title.call_args_list
        self.assertTrue(len(title_calls) > 0)
        last_title = title_calls[-1][0][0]
        self.assertIn("Scale: 10.5 to 95.2", last_title)

if __name__ == '__main__':
    unittest.main()

import tkinter as tk
from tkinter import simpledialog, messagebox
import numpy as np
from scipy.ndimage import label, center_of_mass, sum as ndi_sum

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def splot2d(data):
    """Placeholder for plotting 2D data."""
    print("Plotting 2D data...")
    # In a real app, this would draw to a canvas.
    try:
        import matplotlib.pyplot as plt
        plt.imshow(data['d'])
        plt.title(data.get('dl', ''))
        plt.show()
    except ImportError:
        print("Matplotlib not found, cannot display plot.")

class AxParticles:
    def __init__(self, root, image_struct):
        self.top = tk.Toplevel(root)
        self.top.title("Particle Analysis")
        
        self.image_struct = image_struct
        self.original_data = image_struct['d']
        
        # --- State ---
        self.threshold = np.mean(self.original_data)
        self.labeled_array = None
        self.num_particles = 0
        
        # --- UI Setup ---
        main_frame = tk.Frame(self.top, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Controls
        ctrl_frame = tk.Frame(main_frame)
        ctrl_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(ctrl_frame, text="Threshold:").pack(side=tk.LEFT)
        self.thresh_var = tk.DoubleVar(value=self.threshold)
        tk.Entry(ctrl_frame, textvariable=self.thresh_var, width=10).pack(side=tk.LEFT)
        
        tk.Button(ctrl_frame, text="Update", command=self.run_analysis).pack(side=tk.LEFT, padx=5)
        
        # Results Display
        results_frame = tk.LabelFrame(main_frame, text="Particles Found")
        results_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.results_text = tk.Text(results_frame, height=15, width=50)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Action Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Display Labeled Image", command=self.display_labeled).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Dismiss", command=self.top.destroy).pack(side=tk.LEFT, padx=5)
        
        # Initial analysis
        self.run_analysis()

    def run_analysis(self):
        try:
            self.threshold = self.thresh_var.get()
        except tk.TclError:
            messagebox.showerror("Error", "Invalid threshold value.")
            return
            
        # 1. Threshold the image
        binary_image = self.original_data > self.threshold
        
        # 2. Label contiguous regions
        # The structure element defines connectivity (4- or 8-way)
        # A 3x3 matrix of 1s gives 8-way connectivity, like IDL's default.
        structure = np.ones((3, 3), dtype=int)
        self.labeled_array, self.num_particles = label(binary_image, structure=structure)
        
        # 3. Calculate properties
        self.update_results_display()

    def update_results_display(self):
        self.results_text.delete('1.0', tk.END)
        
        if self.num_particles == 0:
            self.results_text.insert(tk.END, "No particles found above threshold.")
            return
            
        header = f"Found {self.num_particles} particles.\n\n"
        header += "{:<5} {:>10} {:>15} {:>15}\n".format("ID", "Area", "Center of Mass", "Integrated Value")
        header += "-"*50 + "\n"
        self.results_text.insert(tk.END, header)
        
        # Get indices for each particle
        particle_indices = np.arange(1, self.num_particles + 1)
        
        # Calculate properties for all particles at once
        areas = ndi_sum(np.ones_like(self.original_data), self.labeled_array, index=particle_indices)
        coms = center_of_mass(self.original_data, self.labeled_array, index=particle_indices)
        integrated_vals = ndi_sum(self.original_data, self.labeled_array, index=particle_indices)
        
        for i, particle_id in enumerate(particle_indices):
            area = areas[i]
            com = coms[i] # (row, col) -> (y, x)
            int_val = integrated_vals[i]
            
            line = "{:<5} {:>10.0f} {:>15s} {:>15.2f}\n".format(
                particle_id,
                area,
                f"({com[1]:.1f}, {com[0]:.1f})", # Display as (x, y)
                int_val
            )
            self.results_text.insert(tk.END, line)

    def display_labeled(self):
        if self.labeled_array is not None:
            # Create a new structure for the labeled image and plot it
            labeled_struct = self.image_struct.copy()
            labeled_struct['d'] = self.labeled_array
            labeled_struct['dl'] = f"Labeled Particles (Thresh={self.threshold})"
            splot2d(labeled_struct)

def ax_particles(image=None, group_leader=None):
    """
    Main function to launch the particle analysis widget.
    """
    if image is None:
        # Try to get from AXIS_STATE if running in context
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        image = AXIS_STATE.get('Data', [None]*10)[cur_buf]
        
    if not isinstance(image, dict) or image.get('t') != '2d':
        messagebox.showerror("Error", "No valid 2D image found to analyze.")
        return

    if group_leader is None:
        root = tk.Tk()
        root.withdraw()
        app = AxParticles(root, image)
        root.mainloop()
    else:
        app = AxParticles(group_leader, image)

if __name__ == "__main__":
    # Test harness
    
    # Create a dummy image with some "particles"
    data = np.zeros((100, 100))
    data[10:20, 10:20] = 50  # Particle 1
    data[50:70, 50:80] = 100 # Particle 2
    data[80:95, 20:35] = 75  # Particle 3
    
    test_image_struct = {
        't': '2d',
        'd': data,
        'dl': 'Test Particle Image'
    }
    
    print("--- Testing ax_particles ---")
    # This will launch the GUI
    ax_particles(image=test_image_struct)
    
    print("\nTest complete.")

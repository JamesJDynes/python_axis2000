import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os

# --- Global State ---
XAS_SIM_STATE = {
    'components': [None] * 5,
    'weights': [0.0] * 5,
    'x_axis': None,
    'result': None
}

# --- Placeholder functions ---
def spc_load(file=None, **kwargs):
    """Placeholder for loading spectrum."""
    print(f"Loading spectrum from: {file}")
    # Simulate loading different spectra based on filename
    x = np.linspace(280, 300, 201)
    if '1' in file:
        y = np.exp(-((x - 285)**2) / 0.5)
    elif '2' in file:
        y = np.exp(-((x - 288)**2) / 0.5)
    elif '3' in file:
        y = np.exp(-((x - 292)**2) / 0.5)
    else:
        y = np.random.rand(len(x))
    return {'x': x, 'd': y, 'dl': os.path.basename(file)}

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        print(f"Data updated in buffer {handle}.")

def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Plotting buffer {buf_num}")

def buffer(prompt, **kwargs):
    """Placeholder for buffer selection dialog."""
    res = simpledialog.askinteger(prompt, prompt, initialvalue=1)
    return [res] if res is not None else -1

def xspecsim():
    """
    GUI for simulating X-ray absorption spectra by combining components.
    """
    # --- GUI Setup ---
    root = tk.Tk()
    root.title("X-ray Spectrum Simulator")

    # --- Matplotlib Figure ---
    fig, ax = plt.subplots()
    canvas = FigureCanvasTkAgg(fig, master=root)
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

    def update_plot(*args):
        """Calculates and redraws the weighted sum of components."""
        ax.clear()
        result_y = None
        
        # Get weights from sliders
        for i in range(5):
            XAS_SIM_STATE['weights'][i] = weight_vars[i].get()

        # Calculate weighted sum
        for i, comp in enumerate(XAS_SIM_STATE['components']):
            if comp is not None:
                weight = XAS_SIM_STATE['weights'][i]
                if result_y is None:
                    result_y = np.zeros_like(comp['d'])
                    XAS_SIM_STATE['x_axis'] = comp['x']
                
                result_y += comp['d'] * weight
                ax.plot(comp['x'], comp['d'] * weight, label=f"Comp {i+1} (w={weight:.2f})", linestyle='--')
        
        if result_y is not None:
            XAS_SIM_STATE['result'] = result_y
            ax.plot(XAS_SIM_STATE['x_axis'], result_y, label='Result', color='black', linewidth=2)

        ax.legend()
        ax.grid(True)
        ax.set_xlabel("Energy (eV)")
        ax.set_ylabel("Intensity")
        canvas.draw()

    # --- GUI Functions ---
    def load_component(index):
        def loader():
            file = filedialog.askopenfilename(title=f"Select Component {index+1}")
            if not file: return
            
            data = spc_load(file=file)
            if data:
                # Check for compatible x-axis
                if XAS_SIM_STATE['x_axis'] is not None and not np.allclose(XAS_SIM_STATE['x_axis'], data['x']):
                    messagebox.showerror("Error", "Component X-axis does not match existing components.")
                    return
                
                XAS_SIM_STATE['components'][index] = data
                comp_labels[index].config(text=os.path.basename(file))
                update_plot()
        return loader

    def accept_result():
        if XAS_SIM_STATE['result'] is None:
            messagebox.showerror("Error", "No result to accept.")
            return
            
        s_result = {
            't': '1d',
            'x': XAS_SIM_STATE['x_axis'],
            'd': XAS_SIM_STATE['result'],
            'dl': 'Simulated Spectrum'
        }
        
        bt = buffer(prompt='Store result in buffer #')
        if bt != -1:
            cur_buf = bt[0]
            HANDLE_VALUE(cur_buf, s_result, set_val=True)
            PlotBuf(cur_buf)

    # --- Control Frame ---
    control_frame = tk.Frame(root)
    control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)

    comp_labels = []
    weight_vars = []
    for i in range(5):
        frame = tk.Frame(control_frame)
        frame.pack(fill=tk.X)
        
        btn = tk.Button(frame, text=f"Load Comp {i+1}", command=load_component(i))
        btn.pack(side=tk.LEFT)
        
        label = tk.Label(frame, text="<None>", width=20)
        label.pack(side=tk.LEFT)
        comp_labels.append(label)
        
        var = tk.DoubleVar(value=0.0)
        slider = tk.Scale(frame, from_=0.0, to=1.0, variable=var, orient=tk.HORIZONTAL, resolution=0.01, command=update_plot)
        slider.pack(side=tk.LEFT, fill=tk.X, expand=True)
        weight_vars.append(var)

    # --- Action Buttons ---
    action_frame = tk.Frame(control_frame)
    action_frame.pack(pady=10)
    tk.Button(action_frame, text="Accept", command=accept_result).pack(side=tk.LEFT)
    tk.Button(action_frame, text="Exit", command=root.destroy).pack(side=tk.LEFT)

    update_plot()
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing xspecsim ---")
    print("Launching Spectrum Simulator GUI...")
    # Create dummy files for testing
    spc_load(file="dummy1.txt")
    spc_load(file="dummy2.txt")
    spc_load(file="dummy3.txt")
    xspecsim()
    print("\nTest complete.")

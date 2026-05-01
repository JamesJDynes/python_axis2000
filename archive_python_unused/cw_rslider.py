import tkinter as tk
from tkinter import ttk

class CWRSlider(tk.Frame):
    """
    A compound widget that mimics the IDL CW_RSLIDER.
    It includes a label, a slider, and text entry for value and range.
    """
    def __init__(self, master, title="Slider", value=0.0, min_val=0.0, max_val=100.0, action=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.action = action
        
        # --- Internal Variables ---
        self.value_var = tk.DoubleVar(value=value)
        self.min_var = tk.DoubleVar(value=min_val)
        self.max_var = tk.DoubleVar(value=max_val)
        
        # --- Widget Layout ---
        self.title_label = ttk.Label(self, text=title)
        self.title_label.grid(row=0, column=0, columnspan=3, sticky='w')
        
        self.slider = ttk.Scale(
            self,
            from_=self.min_var.get(),
            to=self.max_var.get(),
            orient=tk.HORIZONTAL,
            variable=self.value_var,
            command=self._on_slider_move
        )
        self.slider.grid(row=1, column=1, sticky='ew')
        
        self.value_entry = ttk.Entry(self, textvariable=self.value_var, width=8)
        self.value_entry.grid(row=1, column=2, padx=5)
        
        self.min_entry = ttk.Entry(self, textvariable=self.min_var, width=8)
        self.min_entry.grid(row=1, column=0, padx=5)
        
        self.max_entry = ttk.Entry(self, textvariable=self.max_var, width=8)
        self.max_entry.grid(row=1, column=3, padx=5)
        
        self.grid_columnconfigure(1, weight=1)
        
        # --- Bindings ---
        self.value_entry.bind("<Return>", self._on_value_enter)
        self.min_entry.bind("<Return>", self._update_range)
        self.max_entry.bind("<Return>", self._update_range)

    def _on_slider_move(self, event=None):
        """Called when the slider is moved."""
        if self.action:
            self.action(self.value_var.get())
            
    def _on_value_enter(self, event=None):
        """Called when Enter is pressed in the value entry."""
        try:
            val = self.value_var.get()
            # Ensure value is within range
            val = max(self.min_var.get(), min(self.max_var.get(), val))
            self.value_var.set(val)
            self._on_slider_move()
        except tk.TclError:
            # Handle invalid input if necessary
            self.value_var.set(self.slider.get())

    def _update_range(self, event=None):
        """Updates the slider's range from the min/max entries."""
        try:
            min_v = self.min_var.get()
            max_v = self.max_var.get()
            if min_v < max_v:
                self.slider.config(from_=min_v, to=max_v)
                # Re-validate current value
                self._on_value_enter()
        except tk.TclError:
            # Handle invalid input
            self.min_var.set(self.slider.cget('from'))
            self.max_var.set(self.slider.cget('to'))

    def get_value(self):
        return self.value_var.get()

    def set_value(self, value):
        self.value_var.set(value)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing CWRSlider ---")

    root = tk.Tk()
    root.title("CW_RSLIDER Test")
    
    def slider_callback(value):
        """A function to be called when the slider value changes."""
        print(f"Slider value changed to: {value:.2f}")

    # Create an instance of the compound widget
    slider_widget = CWRSlider(
        root,
        title="Brightness",
        value=50,
        min_val=0,
        max_val=100,
        action=slider_callback
    )
    slider_widget.pack(fill='x', expand=True, padx=10, pady=10)

    # Add another slider to show multiple instances
    slider_widget2 = CWRSlider(
        root,
        title="Contrast",
        value=0.5,
        min_val=-1.0,
        max_val=1.0,
        action=lambda v: print(f"Contrast: {v:.2f}")
    )
    slider_widget2.pack(fill='x', expand=True, padx=10, pady=10)

    root.mainloop()

    print("\nTest complete.")

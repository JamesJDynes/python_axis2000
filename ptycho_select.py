import tkinter as tk
from tkinter import ttk

# Placeholder for common blocks or global state
try:
    from ptycho_select_com import PT_STATE
except ImportError:
    PT_STATE = {
        'pt_item_list': [],
        'pt_item_index': 0,
        'pt_item': ''
    }

class PtychoSelectApp:
    """
    A GUI for selecting an item from a ptychography output file.
    This class encapsulates the behavior of the ptycho_select.pro widget.
    """
    def __init__(self, parent=None):
        if parent:
            self.top = tk.Toplevel(parent)
            self.top.transient(parent)
            self.top.grab_set()
        else:
            self.top = tk.Tk()

        self.top.title("Select Ptychography Item")
        self.top.geometry("300x100")
        
        # This variable will hold the final selected item
        self.selected_item = None

        # --- Populate item list if empty ---
        if not PT_STATE.get('pt_item_list'):
            PT_STATE['pt_item_list'] = [
                'Diffraction_stack',
                'Illumination_map',
                'Probe_real',
                'Probe_imaginary',
                'STXM_image',
                'Pmask'
            ]

        # --- Create Widgets ---
        self.combo = ttk.Combobox(
            self.top,
            values=PT_STATE['pt_item_list'],
            state="readonly"
        )
        self.combo.pack(pady=5, padx=10, fill='x')
        
        # Set initial selection
        initial_index = PT_STATE.get('pt_item_index', 0)
        self.combo.current(initial_index)
        self.combo.bind("<<ComboboxSelected>>", self._on_select)

        btn_frame = tk.Frame(self.top)
        btn_frame.pack(pady=10)

        ok_btn = tk.Button(btn_frame, text="OK", command=self._on_ok)
        ok_btn.pack(side=tk.LEFT, padx=20)

        cancel_btn = tk.Button(btn_frame, text="Cancel", command=self._on_cancel)
        cancel_btn.pack(side=tk.LEFT, padx=20)

        self.top.protocol("WM_DELETE_WINDOW", self._on_cancel)

    def _on_select(self, event=None):
        """Handle item selection from the combobox."""
        PT_STATE['pt_item_index'] = self.combo.current()
        PT_STATE['pt_item'] = self.combo.get()
        print(f"Selected: {PT_STATE['pt_item']}")

    def _on_ok(self):
        """Handle OK button click."""
        self.selected_item = self.combo.get()
        PT_STATE['pt_item'] = self.selected_item
        PT_STATE['pt_item_index'] = self.combo.current()
        self.top.destroy()

    def _on_cancel(self):
        """Handle Cancel button click or window close."""
        self.selected_item = '' # Return empty string on cancel
        PT_STATE['pt_item'] = ''
        self.top.destroy()

    def show(self):
        """Show the dialog and wait for it to close."""
        self.top.wait_window()
        return self.selected_item

def ptycho_select(group_leader=None):
    """
    Main function to launch the ptychography selection widget.
    
    Returns:
        str: The selected item, or an empty string if cancelled.
    """
    app = PtychoSelectApp(parent=group_leader)
    return app.show()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ptycho_select ---")
    
    # This is an interactive test.
    
    # Initialize state
    PT_STATE['pt_item_index'] = 4 # Default to 'STXM_image'
    
    print("Launching selection dialog...")
    
    # In a real app, you might pass a parent window
    # root = tk.Tk()
    # root.withdraw()
    # selection = ptycho_select(group_leader=root)
    
    selection = ptycho_select()
    
    print(f"\nFunction returned: '{selection}'")
    
    if selection:
        print(f"Final state: index={PT_STATE['pt_item_index']}, item='{PT_STATE['pt_item']}'")
        assert PT_STATE['pt_item'] == selection
    else:
        print("Dialog was cancelled.")
        assert PT_STATE['pt_item'] == ''
        
    print("\nTest complete.")

import tkinter as tk
from tkinter import simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

class MbufDialog:
    """
    A dialog for selecting multiple buffers from a list.
    This is a Python conversion of the IDL MBUF widget.
    """
    def __init__(self, parent, title="Select Buffers", prompt="Select one or more buffers:"):
        self.parent = parent
        self.selected_indices = [-1] # Default return value for cancellation

        # Create a Toplevel window which is modal
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        self.top.transient(parent) # Keep it on top of the parent
        self.top.grab_set() # Make it modal

        tk.Label(self.top, text=prompt).pack(pady=10)

        # Create a Listbox with multiple selection enabled
        self.listbox = tk.Listbox(self.top, selectmode=tk.MULTIPLE)
        self.listbox.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

        # Populate the listbox with buffer labels from the global state
        buffer_labels = AXIS_STATE.get('Label', [f"Buffer {i}" for i in range(10)])
        for i, label in enumerate(buffer_labels):
            self.listbox.insert(tk.END, f"{i}: {label}")

        # Frame for buttons
        button_frame = tk.Frame(self.top)
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="OK", command=self.on_ok).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=self.on_cancel).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="All", command=self.on_all).pack(side=tk.LEFT, padx=5)

        # Wait for the user to close the dialog
        self.top.wait_window(self.top)

    def on_ok(self):
        # Get all selected indices
        self.selected_indices = [int(i) for i in self.listbox.curselection()]
        if not self.selected_indices:
            # If nothing is selected, treat it like a cancel
            self.selected_indices = [-1]
        self.top.destroy()

    def on_cancel(self):
        self.selected_indices = [-1]
        self.top.destroy()

    def on_all(self):
        # Select all items in the listbox
        self.selected_indices = list(range(self.listbox.size()))
        self.top.destroy()

def mbuf(val=None, group=None, prompt="Select Buffers"):
    """
    Prompts the user to select one or more buffers from a list.
    
    :param val: (Not used in this implementation, but was in IDL)
    :param group: The parent widget for modality.
    :param prompt: The text to display in the dialog.
    :return: A list of selected buffer indices, or [-1] if canceled.
    """
    # If no parent is provided, we might need a dummy root
    if group is None:
        # This can be problematic if a Tk instance already exists.
        # In a real app, the main window should always be passed as the group.
        root = tk.Tk()
        root.withdraw()
        dialog = MbufDialog(root, prompt=prompt)
        root.destroy()
    else:
        dialog = MbufDialog(group, prompt=prompt)
        
    return dialog.selected_indices

if __name__ == "__main__":
    # --- Test Harness ---
    root = tk.Tk()
    root.title("MBUF Test")

    # Setup dummy state
    AXIS_STATE['Label'] = [
        "Working Buffer", "Spectrum A", "Image B", "Mask C", "Empty",
        "Spectrum D", "Image E", "Empty", "Empty", "Empty"
    ]

    def run_test():
        print("Opening MBUF dialog...")
        # Pass the root window as the 'group' to make the dialog modal
        selected = mbuf(group=root, prompt="Please choose your buffers")
        print(f"Dialog closed. You selected: {selected}")

    tk.Button(root, text="Open Buffer Selector", command=run_test).pack(pady=20, padx=20)
    
    root.mainloop()

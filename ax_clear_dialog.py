# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import tkinter as tk
from tkinter import simpledialog

class ClearBufferDialog(simpledialog.Dialog):
    """
    A dialog for selecting which buffers to clear.
    """
    def __init__(self, parent, buffer_labels):
        self.buffer_labels = buffer_labels
        self.selected_buffers = []
        super().__init__(parent, title="Clear Buffers")

    def body(self, master):
        tk.Label(master, text="Select buffers to clear:").pack(anchor='w')

        self.vars = []
        self.checkbuttons = []

        # Frame for checkboxes
        cb_frame = tk.Frame(master)
        cb_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Create checkboxes for buffers 1-9
        for i in range(1, 10):
            var = tk.BooleanVar()
            self.vars.append(var)
            
            # Get label text, truncate if too long
            label_text = self.buffer_labels[i]
            if len(label_text) > 30:
                label_text = label_text[:27] + "..."
                
            cb = tk.Checkbutton(cb_frame, text=label_text, variable=var)
            cb.grid(row=(i-1)//3, column=(i-1)%3, sticky='w')
            self.checkbuttons.append(cb)

        # Select All / Deselect All buttons
        btn_frame = tk.Frame(master)
        btn_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(btn_frame, text="Select All", command=self.select_all).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Deselect All", command=self.deselect_all).pack(side=tk.LEFT, padx=5)

        return self.checkbuttons[0] # initial focus

    def select_all(self):
        for var in self.vars:
            var.set(True)

    def deselect_all(self):
        for var in self.vars:
            var.set(False)

    def apply(self):
        """Called when OK is pressed."""
        self.selected_buffers = [i + 1 for i, var in enumerate(self.vars) if var.get()]

def ax_clear_dialog(parent, buffer_labels):
    """
    Launches the Clear Buffer dialog.
    
    Args:
        parent: The parent window.
        buffer_labels: A list of strings for buffer labels (indices 0-9).
        
    Returns:
        list: A list of integers representing the buffers to clear.
    """
    dialog = ClearBufferDialog(parent, buffer_labels)
    return dialog.selected_buffers

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    labels = [f" {i}  Buffer Label {i}" for i in range(10)]
    
    def test():
        result = ax_clear_dialog(root, labels)
        print(f"Selected buffers: {result}")
        
    tk.Button(root, text="Test Dialog", command=test).pack(padx=50, pady=50)
    root.mainloop()

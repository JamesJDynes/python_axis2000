import tkinter as tk
from tkinter import messagebox

# Placeholder functions for the event callbacks
# In the original IDL code, these were likely defined in 'AXIS_start_eventcb.pro'
# or expected to be available in the scope.

def BUT_AXIS(event=None):
    print("AXIS button pressed")
    # Add logic to start AXIS here
    # e.g., import axis2000; axis2000.axis2000()

def BUT_ZimbaStack(event=None):
    print("Zimba Stack_Analyze button pressed")
    # Add logic to start Zimba Stack Analyze here

def BUT_IDL(event=None):
    print("IDL button pressed")
    # Add logic for IDL button here, maybe just close this launcher?

class AxisStartApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IDL")
        self.root.geometry("300x81")

        # Configure grid layout to mimic the absolute positioning/spacing roughly
        # or use place() for exact coordinates if strictly necessary.
        # Using place() to match the IDL code's XOFFSET/YOFFSET more closely.

        self.btn_axis = tk.Button(root, text="AXIS", command=BUT_AXIS)
        self.btn_axis.place(x=9, y=10, width=50, height=30)

        self.btn_zimba = tk.Button(root, text="Zimba Stack_Analyze", command=BUT_ZimbaStack)
        self.btn_zimba.place(x=71, y=10, width=150, height=30)

        self.btn_idl = tk.Button(root, text="IDL", command=BUT_IDL)
        self.btn_idl.place(x=230, y=10, width=50, height=30)

def axis_start():
    root = tk.Tk()
    app = AxisStartApp(root)
    root.mainloop()

if __name__ == "__main__":
    axis_start()

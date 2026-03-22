import tkinter as tk

# Placeholder for shared state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def log(message):
    """Logs a message to the console and the GUI log widget."""
    print(message) # Always print to console
    
    widget = AXIS_STATE.get('Uprompt')
    if widget:
        try:
            widget.insert(tk.END, message + "\n")
            widget.see(tk.END) # Auto-scroll
        except Exception:
            pass # Widget might be destroyed or not ready

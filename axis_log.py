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

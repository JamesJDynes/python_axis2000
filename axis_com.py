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

# Shared state dictionary
AXIS_STATE = {}

# Buffer Color Mapping
BUFFER_COLORS = {
    1: 'red',
    2: 'darkgreen',
    3: 'darkblue',
    4: 'hotpink',
    5: 'limegreen', # lightgreen is often too light to see on white
    6: 'deepskyblue', # lightblue is often too light
    7: 'brown',
    8: 'orange',
    9: 'purple',
}

def detect_axis_units(xl_str, x_range=0.0):
    """
    Robustly detects spatial axis units from label string across Mac/Win/Linux
    file encodings (e.g. µm, μm, um, microns, nm, mm, cm, pixels).
    """
    if not xl_str:
        xl_str = ""
    xl_s = str(xl_str)
    xl_lower = xl_s.lower()
    
    if 'µm' in xl_s or 'μm' in xl_s or 'um' in xl_lower or 'micron' in xl_lower:
        return "um"
    elif 'nm' in xl_lower:
        return "nm"
    elif 'mm' in xl_lower:
        return "mm"
    elif 'cm' in xl_lower:
        return "cm"
    elif 'm' in xl_lower and 'pixel' not in xl_lower and 'pix' not in xl_lower:
        return "m"
    elif 'pixel' in xl_lower or 'pix' in xl_lower:
        return "pixels"
        
    # Heuristic fallback: if coordinate span is physical floats (0 < x_range < 1000)
    if x_range > 0 and x_range < 1000:
        return "um"
        
    return "pixels"


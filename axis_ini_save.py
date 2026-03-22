import os
import platform
import datetime
import tkinter as tk
from tkinter import filedialog

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
# This mimics the @axis_com and @sdf_com common blocks
AXIS_STATE = {
    'CodePath': '',
    'Gr_Dev': 'WIN',
    'Print_Dev': 'PS',
    'DefPath': '',
    'LPath': '',
    'gr_scale': 1.0,
    'ColTbl': 0,
    'location': 'mac',
    'Print_file': 'idl.ps',
    'BufLblFont': 'Arial*14',
    'Pr_Command': 'copy idl.win lpt1:',
    'Help_cmd': '',
    'Net_command': ''
}

def ax_sep():
    return os.sep

def ax_name(path):
    """
    Splits a file path into (directory, filename_no_ext, extension).
    Mimics IDL's ax_name somewhat.
    """
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def axis_log(message):
    print(f"LOG: {message}")

def axis_ini_save(filename=None):
    """
    Writes parameters defining how aXis2000 operates to a file 'axis.ini' in the CodePath folder.
    """
    global AXIS_STATE
    
    # Determine default filename if not provided
    if not filename:
        if platform.system() == 'Windows':
            filename = 'axis_win.ini'
        else:
            filename = 'axis_unix.ini'

    code_path = AXIS_STATE.get('CodePath', '')
    axis_log(f'Saving aXis2000 parameters to {os.path.join(code_path, filename)}')

    current_directory = os.getcwd()
    
    # Hierarchy logic for DefPath
    def_path = AXIS_STATE.get('DefPath', '')
    l_path = AXIS_STATE.get('LPath', '')
    
    if not def_path.strip():
        def_path = current_directory + ax_sep()
    if l_path.strip():
        def_path = l_path
        
    AXIS_STATE['DefPath'] = def_path

    # Force path for writing the initialization file to be the CodePath
    if code_path:
        # Construct full path
        # Assuming filename might just be 'axis_win.ini' or similar
        # If filename is already a full path, os.path.join handles it (mostly)
        # But IDL logic was: filename = CodePath + t(1) + '.' + t(2)
        
        # If filename is just a name
        if os.path.dirname(filename) == '':
            filename = os.path.join(code_path, filename)
        else:
            # If it has a path, we might want to respect it or force CodePath
            # IDL logic seemed to force CodePath if it was defined.
            t = ax_name(filename)
            filename = os.path.join(code_path, f"{t[1]}.{t[2]}")
            
    else:
        # Ask user to identify the file
        root = tk.Tk()
        root.withdraw()
        filename = filedialog.asksaveasfilename(
            initialdir=code_path,
            title='Please identify the file "axis.ini" in the CodePath folder :',
            filetypes=[("INI files", "*.ini"), ("All files", "*.*")],
            initialfile=filename
        )
        root.destroy()
        
        if filename:
            t = ax_name(filename)
            AXIS_STATE['CodePath'] = t[0]
            print(f'CodePath identified as: {AXIS_STATE["CodePath"]}')
        else:
            # User cancelled
            return ''

    # Check if file exists (or directory exists to write to)
    # IDL's findfile checks existence. Here we are about to write, so checking dir existence is key.
    if not os.path.exists(os.path.dirname(filename)):
        axis_log('Cannot find aXis2000 source folder - please locate manually')
        root = tk.Tk()
        root.withdraw()
        filename = filedialog.asksaveasfilename(
            title='Save aXis2000 initialization file as :',
            filetypes=[("INI files", "*.ini"), ("All files", "*.*")]
        )
        root.destroy()
        
        if not filename:
            print('Saving aXis2000 parameter file (axis.ini) was unsuccessful. Aborting exit')
            return ''

    try:
        with open(filename, 'w') as f:
            # Write values in specific order
            f.write(f"{AXIS_STATE.get('CodePath', '')}\n")
            f.write(f"{AXIS_STATE.get('Gr_Dev', '')}\n")
            f.write(f"{AXIS_STATE.get('Print_Dev', '')}\n")
            f.write(f"{AXIS_STATE.get('DefPath', '')}\n")
            f.write(f"{str(AXIS_STATE.get('gr_scale', 1.0))}\n")
            f.write(f"{str(AXIS_STATE.get('ColTbl', 0))}\n")
            f.write(f"{AXIS_STATE.get('location', '')}\n")
            f.write(f"{AXIS_STATE.get('Print_file', '')}\n")
            f.write(f"{AXIS_STATE.get('BufLblFont', '')}\n")
            f.write(f"{AXIS_STATE.get('Pr_Command', '')}\n")
            f.write(f"{AXIS_STATE.get('Help_cmd', '')}\n")
            f.write(f"{AXIS_STATE.get('Net_command', '')}\n")
            
            dt = datetime.datetime.now().strftime("%c")
            f.write("---------------------------------- \n")
            f.write(f"written: {dt}\n")
            f.write(" \n")
            
            # Write trailer comments
            f.write("; ********** Initialization file for AXIS Widget *******************\n")
            f.write("; \n")
            f.write("; (aph 30-Nov-14)  Please adapt to your hardware \n")
            f.write("; Items set                    devices currently supported  \n")
            f.write("; ---------------------------  -------------------- \n")
            
            if platform.system() == 'Windows':
                f.write("0 CodePath                  (e.g. c:\\axis2000\\) - include final separator\n")
            else:
                f.write("0 CodePath                  (e.g.  /Users/aph/aXis2000-8.3/) - include final separator\n")
                
            f.write("1 Screen display device     (WIN, X)  \n")
            f.write("2 Print file format		    (PCL, PS) \n")
            f.write("3 Last data file read/wrote  saved on exit of aXis2000  \n")
            f.write("4 graphics scale factor     (0.5 - 2) (1 = 360x360 pixels for main display)  \n")
            f.write("5 color table               (any IDL supports) 0 = B/W; 3 = red temperature \n")
            f.write("6 location                  (NOT USED. NSLS has special meaning = spooler switch) \n")
            f.write("7 spooler or print file     (OBSOLETE) \n")
            f.write("8 default font for widget   (OBSOLETE; windows - Arial*14; unix - 6x10 or 8x13 ) \n")
            f.write("9 Printer command line      (OBSOLETE)\n")
            
            if platform.system() == 'Windows':
                f.write("10 Command to view Help pdf  (get acrobat reader free from www.adobe.com)\n")
                f.write("11 command to run browser   (e.g.\"C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe\")\n")
            else:
                f.write("10 Command to view Help pdf  (e.g.\"/Applications/Preview\")\n")
                f.write("11 command to run browser   (e..g  (unix system command to start Chrome] )\n")
                
            f.write(" \n")
            f.write(" Printing now done exclusively by passing to operating system printer\n")
            f.write(" \n")
            f.write(" to allow aXis2000 splash screen links to XRM facility websites, and the aXis2000 site\n")
            f.write("     line 11 l must be the system command line text which opens a Browser\n")
            f.write(" \n")

        print(f'Wrote AXIS parameters as a file "{filename}"')
        return filename

    except IOError as e:
        print(f"Error writing file: {e}")
        print('Saving aXis2000 parameter file (axis.ini) was unsuccessful. Aborting exit')
        return ''

if __name__ == '__main__':
    # Simple test
    print("--- Testing axis_ini_save ---")
    # Set some dummy state for testing
    AXIS_STATE['CodePath'] = os.getcwd() + os.sep
    AXIS_STATE['DefPath'] = os.getcwd() + os.sep
    
    saved_file = axis_ini_save()
    print(f"Result: {saved_file}")

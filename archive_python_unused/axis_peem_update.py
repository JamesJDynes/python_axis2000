import tkinter as tk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

def axis_peem_update(wWidget):
    """
    Updates the AXIS_PEEM widget with current values from the global state.
    
    Args:
        wWidget (tk.Toplevel or tk.Frame): The widget instance to update.
    """
    
    print('Loading current values')
    
    # Helper function to set widget values by name
    # In a real Tkinter app, you'd likely have a dictionary mapping names to widgets
    # or access them via the widget hierarchy. Here we assume wWidget has a 'nametowidget' method
    # or we simulate the lookup.
    
    def set_widget_value(name, value):
        try:
            # This is a simplification. In standard Tkinter, you need a reference to the specific widget.
            # We'll assume wWidget has an attribute 'widgets' which is a dict of name->widget
            if hasattr(wWidget, 'widgets') and name in wWidget.widgets:
                widget = wWidget.widgets[name]
                if isinstance(widget, tk.Entry):
                    widget.delete(0, tk.END)
                    widget.insert(0, str(value))
                elif isinstance(widget, tk.Label):
                    widget.config(text=str(value))
                elif isinstance(widget, tk.StringVar): # If using StringVars
                    widget.set(str(value))
            else:
                # Fallback for testing/logging
                # print(f"  Setting {name} to {value}")
                pass
        except Exception as e:
            print(f"Error setting {name}: {e}")

    def set_button_state(name, state):
        try:
            if hasattr(wWidget, 'widgets') and name in wWidget.widgets:
                widget = wWidget.widgets[name]
                if isinstance(widget, tk.Radiobutton) or isinstance(widget, tk.Checkbutton):
                    if state:
                        widget.select()
                    else:
                        widget.deselect()
        except Exception as e:
            print(f"Error setting button {name}: {e}")

    # --- Update Text Fields ---
    ini_file = AXIS_STATE.get('ini_file', '')
    set_widget_value('TXT_Ini_File', ini_file)
    print(f'ini_file = {ini_file}')
    
    code_path = AXIS_STATE.get('CodePath', '')
    set_widget_value('TXT_Source_Path', code_path)
    print(f'CodePath = {code_path}')
    
    def_path = AXIS_STATE.get('DefPath', '')
    set_widget_value('TXT_Data_Path', def_path)
    print(f'DefPath = {def_path}')
    
    col_tbl = AXIS_STATE.get('ColTbl', 0)
    set_widget_value('TXT_Color_Table', str(col_tbl))
    print(f'Color table = {col_tbl}')
    
    buf_lbl_font = AXIS_STATE.get('BufLblFont', '')
    set_widget_value('TXT_Font', buf_lbl_font)
    print(f'BufLblFont = {buf_lbl_font}')
    
    pr_command = AXIS_STATE.get('Pr_command', '')
    set_widget_value('TXT_Print_command', pr_command)
    print(f'Print command = {pr_command}')
    
    help_cmd = AXIS_STATE.get('Help_cmd', '')
    set_widget_value('TXT_Help_cmd', help_cmd)
    print(f'Help command = {help_cmd}')
    
    net_command = AXIS_STATE.get('Net_command', '')
    set_widget_value('TXT_Web_cmd', net_command)
    print(f'Net browser command = {net_command}')

    # --- Update Exclusive Buttons (Radio Buttons) ---
    
    # Op_Sys
    gr_dev = AXIS_STATE.get('gr_dev', '')
    if gr_dev == 'WIN':
        set_button_state('BUT_WIN', True)
    elif gr_dev == 'X':
        set_button_state('BUT_X', True)
    else:
        set_button_state('BUT_OpSys_Other', True)
        set_widget_value('TXT_Set_Op_Sys', gr_dev)
        # Enable the text field if needed
        # if hasattr(wWidget, 'widgets'): wWidget.widgets['TXT_Set_Op_Sys'].config(state='normal')

    # Print_Device
    print_dev = AXIS_STATE.get('Print_dev', '')
    if print_dev == 'PS':
        set_button_state('BUT_PS', True)
    elif print_dev == 'PCL':
        set_button_state('BUT_PCL', True)
    else:
        set_button_state('BUT_Print_Other', True)
        set_widget_value('TXT_Set_Print_Device', print_dev)

    # Location
    location = AXIS_STATE.get('location', '')
    if location == 'mac':
        set_button_state('BUT_Mac', True)
    elif location == 'ALS':
        set_button_state('BUT_ALS', True)
    elif location == 'NSLS':
        set_button_state('BUT_NSLS', True)
    else:
        set_button_state('BUT_Location_Other', True)
        set_widget_value('TXT_Set_Location', location)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing axis_peem_update ---")
    
    # Setup dummy state
    AXIS_STATE['ini_file'] = 'axis.ini'
    AXIS_STATE['CodePath'] = '/usr/local/axis'
    AXIS_STATE['DefPath'] = '/home/user/data'
    AXIS_STATE['ColTbl'] = 3
    AXIS_STATE['gr_dev'] = 'WIN'
    AXIS_STATE['Print_dev'] = 'PS'
    AXIS_STATE['location'] = 'ALS'
    
    # Create a dummy widget class to simulate the UI
    class DummyWidget:
        def __init__(self):
            self.widgets = {}
            # Create mock widgets (just objects with methods)
            for name in ['TXT_Ini_File', 'TXT_Source_Path', 'TXT_Data_Path', 
                         'TXT_Color_Table', 'TXT_Font', 'TXT_Print_command', 
                         'TXT_Help_cmd', 'TXT_Web_cmd', 'TXT_Set_Op_Sys',
                         'TXT_Set_Print_Device', 'TXT_Set_Location']:
                self.widgets[name] = tk.Entry() # Mock Entry
                
            for name in ['BUT_WIN', 'BUT_X', 'BUT_OpSys_Other',
                         'BUT_PS', 'BUT_PCL', 'BUT_Print_Other',
                         'BUT_Mac', 'BUT_ALS', 'BUT_NSLS', 'BUT_Location_Other']:
                self.widgets[name] = tk.Radiobutton() # Mock Radiobutton

    # Run the update function
    root = tk.Tk()
    root.withdraw()
    dummy_widget = DummyWidget()
    
    axis_peem_update(dummy_widget)
    
    print("Test complete.")

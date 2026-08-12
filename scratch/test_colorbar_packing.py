import tkinter as tk
from axis_dialog import AxisDialog
from axis_com import AXIS_STATE

root = tk.Tk()
root.geometry("800x600")

callbacks = {
    'exit': root.quit,
    'quit': root.destroy,
    'apply_color_scale': lambda: print("Apply color scale"),
    'reset_color_scale': lambda: print("Reset color scale")
}
option_vars = {
    'Axes': tk.BooleanVar(value=True),
    'Symbols': tk.BooleanVar(value=False),
    'ScaleBar': tk.BooleanVar(value=True),
    'Equal': tk.BooleanVar(value=True)
}

dialog = AxisDialog(root, app_callbacks=callbacks, option_vars=option_vars)
dialog.pack(fill=tk.BOTH, expand=True)

# Test inserting values
dialog.ent_cmax_v.insert(0, "1.234e+02")
dialog.ent_cmin_v.insert(0, "0.000e+00")

root.update()

cmax_vis = dialog.ent_cmax_v.winfo_viewable()
cmin_vis = dialog.ent_cmin_v.winfo_viewable()
cmax_val = dialog.ent_cmax_v.get()
cmin_val = dialog.ent_cmin_v.get()

print(f"ent_cmax_v visible: {cmax_vis}, value: '{cmax_val}'")
print(f"ent_cmin_v visible: {cmin_vis}, value: '{cmin_val}'")

root.destroy()

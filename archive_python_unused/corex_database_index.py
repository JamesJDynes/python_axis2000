import tkinter as tk
from tkinter import filedialog, messagebox
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_iseels_display(file=None, flat_table=False, plot=0, add_html=False):
    """
    Placeholder for the function that processes a single ISEELS file
    and returns a metadata string.
    """
    print(f"Processing file: {file}")
    
    # Simulate extracting metadata
    base_name = os.path.basename(file)
    name = "Hexaphenyldisilane"
    formula = "(C6H5)6Si2"
    alpha_formula = "C36H30Si2"
    edge = "C1s"
    ref_code = "HH13"
    reference = "Hitchcock (unpublished)"
    
    filename_part = base_name
    if add_html:
        # Simulate adding HTML link
        filename_part = f'<a href="data/{base_name}">{base_name}</a>'
        
    return f"{name}, {formula}, {alpha_formula}, {edge}, {filename_part}, {ref_code}, {reference}"

def corex_database_index(file=None):
    """
    Generates a CSV index file for a set of COREX database files.
    
    This function processes each ISEELS database file to generate a line
    in a CSV file, suitable for the Borealis (McMaster Dataverse) database.
    
    Args:
        file (list, optional): A list of file paths. If not provided, a dialog
                               is opened to select multiple files.
                               
    Returns:
        list: A list of the metadata strings created for the index.
    """
    
    if not file:
        # Open file dialog to select multiple files
        files = filedialog.askopenfilenames(
            title='Select ISEELS database files',
            filetypes=[("All files", "*.*")]
        )
        if not files:
            print("No files selected.")
            return []
    else:
        files = file

    n_files = len(files)
    index_list = [""] * n_files
    
    # Ask user if they want to add HTML code
    add_html = messagebox.askyesno("Question", "Add html code for clickable filenames?")
    
    # Process each file
    for i, filepath in enumerate(files):
        print(f"Processing {i+1}/{n_files}: {os.path.basename(filepath)}")
        
        # Call the display/processing function for each file
        metadata_string = ax_iseels_display(
            file=filepath, 
            flat_table=True, 
            plot=0, 
            add_html=add_html
        )
        
        index_list[i] = metadata_string
        
    # Write the index to a CSV file
    index_out = filedialog.asksaveasfilename(
        title='write index csv file',
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )
    
    if not index_out:
        print("Save cancelled.")
        return index_list
        
    try:
        with open(index_out, 'w') as f:
            # Write header
            f.write('Name,Formula,alpha-formula,edge,filename,Ref. Code,Reference\n')
            
            # Write data
            for line in index_list:
                f.write(line + '\n')
                
        print(f'Index list written to {index_out}')
        
    except Exception as e:
        print(f"Error writing index file: {e}")
        
    return index_list

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing corex_database_index ---")
    
    # Create dummy files to be selected
    dummy_files = ["a1-0cckk.os", "b2-1ddee.os"]
    for fname in dummy_files:
        with open(fname, "w") as f:
            f.write("dummy iseels data")
            
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_index.csv"
    messagebox.askyesno = lambda *args, **kwargs: True # Say yes to HTML
    
    # Run the function
    result = corex_database_index()
    
    print("\nGenerated index list:")
    for item in result:
        print(item)
        
    # Verify output file
    if os.path.exists("test_index.csv"):
        with open("test_index.csv", "r") as f:
            content = f.read()
            print("\nContent of test_index.csv:")
            print(content)
            assert '<a href' in content
    
    # Cleanup
    for fname in dummy_files:
        if os.path.exists(fname):
            os.remove(fname)
    if os.path.exists("test_index.csv"):
        os.remove("test_index.csv")
        
    print("\nTest complete.")

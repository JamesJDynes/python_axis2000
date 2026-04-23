import os
from tkinter import filedialog

def ax_make_html(filename=None, image_file=None, text=None):
    """
    Generates a simple HTML file containing an image and some text.
    
    This is a Python conversion of the IDL procedure AX_MAKE_HTML.
    
    Args:
        filename (str, optional): The name of the HTML file to create.
                                  If not provided, a dialog is opened.
        image_file (str, optional): The path to the image file to include.
        text (str, optional): The text to include below the image.
    """
    
    if not filename:
        filename = filedialog.asksaveasfilename(
            title="Save HTML file",
            defaultextension=".html",
            filetypes=[("HTML files", "*.html"), ("All files", "*.*")]
        )
        
    if not filename:
        print("HTML file creation cancelled.")
        return

    # Ensure the filename has an .html extension
    if not filename.lower().endswith('.html'):
        filename += '.html'
        
    # --- HTML Content ---
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
<title>{os.path.basename(filename)}</title>
</head>
<body>

<h2>Image Display</h2>
"""

    if image_file and os.path.exists(image_file):
        # Use a relative path if possible, or just the filename
        img_src = os.path.basename(image_file)
        html_content += f'<img src="{img_src}" alt="Image">\n'
    else:
        html_content += '<p>Image not found.</p>\n'
        
    if text:
        # Replace newlines with <br> tags for HTML display
        html_text = text.replace('\\n', '<br>').replace('\n', '<br>')
        html_content += f'<p>{html_text}</p>\n'
        
    html_content += """
</body>
</html>
"""

    # --- Write to File ---
    try:
        with open(filename, 'w') as f:
            f.write(html_content)
        print(f"Successfully created HTML file: {filename}")
    except Exception as e:
        print(f"Error writing HTML file: {e}")

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_make_html ---")
    
    # Create a dummy image file for the test
    dummy_image_file = "test_image.png"
    try:
        from PIL import Image
        import numpy as np
        # Create a simple 10x10 black and white checkerboard image
        img_data = np.zeros((10, 10), dtype=np.uint8)
        img_data[0:5, 0:5] = 255
        img_data[5:10, 5:10] = 255
        Image.fromarray(img_data).save(dummy_image_file)
    except ImportError:
        print("PIL/Pillow not found. Creating an empty image file.")
        with open(dummy_image_file, 'w') as f:
            pass # Create empty file
            
    # Define test parameters
    test_html_file = "test_output.html"
    test_text = "This is a test of the ax_make_html function.\\nIt includes an image and this text."
    
    # Run the function
    ax_make_html(filename=test_html_file, image_file=dummy_image_file, text=test_text)
    
    # Verify file creation
    if os.path.exists(test_html_file):
        print(f"Verified that '{test_html_file}' was created.")
        # You can open this file in a web browser to see the result.
    else:
        print(f"Error: '{test_html_file}' was not created.")
        
    # Cleanup
    if os.path.exists(dummy_image_file):
        os.remove(dummy_image_file)
    # Keep the html file for user to inspect
    # if os.path.exists(test_html_file):
    #     os.remove(test_html_file)

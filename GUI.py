import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os
import threading
from Pkl import BackgroundRemover

class BackgroundRemoverGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Background Remover - Pkl Model")
        self.root.geometry("800x600")
        self.root.minsize(600, 500)
        
        # Initialize background remover
        self.remover = BackgroundRemover()
        
        # Variables
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.is_processing = False
        
        # Create GUI
        self.create_widgets()
        
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Background Remover", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Input file selection
        ttk.Label(main_frame, text="Input Image:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        input_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(input_frame, textvariable=self.input_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(input_frame, text="Browse", command=self.browse_input).grid(row=0, column=1)
        
        # Output file selection
        ttk.Label(main_frame, text="Output Image:").grid(row=2, column=0, sticky=tk.W, pady=5)
        
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=2, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(0, weight=1)
        
        ttk.Entry(output_frame, textvariable=self.output_path, width=50).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=1)
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding="5")
        options_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # Size option
        ttk.Label(options_frame, text="Size:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.size_var = tk.StringVar(value="auto")
        size_combo = ttk.Combobox(options_frame, textvariable=self.size_var, 
                                 values=["auto", "preview", "regular", "hd", "full"], 
                                 state="readonly", width=15)
        size_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        # Format option
        ttk.Label(options_frame, text="Format:").grid(row=0, column=2, sticky=tk.W, padx=(20, 5))
        self.format_var = tk.StringVar(value="png")
        format_combo = ttk.Combobox(options_frame, textvariable=self.format_var, 
                                   values=["png", "jpg", "zip"], 
                                   state="readonly", width=10)
        format_combo.grid(row=0, column=3, sticky=tk.W, padx=5)
        
        # Crop option
        self.crop_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Crop empty space", variable=self.crop_var).grid(
            row=0, column=4, sticky=tk.W, padx=(20, 5))
        
        # Image preview frame
        preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding="5")
        preview_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Image labels
        self.original_label = ttk.Label(preview_frame, text="Original Image", relief=tk.SUNKEN)
        self.original_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        self.processed_label = ttk.Label(preview_frame, text="Processed Image", relief=tk.SUNKEN)
        self.processed_label.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="Preview Input", command=self.preview_input).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Remove Background", command=self.start_processing).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Configure grid weights
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
    def browse_input(self):
        filename = filedialog.askopenfilename(
            title="Select Input Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff *.webp"), ("All files", "*.*")]
        )
        if filename:
            self.input_path.set(filename)
            self.preview_input()
    
    def browse_output(self):
        filename = filedialog.asksaveasfilename(
            title="Save Output Image",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg"), ("All files", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
    
    def preview_input(self):
        if not self.input_path.get():
            return
            
        try:
            image = Image.open(self.input_path.get())
            image.thumbnail((300, 300))
            photo = ImageTk.PhotoImage(image)
            
            self.original_label.configure(image=photo, text="")
            self.original_label.image = photo
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load preview: {str(e)}")
    
    def start_processing(self):
        if not self.input_path.get():
            messagebox.showwarning("Warning", "Please select an input image")
            return
            
        if not self.output_path.get():
            # Auto-generate output path
            input_dir = os.path.dirname(self.input_path.get())
            input_name = os.path.splitext(os.path.basename(self.input_path.get()))[0]
            output_filename = f"{input_name}_no_bg.png"
            self.output_path.set(os.path.join(input_dir, output_filename))
        
        # Start processing in a separate thread
        self.is_processing = True
        self.progress.start()
        self.status_var.set("Processing...")
        
        thread = threading.Thread(target=self.process_image)
        thread.daemon = True
        thread.start()
    
    def process_image(self):
        try:
            result = self.remover.remove_background(
                self.input_path.get(),
                self.output_path.get(),
                size=self.size_var.get(),
                format=self.format_var.get(),
                crop=self.crop_var.get()
            )
            
            self.root.after(0, self.processing_complete, result)
            
        except Exception as e:
            self.root.after(0, self.processing_complete, {
                "success": False,
                "message": f"Error: {str(e)}"
            })
    
    def processing_complete(self, result):
        self.progress.stop()
        self.is_processing = False
        
        if result["success"]:
            self.status_var.set("Processing complete")
            messagebox.showinfo("Success", result["message"])
            
            # Show processed image
            try:
                image = Image.open(self.output_path.get())
                image.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(image)
                
                self.processed_label.configure(image=photo, text="")
                self.processed_label.image = photo
                
            except Exception as e:
                messagebox.showwarning("Warning", f"Could not load processed image preview: {str(e)}")
                
        else:
            self.status_var.set("Processing failed")
            messagebox.showerror("Error", result["message"])
    
    def clear_all(self):
        self.input_path.set("")
        self.output_path.set("")
        self.original_label.configure(image="", text="Original Image")
        self.processed_label.configure(image="", text="Processed Image")
        self.status_var.set("Ready")

def main():
    root = tk.Tk()
    app = BackgroundRemoverGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()

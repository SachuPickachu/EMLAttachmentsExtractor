#!/usr/bin/env python3
"""
EML Attachment Extractor - GUI Version

Simple Tkinter-based GUI for extracting attachments from EML files.
"""

import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from pathlib import Path

# Handle imports when running as PyInstaller bundle
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    import os
    # Add the directory containing the executable to the path
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        sys.path.insert(0, sys._MEIPASS)

# Import the extractor
from extract_attachments import AttachmentExtractor


class AttachmentExtractorGUI:
    """GUI application for EML attachment extraction."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("EML Attachment Extractor")
        self.root.geometry("700x650")
        self.root.resizable(True, True)
        
        # Variables
        self.input_folder = tk.StringVar(value="./eml_files/")
        self.output_folder = tk.StringVar(value="./extracted_attachments/")
        self.force_var = tk.BooleanVar()
        self.recursive_var = tk.BooleanVar()
        self.include_inline_var = tk.BooleanVar()
        self.metadata_var = tk.BooleanVar()
        self.verbose_var = tk.BooleanVar()
        
        # Extraction state
        self.extractor = None
        self.extraction_thread = None
        self.is_running = False
        
        # Create UI
        self.create_widgets()
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Create and layout all GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="EML Attachment Extractor", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Input folder
        ttk.Label(main_frame, text="Input Folder:").grid(row=1, column=0, sticky=tk.W, pady=5)
        input_entry = ttk.Entry(main_frame, textvariable=self.input_folder, width=50)
        input_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse...", 
                  command=self.select_input_folder).grid(row=1, column=2, pady=5)
        
        # Output folder
        ttk.Label(main_frame, text="Output Folder:").grid(row=2, column=0, sticky=tk.W, pady=5)
        output_entry = ttk.Entry(main_frame, textvariable=self.output_folder, width=50)
        output_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="Browse...", 
                  command=self.select_output_folder).grid(row=2, column=2, pady=5)
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding="10")
        options_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        options_frame.columnconfigure(0, weight=1)
        
        ttk.Checkbutton(options_frame, text="Force reprocess", 
                       variable=self.force_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Recursive scanning", 
                       variable=self.recursive_var).grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Include inline attachments", 
                       variable=self.include_inline_var).grid(row=2, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Save metadata", 
                       variable=self.metadata_var).grid(row=3, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Verbose logging", 
                       variable=self.verbose_var).grid(row=4, column=0, sticky=tk.W, pady=2)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=3, pady=10)
        
        self.extract_button = ttk.Button(buttons_frame, text="Extract Attachments", 
                                        command=self.start_extraction, width=20)
        self.extract_button.pack(side=tk.LEFT, padx=5)
        
        self.cancel_button = ttk.Button(buttons_frame, text="Cancel", 
                                       command=self.cancel_extraction, 
                                       state=tk.DISABLED, width=20)
        self.cancel_button.pack(side=tk.LEFT, padx=5)
        
        self.open_folder_button = ttk.Button(buttons_frame, text="Open Output Folder", 
                                            command=self.open_output_folder, width=20)
        self.open_folder_button.pack(side=tk.LEFT, padx=5)
        self.open_folder_button.config(state=tk.DISABLED)
        
        # Progress frame
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="10")
        progress_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        progress_frame.columnconfigure(0, weight=1)
        progress_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(5, weight=1)
        
        # Progress text area with scrollbar
        self.progress_text = scrolledtext.ScrolledText(progress_frame, height=15, 
                                                      wrap=tk.WORD, state=tk.DISABLED)
        self.progress_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    def select_input_folder(self):
        """Open folder picker for input folder."""
        folder = filedialog.askdirectory(title="Select Input Folder", 
                                        initialdir=self.input_folder.get())
        if folder:
            self.input_folder.set(folder)
    
    def select_output_folder(self):
        """Open folder picker for output folder."""
        folder = filedialog.askdirectory(title="Select Output Folder", 
                                        initialdir=self.output_folder.get())
        if folder:
            self.output_folder.set(folder)
    
    def update_progress(self, message):
        """Update progress text area (thread-safe)."""
        def _update():
            self.progress_text.config(state=tk.NORMAL)
            self.progress_text.insert(tk.END, message + "\n")
            self.progress_text.see(tk.END)
            self.progress_text.config(state=tk.DISABLED)
        
        # Schedule update on main thread
        self.root.after(0, _update)
    
    def start_extraction(self):
        """Start the extraction process in a separate thread."""
        # Validate input folder
        input_path = Path(self.input_folder.get())
        if not input_path.exists():
            messagebox.showerror("Error", f"Input folder does not exist:\n{input_path}")
            return
        
        if not input_path.is_dir():
            messagebox.showerror("Error", f"Input path is not a directory:\n{input_path}")
            return
        
        # Disable controls
        self.extract_button.config(state=tk.DISABLED)
        self.cancel_button.config(state=tk.NORMAL)
        self.is_running = True
        
        # Clear progress
        self.progress_text.config(state=tk.NORMAL)
        self.progress_text.delete(1.0, tk.END)
        self.progress_text.config(state=tk.DISABLED)
        
        # Create config
        config = {
            'force': self.force_var.get(),
            'recursive': self.recursive_var.get(),
            'include_inline': self.include_inline_var.get(),
            'metadata': self.metadata_var.get(),
            'verbose': self.verbose_var.get()
        }
        
        # Create extractor with progress callback
        output_path = Path(self.output_folder.get())
        self.extractor = AttachmentExtractor(input_path, output_path, config, 
                                            progress_callback=self.update_progress)
        
        # Start extraction in background thread
        self.extraction_thread = threading.Thread(target=self.run_extraction, daemon=True)
        self.extraction_thread.start()
    
    def run_extraction(self):
        """Run extraction (called in background thread)."""
        try:
            self.extractor.initialize_log()
            self.extractor.process_all()
            self.extractor.close()
            
            # Show completion message
            self.root.after(0, self.extraction_complete)
        except Exception as e:
            self.root.after(0, lambda: self.extraction_error(str(e)))
    
    def extraction_complete(self):
        """Handle extraction completion."""
        self.is_running = False
        self.extract_button.config(state=tk.NORMAL)
        self.cancel_button.config(state=tk.DISABLED)
        self.open_folder_button.config(state=tk.NORMAL)
        
        stats = self.extractor.stats
        message = (
            f"Extraction completed!\n\n"
            f"Total files found: {stats['total_found']}\n"
            f"Successful: {stats['successful']}\n"
            f"Partial Success: {stats['partial_success']}\n"
            f"Failed: {stats['failed']}\n"
            f"Skipped: {stats['skipped']}\n"
            f"Total attachments: {stats['total_attachments']}"
        )
        messagebox.showinfo("Extraction Complete", message)
    
    def extraction_error(self, error_msg):
        """Handle extraction error."""
        self.is_running = False
        self.extract_button.config(state=tk.NORMAL)
        self.cancel_button.config(state=tk.DISABLED)
        messagebox.showerror("Extraction Error", f"An error occurred:\n{error_msg}")
    
    def cancel_extraction(self):
        """Cancel the extraction process."""
        if self.is_running:
            if messagebox.askyesno("Cancel Extraction", 
                                  "Are you sure you want to cancel the extraction?"):
                self.is_running = False
                self.extract_button.config(state=tk.NORMAL)
                self.cancel_button.config(state=tk.DISABLED)
                self.update_progress("\n[Extraction cancelled by user]")
    
    def open_output_folder(self):
        """Open the output folder in the system file manager."""
        output_path = Path(self.output_folder.get())
        if output_path.exists():
            import platform
            system = platform.system()
            if system == 'Windows':
                import os
                os.startfile(output_path)
            elif system == 'Darwin':  # macOS
                import subprocess
                subprocess.run(['open', str(output_path)])
            else:  # Linux
                import subprocess
                subprocess.run(['xdg-open', str(output_path)])
        else:
            messagebox.showwarning("Folder Not Found", 
                                 f"Output folder does not exist:\n{output_path}")


def main():
    """Main entry point for GUI application."""
    root = tk.Tk()
    app = AttachmentExtractorGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

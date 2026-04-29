import os
import threading
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText


class BackCrypt:
    # Initiate variables
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("BackCrypt tool")
        self.root.geometry("1700x1400")
        self.root.minsize(900, 600)

        self.local_backup_dir = tk.StringVar()
        self.archive_prefix = tk.StringVar(value="backup")
        self.rclone_remote = tk.StringVar(value="gdrive")
        self.rclone_remote_dir = tk.StringVar(value="Backups")
        self.upload_to_gdrive = tk.BooleanVar(value=True)
        self.compression = tk.StringVar(value="gz")
        self.retention_days = tk.StringVar(value="14")
        self.crypt_delete_original = tk.BooleanVar(value=True)
        
        self.config_path = tk.StringVar(value="backcrypt.conf")
        self.script_path = tk.StringVar(value="./backcrypt.sh")

        self.crypto_password = tk.StringVar()
        self.crypt_target = tk.StringVar()

        self.source_dirs = []

        self.build_ui()
    # Create 4 section frame: backup,crypt,run,log
    def build_ui(self) -> None:
        container = ttk.Frame(self.root)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)

        scrollable_frame = ttk.Frame(canvas)

        canvas_window = canvas.create_window(
            (0, 0),
            window=scrollable_frame,
            anchor="nw"
        )

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        scrollable_frame.bind("<Configure>", update_scroll_region)

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        
        # Scrolling
        scrollbar.pack(side="right", fill="y")
        def on_mousewheel(event):
            if event.num == 4:
                canvas.yview_scroll(-3, "units")
            elif event.num == 5:
                canvas.yview_scroll(3, "units")
            elif event.delta:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        self.root.bind_all("<Button-4>", on_mousewheel)
        self.root.bind_all("<Button-5>", on_mousewheel)
        self.root.bind_all("<MouseWheel>", on_mousewheel)
        main = scrollable_frame

        backup_section = ttk.LabelFrame(main, text="Backup", padding=10)
        backup_section.pack(fill="x", padx=8, pady=6)

        crypto_section = ttk.LabelFrame(main, text="Crypto", padding=10)
        crypto_section.pack(fill="x", padx=8, pady=6)

        actions_section = ttk.LabelFrame(main, text="Running", padding=10)
        actions_section.pack(fill="x", padx=8, pady=6)

        self.build_backup_section(backup_section)
        self.build_crypto_section(crypto_section)
        self.build_actions_section(actions_section)
        self.build_log_section(main)
        
    
        
    def build_backup_section(self, parent: ttk.Frame) -> None:
        bsources_frame = ttk.LabelFrame(parent, text="Backup source folders", padding=10)
        bsources_frame.pack(fill="x", padx=4, pady=4)
        
        #Source folder handling
        list_frame = ttk.Frame(bsources_frame)
        list_frame.pack(fill="x", expand=True)

        self.sources_listbox = tk.Listbox(list_frame, height=3)
        self.sources_listbox.pack(side="left", fill="x", expand=True)

        bsources_buttons = ttk.Frame(list_frame)
        bsources_buttons.pack(side="left", padx=8)

        ttk.Button(
            bsources_buttons,
            text="Add folder",
            command=self.add_backup_source_dir
        ).pack(fill="x", pady=2)

        ttk.Button(
            bsources_buttons,
            text="Remove selected",
            command=self.remove_backup_selected_source
        ).pack(fill="x", pady=2)

        ttk.Button(
            bsources_buttons,
            text="Clear all",
            command=self.clear_backup_sources
        ).pack(fill="x", pady=2)

        # Settings panel
        settings_frame = ttk.LabelFrame(parent, text="Backup settings", padding=10)
        settings_frame.pack(fill="x", padx=4, pady=4)

        settings_frame.columnconfigure(1, weight=1)
        settings_frame.columnconfigure(3, weight=1)

        ttk.Label(settings_frame, text="Local backup folder:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        ttk.Entry(settings_frame, textvariable=self.local_backup_dir).grid(
            row=0, column=1, sticky="ew", pady=4
        )
        ttk.Button(settings_frame, text="Browse", command=self.choose_local_backup_dir).grid(
            row=0, column=2, padx=6, pady=4
        )

        ttk.Label(settings_frame, text="Archive prefix:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        ttk.Entry(settings_frame, textvariable=self.archive_prefix).grid(
            row=1, column=1, sticky="ew", pady=4
        )

        ttk.Label(settings_frame, text="Compression:").grid(
            row=1, column=2, sticky="w", pady=4
        )
        compression_box = ttk.Combobox(
            settings_frame,
            textvariable=self.compression,
            state="readonly",
            values=["gz", "xz", "zst"]
        )
        compression_box.grid(row=1, column=3, sticky="ew", pady=4)

        ttk.Label(settings_frame, text="Retention days:").grid(
            row=2, column=0, sticky="w", pady=4
        )
        ttk.Entry(settings_frame, textvariable=self.retention_days).grid(
            row=2, column=1, sticky="ew", pady=4
        )

        ttk.Checkbutton(
            settings_frame,
            text="Upload to Google Drive",
            variable=self.upload_to_gdrive
        ).grid(row=2, column=2, columnspan=2, sticky="w", pady=4)

        ttk.Label(settings_frame, text="Rclone remote:").grid(
            row=3, column=0, sticky="w", pady=4
        )
        ttk.Entry(settings_frame, textvariable=self.rclone_remote).grid(
            row=3, column=1, sticky="ew", pady=4
        )

        ttk.Label(settings_frame, text="Remote folder:").grid(
            row=3, column=2, sticky="w", pady=4
        )
        ttk.Entry(settings_frame, textvariable=self.rclone_remote_dir).grid(
            row=3, column=3, sticky="ew", pady=4
        )

    def build_crypto_section(self, parent: ttk.Frame) -> None:
       
        crypto_frame = ttk.LabelFrame(parent, text="Crypto target", padding=10)
        crypto_frame.pack(fill="x", padx=4, pady=4)
        crypto_frame.columnconfigure(1, weight=1)
        crypto_frame.columnconfigure(1, weight=1)

        # Source file/folder settings
        ttk.Label(crypto_frame, text="Source file/folder:").grid(
            row=0, column=0, sticky="w", pady=4
        )

        ttk.Entry(crypto_frame, textvariable=self.crypt_target).grid(
            row=0, column=1, columnspan=3, sticky="ew", pady=4
        )

       
        button_row = ttk.Frame(crypto_frame)
        button_row.grid(row=1, column=0, columnspan=4, sticky="w", pady=4)

        ttk.Button(
            button_row,
            text="Select file",
            command=self.choose_crypt_file
        ).pack(side="left", padx=4)

        ttk.Button(
            button_row,
            text="Select folder",
            command=self.choose_crypt_folder
        ).pack(side="left", padx=4)

        # Password field
        ttk.Label(crypto_frame, text="Password:").grid(
            row=2, column=0, sticky="w", pady=4
        )

        ttk.Entry(
            crypto_frame,
            textvariable=self.crypto_password,
            show="*"
        ).grid(row=2, column=1, columnspan=3, sticky="ew", pady=4)
        
        ttk.Checkbutton(
            crypto_frame,
            text="Delete file after operation (encrypt/decrypt)",
            variable=self.crypt_delete_original
        ).grid(row=3, column=1, columnspan=3, sticky="w", pady=4)

    def build_actions_section(self, parent: ttk.Frame) -> None:
        actions_frame = ttk.LabelFrame(parent, text="Run settings", padding=10)
        actions_frame.pack(fill="x", padx=4, pady=8)
        
        # Settings of Conf and Shell files
        ttk.Label(actions_frame, text="Config file:").grid(
            row=0, column=0, sticky="w", pady=4
        )
        ttk.Entry(actions_frame, textvariable=self.config_path).grid(
            row=0, column=1, sticky="ew", pady=4
        )
        ttk.Button(actions_frame, text="Browse", command=self.choose_config_path).grid(
            row=0, column=2, padx=6, pady=4
        )

        ttk.Label(actions_frame, text="Script:").grid(
            row=1, column=0, sticky="w", pady=4
        )
        ttk.Entry(actions_frame, textvariable=self.script_path).grid(
            row=1, column=1, sticky="ew", pady=4
        )
        ttk.Button(actions_frame, text="Browse", command=self.choose_script_path).grid(
            row=1, column=2, padx=6, pady=4
        )
        
        # Button section
        button_frame = ttk.Frame(actions_frame)
        button_frame.grid(row=2, column=0, columnspan=3, sticky="w", pady=8)

        ttk.Button(
            button_frame,
            text="Open config",
            command=self.load_config_if_exists
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Save config",
            command=self.save_config
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Backup",
            command=lambda: self.run_action("backup")
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Encrypt",
            command=lambda: self.run_action("encrypt")
        ).pack(side="left", padx=4)

        ttk.Button(
            button_frame,
            text="Decrypt",
            command=lambda: self.run_action("decrypt")
        ).pack(side="left", padx=4)

    def build_log_section(self, parent: ttk.Frame) -> None:
        log_frame = ttk.LabelFrame(parent, text="Output", padding=10)
        log_frame.pack(fill="both", expand=True, padx=4, pady=4)

        self.log_text = ScrolledText(log_frame, wrap="word", height=5)
        self.log_text.pack(fill="both", expand=True)

    def add_backup_source_dir(self) -> None:
        folder = filedialog.askdirectory(title="Select source folder")
        if folder and folder not in self.source_dirs:
            self.source_dirs.append(folder)
            self.sources_listbox.insert(tk.END, folder)

    def remove_backup_selected_source(self) -> None:
        selection = self.sources_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        self.sources_listbox.delete(index)
        del self.source_dirs[index]

    def clear_backup_sources(self) -> None:
        self.sources_listbox.delete(0, tk.END)
        self.source_dirs.clear()

    def choose_local_backup_dir(self) -> None:
        folder = filedialog.askdirectory(title="Select local backup folder")
        if folder:
            self.local_backup_dir.set(folder)

    def choose_crypt_file(self) -> None:
        path = filedialog.askopenfilename(title="Select file to encrypt/decrypt")
        if path:
            self.crypt_target.set(path)

    def choose_crypt_folder(self) -> None:
        folder = filedialog.askdirectory(title="Select folder to encrypt/decrypt")
        if folder:
            self.crypt_target.set(folder)

    def choose_config_path(self) -> None:
        path = filedialog.asksaveasfilename(
            title="Select config file",
            defaultextension=".conf",
            filetypes=[("Config files", "*.conf"), ("All files", "*.*")]
        )
        if path:
            self.config_path.set(path)

    def choose_script_path(self) -> None:
        path = filedialog.askopenfilename(
            title="Select backup script",
            filetypes=[("Shell scripts", "*.sh"), ("All files", "*.*")]
        )
        if path:
            self.script_path.set(path)
            
    # Add log record
    def log(self, message: str) -> None:
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()

    def validate_backup_inputs(self) -> bool:
        if not self.source_dirs:
            messagebox.showerror("Validation error", "Please add at least one backup source folder.")
            return False

        if not self.local_backup_dir.get().strip():
            messagebox.showerror("Validation error", "Please select a local backup folder.")
            return False

        if not self.retention_days.get().strip().isdigit():
            messagebox.showerror("Validation error", "Retention days must be a whole number.")
            return False

        return True

    def validate_crypto_inputs(self) -> bool:
        if not self.crypt_target.get().strip():
            messagebox.showerror("Validation error", "Please select a crypto target file or folder.")
            return False

        if not os.path.exists(self.crypt_target.get().strip()):
            messagebox.showerror("Validation error", "Crypto target does not exist.")
            return False

        if not self.crypto_password.get().strip():
            messagebox.showerror("Validation error", "Please enter a crypto password.")
            return False

        return True

    def generate_config_content(self) -> str:
        source_lines = "\n".join(f'  "{path}"' for path in self.source_dirs)

        return f'''BACKUP_SOURCE_DIRS=(
{source_lines}
)

LOCAL_BACKUP_DIR="{self.local_backup_dir.get().strip()}"
ARCHIVE_PREFIX="{self.archive_prefix.get().strip()}"
RCLONE_REMOTE="{self.rclone_remote.get().strip()}"
RCLONE_REMOTE_DIR="{self.rclone_remote_dir.get().strip()}"
UPLOAD_TO_GDRIVE={str(self.upload_to_gdrive.get()).lower()}
COMPRESSION="{self.compression.get().strip()}"
RETENTION_DAYS={self.retention_days.get().strip()}


CRYPT_DELETE_ORIGINAL={str(self.crypt_delete_original.get()).lower()}
'''

    # Save settings to Conf file
    def save_config(self) -> None:
        path = self.config_path.get().strip()

        if not path:
            messagebox.showerror("Validation error", "Please choose a config file path.")
            return

        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.generate_config_content())

            self.log(f"Config saved: {path}")
            messagebox.showinfo("Success", "Config file saved successfully.")

        except Exception as exc:
            messagebox.showerror("Save error", f"Could not save config:\n{exc}")
    # Upload config elements to UI
    def load_config_if_exists(self) -> None:
        path = filedialog.askopenfilename(
            title="Open config file",
            filetypes=[("Config files", "*.conf"), ("All files", "*.*")]
        )

        if not path:
            return

        self.config_path.set(path)
        self.log(f"Config selected: {path}")
        self.log("Loading existing config parsing can be added next.")

    # Execute target action
    def run_action(self, action: str) -> None:
        script_path = self.script_path.get().strip()
        config_path = self.config_path.get().strip()

        if action == "backup" and not self.validate_backup_inputs():
            return

        if action in ("encrypt", "decrypt") and not self.validate_crypto_inputs():
            return

        if not os.path.isfile(script_path):
            messagebox.showerror("Error", f"Script not found:\n{script_path}")
            return

        try:
            with open(config_path, "w", encoding="utf-8") as f:
                f.write(self.generate_config_content())

        except Exception as exc:
            messagebox.showerror("Error", f"Config write failed:\n{exc}")
            return

        self.log(f"Starting: {action}")

        thread = threading.Thread(
            target=self._run_thread,
            args=(script_path, config_path, action),
            daemon=True
        )
        thread.start()

    def _run_thread(self, script_path: str, config_path: str, action: str) -> None:
        try:
            # Load environment variables
            env = os.environ.copy()

            # Add password env variable to process
            password = self.crypto_password.get().strip()
            if password:
                env["BACKCRYPT_PASSPHRASE"] = password
                
            # bash script_path config_path action
           
            cmd = ["bash", script_path, config_path, action]

            if action in ("encrypt", "decrypt"):
                cmd.append(self.crypt_target.get().strip())

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                env=env
            )
           
            # stream of console, write to log with safe mode
            if process.stdout is not None:
                for line in process.stdout:
                    self.root.after(0, self.log, line.rstrip())
            # Wait for exit
            exit_code = process.wait()

            if exit_code == 0:
                self.root.after(0, self.log, f"{action} finished successfully.")
            else:
                self.root.after(0, self.log, f"{action} failed: {exit_code}")

        except Exception as exc:
            self.root.after(0, self.log, f"Execution error: {exc}")


def main() -> None:
    root = tk.Tk()
    app = BackCrypt(root)
    root.mainloop()


if __name__ == "__main__":
    main()

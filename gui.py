import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from script import organize_media


def main():
    root = tk.Tk()
    root.title("Image sorter")
    root.minsize(520, 360)

    source_var = tk.StringVar()
    dest_var = tk.StringVar()

    def browse_source():
        path = filedialog.askdirectory(title="Source folder")
        if path:
            source_var.set(path)

    def browse_dest():
        path = filedialog.askdirectory(title="Destination folder")
        if path:
            dest_var.set(path)

    def log(msg: str):
        def append():
            log_box.insert(tk.END, msg + "\n")
            log_box.see(tk.END)

        root.after(0, append)

    def run_organize():
        src = source_var.get().strip()
        dst = dest_var.get().strip()
        if not src or not dst:
            messagebox.showwarning("Missing folder", "Please choose both source and destination folders.")
            return
        src_path = Path(src)
        dst_path = Path(dst)
        if not src_path.is_dir():
            messagebox.showerror("Invalid source", f"Source is not a directory:\n{src_path}")
            return
        organize_btn.config(state=tk.DISABLED)

        def task():
            try:
                organize_media(src_path, dst_path, log=log)
                root.after(0, lambda: log("Done."))
            except Exception as e:
                root.after(0, lambda err=e: messagebox.showerror("Error", str(err)))
            finally:
                root.after(0, lambda: organize_btn.config(state=tk.NORMAL))

        threading.Thread(target=task, daemon=True).start()

    pad = {"padx": 8, "pady": 4}
    main_frame = ttk.Frame(root, padding=12)
    main_frame.pack(fill=tk.BOTH, expand=True)

    row1 = ttk.Frame(main_frame)
    row1.pack(fill=tk.X, **pad)
    ttk.Label(row1, text="Source:", width=12).pack(side=tk.LEFT)
    ttk.Entry(row1, textvariable=source_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    ttk.Button(row1, text="Browse…", command=browse_source).pack(side=tk.RIGHT)

    row2 = ttk.Frame(main_frame)
    row2.pack(fill=tk.X, **pad)
    ttk.Label(row2, text="Destination:", width=12).pack(side=tk.LEFT)
    ttk.Entry(row2, textvariable=dest_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
    ttk.Button(row2, text="Browse…", command=browse_dest).pack(side=tk.RIGHT)

    btn_row = ttk.Frame(main_frame)
    btn_row.pack(fill=tk.X, **pad)
    organize_btn = ttk.Button(btn_row, text="Organize", command=run_organize)
    organize_btn.pack(side=tk.LEFT)
    ttk.Button(btn_row, text="Quit", command=root.destroy).pack(side=tk.LEFT, padx=(8, 0))

    ttk.Label(main_frame, text="Log").pack(anchor=tk.W, **pad)
    log_box = scrolledtext.ScrolledText(main_frame, height=14, wrap=tk.WORD, state=tk.NORMAL)
    log_box.pack(fill=tk.BOTH, expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()

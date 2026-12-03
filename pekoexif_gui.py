#!/usr/bin/env python3
"""
PekoExif GUI - EXIF metadata viewer
Cross-platform Tkinter interface for Kali Linux, Windows, and macOS.
"""

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

try:
    import exifread
except ImportError:
    exifread = None


class PekoExifApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PekoExif | Metadata Viewer")
        self.root.geometry("900x620")
        self.root.minsize(700, 480)
        self.root.configure(bg="#101820")

        self.file_path = tk.StringVar()
        self.status = tk.StringVar(value="Ready — choose an image to inspect")
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background="#17232d",
            foreground="#e6f1f5",
            fieldbackground="#17232d",
            rowheight=27,
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background="#087e8b",
            foreground="white",
            font=("TkDefaultFont", 10, "bold"),
        )
        style.map("Treeview", background=[("selected", "#075b66")])

        header = tk.Frame(self.root, bg="#101820", padx=22, pady=18)
        header.pack(fill="x")

        tk.Label(
            header, text="PekoExif", bg="#101820", fg="#22d3ee",
            font=("TkDefaultFont", 25, "bold")
        ).pack(anchor="w")
        tk.Label(
            header, text="IMAGE METADATA EXTRACTOR  •  Created by Peko Sarshu",
            bg="#101820", fg="#a9bac5", font=("TkDefaultFont", 9)
        ).pack(anchor="w", pady=(3, 0))

        controls = tk.Frame(self.root, bg="#101820", padx=22)
        controls.pack(fill="x", pady=(2, 12))

        self.path_entry = tk.Entry(
            controls, textvariable=self.file_path, bg="#17232d", fg="#e6f1f5",
            insertbackground="white", relief="flat", font=("TkDefaultFont", 10)
        )
        self.path_entry.pack(side="left", fill="x", expand=True, ipady=9, padx=(0, 9))

        tk.Button(
            controls, text="Browse Image", command=self.browse_file,
            bg="#087e8b", fg="white", activebackground="#075b66",
            activeforeground="white", relief="flat", padx=15, pady=8,
            cursor="hand2"
        ).pack(side="left")

        tk.Button(
            controls, text="Extract", command=self.extract_metadata,
            bg="#155e75", fg="white", activebackground="#164e63",
            activeforeground="white", relief="flat", padx=18, pady=8,
            cursor="hand2"
        ).pack(side="left", padx=(8, 0))

        table_frame = tk.Frame(self.root, bg="#101820", padx=22, pady=4)
        table_frame.pack(fill="both", expand=True)

        columns = ("tag", "value")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("tag", text="METADATA TAG")
        self.tree.heading("value", text="VALUE")
        self.tree.column("tag", width=260, minwidth=160, anchor="w")
        self.tree.column("value", width=570, minwidth=250, anchor="w")

        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        footer = tk.Frame(self.root, bg="#0b1218", padx=22, pady=10)
        footer.pack(fill="x")
        tk.Label(
            footer, textvariable=self.status, bg="#0b1218", fg="#9fb3c1",
            anchor="w", font=("TkDefaultFont", 9)
        ).pack(fill="x")

    def browse_file(self):
        path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.tif *.tiff *.png *.webp"),
                ("All files", "*.*"),
            ],
        )
        if path:
            self.file_path.set(path)
            self.extract_metadata()

    def extract_metadata(self):
        path = self.file_path.get().strip().strip('"')
        if not path:
            messagebox.showwarning("PekoExif", "Please select an image first.")
            return
        if not os.path.isfile(path):
            messagebox.showerror("PekoExif", f"File not found:\n{path}")
            return
        if exifread is None:
            messagebox.showerror(
                "Missing dependency",
                "The exifread package is not installed.\n\n"
                "Install it with:\npython3 -m pip install exifread",
            )
            return

        self.tree.delete(*self.tree.get_children())
        try:
            with open(path, "rb") as image_file:
                tags = exifread.process_file(image_file, details=False)

            if not tags:
                self.status.set("No EXIF metadata found in this file")
                messagebox.showinfo("PekoExif", "No EXIF metadata found in this image.")
                return

            for tag, value in tags.items():
                self.tree.insert("", "end", values=(str(tag), str(value)))

            self.status.set(f"{len(tags)} metadata tags found  |  {os.path.basename(path)}")
        except Exception as exc:
            self.status.set("Could not read image metadata")
            messagebox.showerror("PekoExif error", str(exc))

    def run(self):
        self.root.mainloop()


def main():
    root = tk.Tk()
    app = PekoExifApp(root)
    app.run()


if __name__ == "__main__":
    main()

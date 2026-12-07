"""RecoverIt desktop interface. Launch with python recoverit_gui.py."""

import csv
from datetime import datetime
import json
import os
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from recoverit_scanner import recover

BASE = Path(__file__).resolve().parent


class RecoverItApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RecoverIt | Disk Forensics")
        self.root.geometry("1100x700")
        self.root.minsize(850, 580)
        self.results_dir = None
        self.events = Queue()
        self.busy = False
        self.image_path = tk.StringVar(value=str(BASE / "recoverit_sample.img"))
        self.jpeg = tk.BooleanVar(value=True)
        self.pdf = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="Ready. Select an image and click Recover Files.")
        self.integrity = tk.StringVar(value="Evidence integrity awaiting recovery")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=9)
        style.configure("Treeview", rowheight=30)
        style.configure("Title.TLabel", font=("Segoe UI", 25, "bold"))
        frame = ttk.Frame(root, padding=24)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="RecoverIt", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="JPEG and PDF recovery from sample disk images").pack(anchor="w", pady=(0, 20))
        source = ttk.LabelFrame(frame, text="Evidence image", padding=12)
        source.pack(fill="x")
        ttk.Entry(source, textvariable=self.image_path).pack(side="left", fill="x", expand=True)
        ttk.Button(source, text="Browse Image", command=self.browse_image).pack(side="left", padx=(10, 0))
        types = ttk.Frame(frame)
        types.pack(fill="x", pady=12)
        ttk.Checkbutton(types, text="JPEG", variable=self.jpeg).pack(side="left")
        ttk.Checkbutton(types, text="PDF", variable=self.pdf).pack(side="left", padx=16)
        actions = ttk.Frame(frame)
        actions.pack(fill="x", pady=(0, 12))
        self.buttons = []
        for title, callback in (
            ("Recover Files", self.start_recovery),
            ("View Log", self.load_log),
            ("View Charts", self.start_charts),
            ("Open Output Folder", self.open_output),
            ("Open Selected File", self.open_selected),
        ):
            button = ttk.Button(actions, text=title, command=callback)
            button.pack(side="left", padx=(0, 8))
            self.buttons.append(button)
        ttk.Label(frame, textvariable=self.status, wraplength=980).pack(anchor="w", pady=(0, 8))
        ttk.Label(frame, textvariable=self.integrity, wraplength=980).pack(anchor="w", pady=(0, 12))
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill="both", expand=True)
        columns = ("offset", "type", "status", "size_bytes", "filename")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        for column, title, width in zip(
            columns, ("Offset (bytes)", "Type", "Status", "Size (bytes)", "Filename"),
            (120, 65, 160, 110, 270),
        ):
            self.table.heading(column, text=title)
            self.table.column(column, width=width, minwidth=60)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<Double-1>", lambda event: self.open_selected())
        self.root.after(100, self.poll_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def browse_image(self):
        filename = filedialog.askopenfilename(
            title="Select a sample disk image",
            filetypes=[("Disk images", "*.img *.raw *.dd"), ("All files", "*.*")],
        )
        if filename:
            self.image_path.set(filename)

    def run_task(self, task, completion):
        self.busy = True
        for button in self.buttons:
            button.state(["disabled"])

        def worker():
            try:
                result = task()
            except Exception as error:
                self.events.put(("error", str(error)))
            else:
                self.events.put((completion, result))
        Thread(target=worker, daemon=True).start()

    def start_recovery(self):
        image = Path(self.image_path.get().strip().strip('"'))
        kinds = [kind for kind, selected in (("jpg", self.jpeg.get()), ("pdf", self.pdf.get())) if selected]
        if not image.is_file() or not kinds:
            messagebox.showerror("Check selection", "Choose an existing image and at least one file type.")
            return
        parent = filedialog.askdirectory(title="Choose where to save a new recovery folder", initialdir=BASE)
        if not parent:
            return
        output = Path(parent) / ("recovery_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
        self.status.set("Recovering files and verifying the evidence image...")
        self.integrity.set("Verification in progress")

        def task():
            recover(image, output, kinds)
            return output / "recovery_log.csv"
        self.run_task(task, "recovered")

    def load_log(self):
        filename = filedialog.askopenfilename(
            title="Open a RecoverIt recovery log", initialdir=BASE,
            filetypes=[("CSV log", "*.csv")],
        )
        if filename:
            try:
                self.display_log(Path(filename))
            except (OSError, ValueError, csv.Error, UnicodeError) as error:
                messagebox.showerror("Cannot read log", str(error))

    def display_log(self, path):
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            required = set(self.table["columns"])
            if not required.issubset(reader.fieldnames or []):
                raise ValueError("Choose a RecoverIt log containing all five result columns.")
            rows = list(reader)
        self.results_dir = path.parent
        self.log_path = path
        for item in self.table.get_children():
            self.table.delete(item)
        for row in rows:
            self.table.insert("", "end", values=[row.get(column) or "-" for column in self.table["columns"]])
        recovered = sum(row["status"] == "recovered" for row in rows)
        self.status.set(f"{recovered} recovered files | {len(rows) - recovered} other candidates | {path.parent}")
        self.integrity.set("Evidence integrity record unavailable for this log")
        record = path.parent / "evidence_integrity.json"
        if record.exists():
            try:
                evidence = json.loads(record.read_text(encoding="utf-8"))
                before = evidence["sha256_before"]
                after = evidence["sha256_after"]
                matched = evidence["hashes_match"] is True and before == after
                result = "MATCH" if matched else "MISMATCH"
                self.integrity.set(f"Recorded SHA-256 {result}\nBefore  {before}\nAfter    {after}")
            except (OSError, ValueError, KeyError, TypeError):
                self.integrity.set("Evidence integrity record could not be read")

    def start_charts(self):
        if self.results_dir is None:
            messagebox.showinfo("Select results", "Recover files or use View Log first.")
            return
        log_path = self.log_path
        self.status.set("Generating three charts...")

        def task():
            from recoverit_analysis import create_charts
            create_charts(log_path)
            return log_path.parent / "charts"
        self.run_task(task, "charts")

    def show_charts(self, directory):
        window = tk.Toplevel(self.root)
        window.title("RecoverIt | Recovery charts")
        notebook = ttk.Notebook(window)
        notebook.pack(fill="both", expand=True)
        window.images = []
        for title, name in (
            ("Recovered files", "recovered_by_type.png"),
            ("File sizes", "size_histogram.png"),
            ("Image offsets", "offset_scatter.png"),
        ):
            image = tk.PhotoImage(file=str(directory / name)).subsample(2)
            window.images.append(image)
            label = ttk.Label(notebook, image=image)
            notebook.add(label, text=title)
        self.status.set(f"Three charts generated in {directory}")

    def open_output(self):
        if self.results_dir is None:
            messagebox.showinfo("Select results", "Recover files or use View Log first.")
            return
        try:
            os.startfile(str(self.results_dir))
        except OSError as error:
            messagebox.showerror("Cannot open folder", str(error))

    def open_selected(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showinfo("Select a file", "Select a recovered file in the table first.")
            return
        name = self.table.item(selection[0], "values")[4]
        if name == "-" or Path(name).name != name:
            messagebox.showinfo("No recovered file", "This candidate has no recovered file.")
            return
        try:
            os.startfile(str(self.results_dir / name))
        except OSError as error:
            messagebox.showerror("Cannot open file", str(error))

    def poll_events(self):
        try:
            event, value = self.events.get_nowait()
        except Empty:
            pass
        else:
            self.busy = False
            for button in self.buttons:
                button.state(["!disabled"])
            try:
                if event == "error":
                    self.status.set("Operation failed. Check the message and try again.")
                    self.integrity.set("Operation did not complete successfully")
                    messagebox.showerror("Operation failed", value)
                elif event == "recovered":
                    self.display_log(value)
                elif event == "charts":
                    self.show_charts(value)
            except (OSError, ValueError, tk.TclError) as error:
                messagebox.showerror("Cannot display results", str(error))
        self.root.after(100, self.poll_events)

    def close(self):
        if self.busy:
            messagebox.showinfo("Working", "Wait for the current recovery or chart operation to finish.")
            return
        self.root.destroy()


def main():
    root = tk.Tk()
    RecoverItApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

import csv
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

FILENAME = "workouts.csv"
HEADERS = ["Workout Name", "Type", "Duration", "Intensity", "Target Muscles", "Equipment", "Reps/Sets", "Calories", "Trainer Notes", "Date", "Exercises"]

def init_csv():
    if not os.path.exists(FILENAME):
        with open(FILENAME, "w", newline="") as f:
            csv.writer(f).writerow(HEADERS)

def read_rows():
    if not os.path.exists(FILENAME):
        return []
    with open(FILENAME, "r", newline="") as f:
        r = list(csv.reader(f))
    if not r:
        return []
    hdr = r[0]
    rows = r[1:] if hdr == HEADERS else r
    return [row + [""] * (len(HEADERS) - len(row)) for row in rows]

def write_rows(rows):
    with open(FILENAME, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADERS)
        w.writerows(rows)

def append_row(row):
    need_header = not os.path.exists(FILENAME) or os.path.getsize(FILENAME) == 0
    with open(FILENAME, "a", newline="") as f:
        w = csv.writer(f)
        if need_header:
            w.writerow(HEADERS)
        w.writerow(row)

def refresh_table(dataset=None):
    for i in tree.get_children():
        tree.delete(i)
    rows = dataset if dataset is not None else read_rows()
    for idx, row in enumerate(rows):
        tree.insert("", "end", iid=idx, values=row)

def clear_inputs():
    for k, e in fields.items():
        if k == "Date":
            continue
        e.delete(0, tk.END)

def add_workout():
    row = []
    for col in HEADERS:
        if col == "Date":
            row.append(datetime.today().strftime("%Y-%m-%d"))
        else:
            val = fields[col].get().strip()
            if col != "Exercises" and not val:
                messagebox.showwarning("Warning", f"{col} cannot be empty.")
                return
            row.append(val)
    append_row(row)
    messagebox.showinfo("Saved", "Workout added.")
    clear_inputs()
    refresh_table()

def delete_workout():
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning", "Select a workout to delete.")
        return
    idx = int(sel[0])
    rows = read_rows()
    if idx >= len(rows):
        return
    del rows[idx]
    write_rows(rows)
    clear_inputs()
    refresh_table()

def on_select(event=None):
    sel = tree.selection()
    if not sel:
        return
    idx = int(sel[0])
    rows = read_rows()
    if idx >= len(rows):
        return
    row = rows[idx]
    for i, col in enumerate(HEADERS):
        if col == "Date":
            fields[col].config(state="normal")
            fields[col].delete(0, tk.END)
            fields[col].insert(0, row[i])
            fields[col].config(state="readonly")
        else:
            fields[col].delete(0, tk.END)
            fields[col].insert(0, row[i])

def update_workout():
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning", "Select a workout to update.")
        return
    idx = int(sel[0])
    rows = read_rows()
    if idx >= len(rows):
        return
    new_row = []
    for col in HEADERS:
        if col == "Date":
            new_row.append(datetime.today().strftime("%Y-%m-%d"))
        else:
            val = fields[col].get().strip()
            if col != "Exercises" and not val:
                messagebox.showwarning("Warning", f"{col} cannot be empty.")
                return
            new_row.append(val)
    rows[idx] = new_row
    write_rows(rows)
    messagebox.showinfo("Updated", "Workout updated.")
    clear_inputs()
    refresh_table()

def search_workouts(*args):
    term = search_var.get().strip().lower()
    rows = read_rows()
    if not term:
        refresh_table(rows)
        return
    res = [r for r in rows if term in ", ".join(r).lower()]
    refresh_table(res)

def filter_intensity(event=None):
    lvl = intensity_var.get().strip()
    rows = read_rows()
    if not lvl or lvl == "All":
        refresh_table(rows)
        return
    res = [r for r in rows if r[3].lower() == lvl.lower()]
    refresh_table(res)

def manage_exercises():
    sel = tree.selection()
    if not sel:
        messagebox.showwarning("Warning", "Select a workout to manage exercises.")
        return
    idx = int(sel[0])
    rows = read_rows()
    if idx >= len(rows):
        return
    current = rows[idx][10] if len(rows[idx]) > 10 else ""
    top = tk.Toplevel(root)
    top.title("Manage Exercises")
    top.geometry("500x380")
    lb = tk.Listbox(top, bg="#f0f8ff", fg="#333", font=("Segoe UI", 10))
    lb.pack(fill="both", expand=True, padx=10, pady=10)
    items = [x for x in current.split("|") if x] if current else []
    for it in items:
        lb.insert(tk.END, it)
    def add_item():
        ex = simpledialog.askstring("Add Exercise", "Exercise name:", parent=top)
        if ex:
            lb.insert(tk.END, ex.strip())
    def edit_item():
        sel_i = lb.curselection()
        if not sel_i:
            return
        cur = lb.get(sel_i[0])
        ex = simpledialog.askstring("Edit Exercise", "Exercise name:", initialvalue=cur, parent=top)
        if ex is not None:
            lb.delete(sel_i[0])
            lb.insert(sel_i[0], ex.strip())
    def del_item():
        sel_i = lb.curselection()
        if not sel_i:
            return
        lb.delete(sel_i[0])
    def save_items():
        new_list = [lb.get(i) for i in range(lb.size())]
        rows2 = read_rows()
        if idx < len(rows2):
            rows2[idx][10] = "|".join([x for x in new_list if x])
            write_rows(rows2)
            refresh_table()
        top.destroy()
    btns = tk.Frame(top, bg="#d9e6f2")
    btns.pack(pady=5)
    tk.Button(btns, text="Add", width=10, command=add_item, bg="#4CAF50", fg="white").grid(row=0, column=0, padx=5)
    tk.Button(btns, text="Edit", width=10, command=edit_item, bg="#2196F3", fg="white").grid(row=0, column=1, padx=5)
    tk.Button(btns, text="Delete", width=10, command=del_item, bg="#f44336", fg="white").grid(row=0, column=2, padx=5)
    tk.Button(top, text="Save & Close", width=20, command=save_items, bg="#333", fg="white").pack(pady=8)

sort_state = {}
def sort_by(col):
    rows = read_rows()
    i = HEADERS.index(col)
    rev = sort_state.get(col, False)
    def parse(x):
        v = x[i]
        if col in ("Duration", "Calories"):
            try:
                return float(v)
            except:
                return float("inf")
        if col == "Date":
            try:
                return datetime.strptime(v, "%Y-%m-%d")
            except:
                return datetime.min
        return v.lower()
    rows.sort(key=parse, reverse=rev)
    sort_state[col] = not rev
    refresh_table(rows)

init_csv()
root = tk.Tk()
root.title("Fitness Workout Planner")
root.geometry("1300x700")
root.configure(bg="#f2f7fa")

style = ttk.Style(root)
style.theme_use("clam")

style.configure("Treeview",
                background="#f9f9f9",
                foreground="black",
                rowheight=28,
                fieldbackground="#f9f9f9",
                font=("Segoe UI", 10))
style.configure("Treeview.Heading",
                font=("Segoe UI", 10, "bold"),
                background="#4CAF50",
                foreground="white")
style.map("Treeview", background=[("selected", "#90caf9")])

top_frame = tk.LabelFrame(root, text="Workout Details", padx=10, pady=10, bg="#e6f2ff", fg="#333", font=("Segoe UI", 11, "bold"))
top_frame.pack(fill="x", padx=10, pady=8)

fields = {}
grid_cols = 4
for idx, col in enumerate(HEADERS):
    if col == "Date":
        continue
    r = idx // grid_cols
    c = (idx % grid_cols) * 2
    tk.Label(top_frame, text=col + ":", bg="#e6f2ff", fg="#000", font=("Segoe UI", 10)).grid(row=r, column=c, sticky="e", padx=5, pady=6)
    ent = tk.Entry(top_frame, width=28, bg="white", fg="#333", font=("Segoe UI", 10))
    ent.grid(row=r, column=c + 1, padx=5, pady=6)
    fields[col] = ent

date_row = (len(HEADERS) - 1) // grid_cols
date_col = ((len(HEADERS) - 1) % grid_cols) * 2
tk.Label(top_frame, text="Date:", bg="#e6f2ff", fg="#000", font=("Segoe UI", 10)).grid(row=date_row, column=date_col, sticky="e", padx=5, pady=6)
date_entry = tk.Entry(top_frame, width=28, state="readonly", bg="#f0f0f0", fg="#333")
date_entry.grid(row=date_row, column=date_col + 1, padx=5, pady=6)
fields["Date"] = date_entry

btn_frame = tk.Frame(root, bg="#f2f7fa")
btn_frame.pack(pady=6)
tk.Button(btn_frame, text="Add", width=14, command=add_workout, bg="#4CAF50", fg="white").grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Update", width=14, command=update_workout, bg="#2196F3", fg="white").grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Delete", width=14, command=delete_workout, bg="#f44336", fg="white").grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Manage Exercises", width=18, command=manage_exercises, bg="#9c27b0", fg="white").grid(row=0, column=3, padx=5)
tk.Button(btn_frame, text="Clear Fields", width=14, command=clear_inputs, bg="#607d8b", fg="white").grid(row=0, column=4, padx=5)

search_bar = tk.Frame(root, bg="#f2f7fa")
search_bar.pack(fill="x", padx=10, pady=4)
tk.Label(search_bar, text="Search:", bg="#f2f7fa", fg="#000", font=("Segoe UI", 10)).pack(side="left", padx=(0,5))
search_var = tk.StringVar()
search_entry = tk.Entry(search_bar, textvariable=search_var, width=40, bg="white", fg="#333", font=("Segoe UI", 10))
search_entry.pack(side="left", padx=5)
tk.Button(search_bar, text="Go", width=8, command=search_workouts, bg="#4CAF50", fg="white").pack(side="left", padx=5)
tk.Label(search_bar, text="Intensity:", bg="#f2f7fa", fg="#000", font=("Segoe UI", 10)).pack(side="left", padx=(20,5))
intensity_var = tk.StringVar(value="All")
intensity_box = ttk.Combobox(search_bar, textvariable=intensity_var, width=12, values=["All","Low","Medium","High"], state="readonly", font=("Segoe UI", 10))
intensity_box.pack(side="left")
intensity_box.bind("<<ComboboxSelected>>", filter_intensity)
search_var.trace_add("write", lambda *a: search_workouts())

tree_frame = tk.Frame(root, bg="#f2f7fa")
tree_frame.pack(fill="both", expand=True, padx=10, pady=8)
tree = ttk.Treeview(tree_frame, columns=HEADERS, show="headings")
for col in HEADERS:
    tree.heading(col, text=col, command=lambda c=col: sort_by(c))
    tree.column(col, width=140, anchor="center")
tree.pack(side="left", fill="both", expand=True)
scroll_y = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
tree.configure(yscroll=scroll_y.set)
scroll_y.pack(side="right", fill="y")

tree.bind("<<TreeviewSelect>>", on_select)

refresh_table()
root.mainloop()

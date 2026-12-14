import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import json
import os
from datetime import date

# Keep the data and background image beside this Python file.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TASKS_FILE = os.path.join(BASE_DIR, "tasks.json")
BACKGROUND_FILE = os.path.join(BASE_DIR, "background.png")

PINK = "#F4A6C1"
DARK_PINK = "#D95D91"
LIGHT_PINK = "#FFF0F5"
WHITE = "#FFFFFF"
DARK = "#4A3040"
MUTED = "#8A6476"

tasks = []


def load_tasks():
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, "r", encoding="utf-8") as file:
                loaded_tasks = json.load(file)

            if not isinstance(loaded_tasks, list):
                return []

            for task in loaded_tasks:
                task.setdefault("priority", "Medium")
                task.setdefault("due", "Not set")
                task.setdefault("completed", False)
            return loaded_tasks
        except (json.JSONDecodeError, OSError):
            messagebox.showwarning(
                "Tasks could not be loaded",
                "The tasks file could not be read. A new task list will be started."
            )
    return []


def save_tasks():
    with open(TASKS_FILE, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4, ensure_ascii=False)


def update_dashboard():
    total_label.config(text=f"Total: {len(tasks)}")
    completed_count = sum(bool(task["completed"]) for task in tasks)
    completed_label.config(text=f"Completed: {completed_count}")
    pending_label.config(text=f"Pending: {len(tasks) - completed_count}")


def refresh_tasks(*_):
    for widget in task_frame.winfo_children():
        widget.destroy()

    update_dashboard()
    selected_filter = filter_box.get() if "filter_box" in globals() else "All"

    visible_tasks = [
        (index, task) for index, task in enumerate(tasks)
        if selected_filter == "All"
        or (selected_filter == "Completed" and task["completed"])
        or (selected_filter == "Pending" and not task["completed"])
    ]

    if not visible_tasks:
        tk.Label(
            task_frame,
            text="No tasks to show. Add a task above ♡",
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 11),
            padx=15,
            pady=18
        ).pack(fill="x", padx=5, pady=5)

    for index, task in visible_tasks:
        card = tk.Frame(task_frame, bg=WHITE, padx=12, pady=10,
                        highlightthickness=1, highlightbackground="#F6D5E1")
        card.pack(fill="x", pady=5, padx=5)

        status = "✓" if task["completed"] else "○"
        task_colour = "#987F8C" if task["completed"] else DARK
        task_font = ("Arial", 11, "overstrike") if task["completed"] else ("Arial", 11, "bold")

        tk.Label(
            card,
            text=f"{status}  {task['task']}",
            bg=WHITE,
            fg=task_colour,
            font=task_font,
            anchor="w",
            wraplength=560
        ).pack(fill="x")

        details = f"Priority: {task['priority']}   |   Due: {task['due']}"
        priority_colour = {
            "High": "#C94C72",
            "Medium": "#B87936",
            "Low": "#56856A"
        }.get(task["priority"], DARK_PINK)

        tk.Label(
            card,
            text=details,
            bg=WHITE,
            fg=priority_colour,
            font=("Arial", 9)
        ).pack(anchor="w", pady=(4, 2))

        buttons = tk.Frame(card, bg=WHITE)
        buttons.pack(anchor="e", pady=(5, 0))

        tk.Button(
            buttons,
            text="Undo" if task["completed"] else "Complete",
            bg="#F7C6D8",
            fg=DARK,
            relief="flat",
            padx=9,
            command=lambda i=index: complete_task(i)
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="Edit",
            bg="#FCE4EC",
            fg=DARK,
            relief="flat",
            padx=9,
            command=lambda i=index: edit_task(i)
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="Delete",
            bg="#F8D0D8",
            fg="#8B344F",
            relief="flat",
            padx=9,
            command=lambda i=index: delete_task(i)
        ).pack(side="left", padx=3)

    task_frame.update_idletasks()
    canvas.configure(scrollregion=canvas.bbox("all"))


def add_task():
    name = task_entry.get().strip()
    priority = priority_box.get()
    due = due_entry.get().strip()

    if not name:
        messagebox.showwarning("Missing Task", "Enter a task name.")
        task_entry.focus_set()
        return

    if due:
        try:
            date.fromisoformat(due)
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Use YYYY-MM-DD format, e.g. 2026-12-20."
            )
            due_entry.focus_set()
            return

    tasks.append({
        "task": name,
        "priority": priority,
        "due": due if due else "Not set",
        "completed": False
    })

    save_tasks()
    task_entry.delete(0, tk.END)
    due_entry.delete(0, tk.END)
    filter_box.set("All")
    refresh_tasks()
    task_entry.focus_set()


def complete_task(index):
    tasks[index]["completed"] = not tasks[index]["completed"]
    save_tasks()
    refresh_tasks()


def delete_task(index):
    if messagebox.askyesno("Confirm", "Delete this task?"):
        tasks.pop(index)
        save_tasks()
        refresh_tasks()


def edit_task(index):
    task = tasks[index]
    new_name = simpledialog.askstring(
        "Edit Task",
        "Enter the new task name:",
        initialvalue=task["task"],
        parent=root
    )

    if new_name is not None and new_name.strip():
        task["task"] = new_name.strip()
        save_tasks()
        refresh_tasks()


def clear_completed():
    completed_tasks = sum(bool(task["completed"]) for task in tasks)
    if completed_tasks == 0:
        messagebox.showinfo("Nothing to clear", "There are no completed tasks.")
        return

    if messagebox.askyesno(
        "Clear completed tasks",
        f"Delete all {completed_tasks} completed task(s)?"
    ):
        tasks[:] = [task for task in tasks if not task["completed"]]
        save_tasks()
        refresh_tasks()


# MAIN WINDOW
root = tk.Tk()
root.title("My To-Do List App")
root.geometry("820x760")
root.minsize(650, 600)
root.configure(bg=LIGHT_PINK)

# Floral image fills the window. The image is resized when the window changes size.
background_label = tk.Label(root, bg=LIGHT_PINK, bd=0)
background_label.place(x=0, y=0, relwidth=1, relheight=1)
background_original = None
background_photo = None

if os.path.exists(BACKGROUND_FILE):
    try:
        background_original = Image.open(BACKGROUND_FILE).convert("RGB")
    except Exception as error:
        messagebox.showwarning(
            "Background image",
            f"The background image could not be opened:\n{error}\n\n"
            "The app will use a plain pink background instead."
        )
else:
    messagebox.showwarning(
        "Background image not found",
        "Please keep background.png in the same folder as main.py."
    )


def resize_background(event=None):
    global background_photo
    if background_original is None:
        return
    width = max(root.winfo_width(), 1)
    height = max(root.winfo_height(), 1)
    resized = background_original.resize((width, height), Image.Resampling.LANCZOS)
    background_photo = ImageTk.PhotoImage(resized)
    background_label.configure(image=background_photo)


root.bind("<Configure>", resize_background)

# Main content sits above the floral image.
content = tk.Frame(root, bg="#FFF7FA", padx=18, pady=14)
content.place(relx=0.5, rely=0.5, relwidth=0.91, relheight=0.94, anchor="center")

# HEADER
header = tk.Frame(content, bg=DARK_PINK, pady=15)
header.pack(fill="x")

tk.Label(
    header,
    text="MY TO-DO LIST ♡",
    font=("Arial", 23, "bold"),
    bg=DARK_PINK,
    fg=WHITE
).pack()

tk.Label(
    header,
    text="Organise your day, one task at a time",
    font=("Arial", 10),
    bg=DARK_PINK,
    fg=WHITE
).pack(pady=(3, 0))

# DASHBOARD
dashboard = tk.Frame(content, bg="#FFF7FA", pady=12)
dashboard.pack(fill="x")

total_label = tk.Label(dashboard, text="Total: 0", bg="#FFF7FA",
                       fg=DARK, font=("Arial", 10, "bold"))
total_label.pack(side="left", expand=True)

completed_label = tk.Label(dashboard, text="Completed: 0", bg="#FFF7FA",
                           fg=DARK, font=("Arial", 10, "bold"))
completed_label.pack(side="left", expand=True)

pending_label = tk.Label(dashboard, text="Pending: 0", bg="#FFF7FA",
                         fg=DARK, font=("Arial", 10, "bold"))
pending_label.pack(side="left", expand=True)

# INPUT SECTION
input_frame = tk.Frame(content, bg=WHITE, padx=14, pady=12,
                       highlightthickness=1, highlightbackground="#F6D5E1")
input_frame.pack(fill="x", pady=(0, 10))
input_frame.columnconfigure(1, weight=1)

tk.Label(input_frame, text="Task:", bg=WHITE, fg=DARK,
         font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", pady=4)

task_entry = tk.Entry(input_frame, font=("Arial", 10), relief="solid", bd=1)
task_entry.grid(row=0, column=1, sticky="ew", padx=8, pady=4)

tk.Label(input_frame, text="Priority:", bg=WHITE, fg=DARK,
         font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="w", pady=4)

priority_box = ttk.Combobox(
    input_frame,
    values=["High", "Medium", "Low"],
    state="readonly",
    width=25
)
priority_box.set("Medium")
priority_box.grid(row=1, column=1, sticky="w", padx=8, pady=4)

tk.Label(input_frame, text="Due Date:", bg=WHITE, fg=DARK,
         font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="w", pady=4)

due_entry = tk.Entry(input_frame, font=("Arial", 10), relief="solid", bd=1)
due_entry.grid(row=2, column=1, sticky="ew", padx=8, pady=4)

tk.Label(input_frame, text="(YYYY-MM-DD)", bg=WHITE, fg=MUTED,
         font=("Arial", 8)).grid(row=2, column=2, sticky="w", padx=(0, 5))

tk.Button(
    input_frame,
    text="+ Add Task",
    bg=DARK_PINK,
    fg=WHITE,
    activebackground="#C84D80",
    activeforeground=WHITE,
    relief="flat",
    font=("Arial", 10, "bold"),
    padx=15,
    pady=6,
    command=add_task
).grid(row=3, column=1, pady=(9, 2), sticky="e")

# TASK LIST HEADING AND FILTERS
list_toolbar = tk.Frame(content, bg="#FFF7FA")
list_toolbar.pack(fill="x", pady=(2, 5))

tk.Label(
    list_toolbar,
    text="YOUR TASKS ♡",
    bg="#FFF7FA",
    fg=DARK,
    font=("Arial", 13, "bold")
).pack(side="left")

filter_box = ttk.Combobox(
    list_toolbar,
    values=["All", "Pending", "Completed"],
    state="readonly",
    width=11
)
filter_box.set("All")
filter_box.pack(side="right", padx=(5, 0))
filter_box.bind("<<ComboboxSelected>>", refresh_tasks)

tk.Button(
    list_toolbar,
    text="Clear Completed",
    bg="#F8DCE7",
    fg=DARK,
    relief="flat",
    command=clear_completed
).pack(side="right")

# SCROLLABLE TASK LIST
list_container = tk.Frame(content, bg="#FFF7FA")
list_container.pack(fill="both", expand=True)

canvas = tk.Canvas(list_container, bg="#FFF7FA", highlightthickness=0, bd=0)
scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview)
task_frame = tk.Frame(canvas, bg="#FFF7FA")

task_window = canvas.create_window((0, 0), window=task_frame, anchor="nw")


def update_scroll_region(event=None):
    canvas.configure(scrollregion=canvas.bbox("all"))


def resize_task_frame(event):
    canvas.itemconfigure(task_window, width=event.width)


task_frame.bind("<Configure>", update_scroll_region)
canvas.bind("<Configure>", resize_task_frame)
canvas.configure(yscrollcommand=scrollbar.set)

canvas.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


canvas.bind_all("<MouseWheel>", on_mousewheel)

# START APPLICATION
tasks = load_tasks()
refresh_tasks()
root.after(100, resize_background)
root.mainloop()

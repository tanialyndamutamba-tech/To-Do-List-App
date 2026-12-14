import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os
from datetime import date

TASKS_FILE = "tasks.json"

PINK = "#F4A6C1"
DARK_PINK = "#D95D91"
LIGHT_PINK = "#FFF0F5"
WHITE = "#FFFFFF"
DARK = "#4A3040"


def load_tasks():
    if os.path.exists(TASKS_FILE):
        try:
            with open(TASKS_FILE, "r") as file:
                loaded_tasks = json.load(file)

            for task in loaded_tasks:
                task.setdefault("priority", "Medium")
                task.setdefault("due", "Not set")
                task.setdefault("completed", False)

            return loaded_tasks

        except json.JSONDecodeError:
            return []

    return []


def save_tasks():
    with open(TASKS_FILE, "w") as file:
        json.dump(tasks, file, indent=4)


tasks = load_tasks()


def refresh_tasks():
    for widget in task_frame.winfo_children():
        widget.destroy()

    total_label.config(text=f"Total Tasks: {len(tasks)}")

    completed_label.config(
        text=f"Completed: {sum(t['completed'] for t in tasks)}"
    )

    for index, task in enumerate(tasks):
        card = tk.Frame(
            task_frame,
            bg=WHITE,
            padx=12,
            pady=10
        )
        card.pack(fill="x", pady=5, padx=5)

        status = "✓" if task["completed"] else "○"

        tk.Label(
            card,
            text=f"{status}  {task['task']}",
            bg=WHITE,
            fg=DARK,
            font=("Arial", 11),
            anchor="w"
        ).pack(fill="x")

        details = (
            f"Priority: {task['priority']} | "
            f"Due: {task['due']}"
        )

        tk.Label(
            card,
            text=details,
            bg=WHITE,
            fg=DARK_PINK,
            font=("Arial", 9)
        ).pack(anchor="w")

        buttons = tk.Frame(card, bg=WHITE)
        buttons.pack(anchor="e")

        tk.Button(
            buttons,
            text="Complete",
            bg=PINK,
            command=lambda i=index: complete_task(i)
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="Edit",
            bg="#FADADD",
            command=lambda i=index: edit_task(i)
        ).pack(side="left", padx=3)

        tk.Button(
            buttons,
            text="Delete",
            bg="#FFB6C1",
            command=lambda i=index: delete_task(i)
        ).pack(side="left", padx=3)


def add_task():
    name = task_entry.get().strip()
    priority = priority_box.get()
    due = due_entry.get().strip()

    if not name:
        messagebox.showwarning(
            "Missing Task",
            "Enter a task name."
        )
        return

    if due:
        try:
            date.fromisoformat(due)
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Use YYYY-MM-DD format, e.g. 2026-12-20."
            )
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

    refresh_tasks()


def complete_task(index):
    tasks[index]["completed"] = not tasks[index]["completed"]

    save_tasks()
    refresh_tasks()


def delete_task(index):
    if messagebox.askyesno(
        "Confirm",
        "Delete this task?"
    ):
        tasks.pop(index)
        save_tasks()
        refresh_tasks()


def edit_task(index):
    task = tasks[index]

    new_name = simpledialog.askstring(
        "Edit Task",
        "Enter the new task name:",
        initialvalue=task["task"]
    )

    if new_name and new_name.strip():
        task["task"] = new_name.strip()

        save_tasks()
        refresh_tasks()


# MAIN WINDOW

root = tk.Tk()
root.title("My To-Do List App")
root.geometry("750x650")
root.configure(bg=LIGHT_PINK)


# HEADER

header = tk.Frame(
    root,
    bg=DARK_PINK,
    pady=20
)
header.pack(fill="x")

tk.Label(
    header,
    text="MY TO-DO LIST",
    font=("Arial", 24, "bold"),
    bg=DARK_PINK,
    fg=WHITE
).pack()

tk.Label(
    header,
    text="Organise your day, one task at a time ♡",
    font=("Arial", 11),
    bg=DARK_PINK,
    fg=WHITE
).pack()


# DASHBOARD

dashboard = tk.Frame(
    root,
    bg=LIGHT_PINK,
    pady=15
)
dashboard.pack()

total_label = tk.Label(
    dashboard,
    text="Total Tasks: 0",
    bg=LIGHT_PINK,
    fg=DARK,
    font=("Arial", 11, "bold")
)
total_label.pack(side="left", padx=20)

completed_label = tk.Label(
    dashboard,
    text="Completed: 0",
    bg=LIGHT_PINK,
    fg=DARK,
    font=("Arial", 11, "bold")
)
completed_label.pack(side="left", padx=20)


# INPUT SECTION

input_frame = tk.Frame(
    root,
    bg=WHITE,
    padx=15,
    pady=15
)
input_frame.pack(fill="x", padx=20, pady=10)

tk.Label(
    input_frame,
    text="Task:",
    bg=WHITE
).grid(row=0, column=0, sticky="w")

task_entry = tk.Entry(
    input_frame,
    width=35
)
task_entry.grid(row=0, column=1, padx=5, pady=5)

tk.Label(
    input_frame,
    text="Priority:",
    bg=WHITE
).grid(row=1, column=0, sticky="w")

priority_box = ttk.Combobox(
    input_frame,
    values=["High", "Medium", "Low"],
    state="readonly",
    width=32
)

priority_box.set("Medium")
priority_box.grid(row=1, column=1, padx=5, pady=5)

tk.Label(
    input_frame,
    text="Due Date:",
    bg=WHITE
).grid(row=2, column=0, sticky="w")

due_entry = tk.Entry(
    input_frame,
    width=35
)
due_entry.grid(row=2, column=1, padx=5, pady=5)

tk.Button(
    input_frame,
    text="+ Add Task",
    bg=DARK_PINK,
    fg=WHITE,
    command=add_task
).grid(row=3, column=1, pady=10, sticky="e")


# TASK LIST

tk.Label(
    root,
    text="YOUR TASKS",
    bg=LIGHT_PINK,
    fg=DARK,
    font=("Arial", 14, "bold")
).pack(pady=5)

canvas = tk.Canvas(
    root,
    bg=LIGHT_PINK,
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    root,
    orient="vertical",
    command=canvas.yview
)

task_frame = tk.Frame(
    canvas,
    bg=LIGHT_PINK
)

task_frame.bind(
    "<Configure>",
    lambda event: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

canvas.create_window(
    (0, 0),
    window=task_frame,
    anchor="nw"
)

canvas.configure(
    yscrollcommand=scrollbar.set
)

canvas.pack(
    side="left",
    fill="both",
    expand=True,
    padx=15
)

scrollbar.pack(
    side="right",
    fill="y"
)


# START APPLICATION

refresh_tasks()

root.mainloop()
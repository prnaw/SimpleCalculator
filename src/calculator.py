import tkinter as tk
import os
import sys
from tkinter import messagebox

APP_NAME = "Simple Calculator"
APP_VERSION = "2.1.0"

# ---------- Theme ----------
BG = "#121212"
PANEL = "#1E1E1E"

ENTRY_BG = "#FFFFFF"   # white display background
ENTRY_FG = "#000000"   # black text

BTN_BG = "#2A2A2A"
BTN_FG = "#EDEDED"
BTN_ACTIVE_BG = "#3A3A3A"

ACCENT_BG = "#3B82F6"
ACCENT_ACTIVE_BG = "#2563EB"

DANGER_BG = "#EF4444"
DANGER_ACTIVE_BG = "#DC2626"

FONT_UI = ("Segoe UI", 12)
FONT_ENTRY = ("Segoe UI", 22)
FONT_BTN = ("Segoe UI", 14)

def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


root = tk.Tk()
root.title(f"{APP_NAME} v{APP_VERSION}")
root.geometry("620x520")
root.minsize(620, 520)
root.configure(bg=BG)

try:
    root.iconbitmap(resource_path(os.path.join("assets", "calculator.ico")))
except Exception:
    pass


# ---------- Menu ----------
def show_about():
    messagebox.showinfo(
        "About",
        f"{APP_NAME} v{APP_VERSION}\n\nBuilt with Python + Tkinter\nKeyboard: Enter=Equals, Esc=Clear",
    )


menubar = tk.Menu(root)
appmenu = tk.Menu(menubar, tearoff=0)
appmenu.add_command(label="About", command=show_about)
appmenu.add_separator()
appmenu.add_command(label="Exit", command=root.quit)
menubar.add_cascade(label="App", menu=appmenu)
root.config(menu=menubar)


# ---------- Main layout ----------
main = tk.Frame(root, bg=BG)
main.pack(fill="both", expand=True, padx=14, pady=14)

left_panel = tk.Frame(main, bg=BG)
left_panel.pack(side="left", fill="both", expand=True)

right_panel = tk.Frame(main, bg=PANEL, width=220)
right_panel.pack(side="right", fill="y", padx=(14, 0))
right_panel.pack_propagate(False)


# ---------- Display ----------
entry_var = tk.StringVar(value="")

entry = tk.Entry(
    left_panel,
    textvariable=entry_var,
    font=FONT_ENTRY,
    justify="right",
    bd=0,
    relief="flat",
    bg=ENTRY_BG,
    fg=ENTRY_FG,
    insertbackground=ENTRY_FG,
    insertwidth=3,
    insertofftime=300,
    insertontime=600,
)

ALLOWED_CHARS = set("0123456789.+-*/()")

def validate_entry(new_value: str) -> bool:
    return all(ch in ALLOWED_CHARS for ch in new_value)

vcmd = (root.register(validate_entry), "%P")
entry.configure(validate="key", validatecommand=vcmd)

#entry.configure(state="readonly")
entry.pack(fill="x", pady=(0, 10), ipady=14)

# ---------- Entry helpers ----------
def set_entry(text: str):
    entry_var.set(text)

def get_entry() -> str:
    return entry_var.get()

def insert_at_cursor(text: str):
    # insert at current caret position
    idx = entry.index(tk.INSERT)
    cur = get_entry()
    set_entry(cur[:idx] + text + cur[idx:])
    entry.icursor(idx + len(text))

def backspace():
    idx = entry.index(tk.INSERT)
    cur = get_entry()
    if idx > 0:
        set_entry(cur[:idx-1] + cur[idx:])
        entry.icursor(idx - 1)

# ---------- History ----------
history = []
def add_to_history(expression: str, result_text: str):
    history.append(f"{expression} = {result_text}")
    history_listbox.insert(tk.END, history[-1])
    history_listbox.yview_moveto(1)

def clear_history():
    history.clear()
    history_listbox.delete(0, tk.END)


history_title = tk.Label(
    right_panel,
    text="History",
    font=("Segoe UI", 12, "bold"),
    bg=PANEL,
    fg="#FFFFFF",
    anchor="w"
)
history_title.pack(fill="x", padx=12, pady=(12, 8))


history_listbox = tk.Listbox(
    right_panel,
    font=("Segoe UI", 10),
    bg="#181818",
    fg="#FFFFFF",
    selectbackground="#2F2F2F",
    selectforeground="#FFFFFF",
    bd=0,
    relief="flat",
    highlightthickness=0
)
history_listbox.pack(fill="both", expand=True, padx=12, pady=(0, 10))


history_clear_btn = tk.Button(
    right_panel,
    text="Clear History",
    font=("Segoe UI", 11),
    bg=DANGER_BG,
    fg="#FFFFFF",
    activebackground=DANGER_ACTIVE_BG,
    activeforeground="#FFFFFF",
    bd=0,
    relief="flat",
    command=clear_history,
    cursor="hand2"
)
history_clear_btn.pack(fill="x", padx=12, pady=(0, 12), ipady=6)


# ---------- Calculator logic (safe) ----------
def safe_eval(expr: str) -> float:
    allowed = set("0123456789+-*/(). ")
    if any(ch not in allowed for ch in expr):
        raise ValueError("Invalid character")

    tokens = []
    num = ""
    for ch in expr:
        if ch.isdigit() or ch == ".":
            num += ch
        else:
            if num:
                tokens.append(num)
                num = ""
            if ch.strip():
                tokens.append(ch)
    if num:
        tokens.append(num)

    prec = {"+": 1, "-": 1, "*": 2, "/": 2}
    output = []
    ops = []

    def is_number(s: str) -> bool:
        try:
            float(s)
            return True
        except:
            return False

    processed = []
    for i, t in enumerate(tokens):
        if t == "-" and (i == 0 or tokens[i - 1] in ("+", "-", "*", "/", "(")):
            processed.append("0")
            processed.append("-")
        else:
            processed.append(t)
    tokens = processed

    for t in tokens:
        if is_number(t):
            output.append(t)
        elif t in prec:
            while ops and ops[-1] in prec and prec[ops[-1]] >= prec[t]:
                output.append(ops.pop())
            ops.append(t)
        elif t == "(":
            ops.append(t)
        elif t == ")":
            while ops and ops[-1] != "(":
                output.append(ops.pop())
            if not ops or ops[-1] != "(":
                raise ValueError("Mismatched parentheses")
            ops.pop()
        else:
            raise ValueError("Bad token")

    while ops:
        if ops[-1] in ("(", ")"):
            raise ValueError("Mismatched parentheses")
        output.append(ops.pop())

    stack = []
    for t in output:
        if is_number(t):
            stack.append(float(t))
        else:
            if len(stack) < 2:
                raise ValueError("Bad expression")
            b = stack.pop()
            a = stack.pop()
            if t == "+":
                stack.append(a + b)
            elif t == "-":
                stack.append(a - b)
            elif t == "*":
                stack.append(a * b)
            elif t == "/":
                stack.append(a / b)
            else:
                raise ValueError("Bad operator")

    if len(stack) != 1:
        raise ValueError("Bad expression")

    return stack[0]


def calculate():
    try:
        expr = get_entry()
        if not expr.strip():
            return

        result = safe_eval(expr)

        if abs(result - round(result)) < 1e-12:
            result_text = str(int(round(result)))
        else:
            result_text = str(result)

        set_entry(result_text)
        add_to_history(expr, result_text)

    except:
        set_entry("Error")

def clear():
    set_entry("")


def click(value):
    insert_at_cursor(str(value))


# ---------- Keyboard ----------
def on_key(event):
    key = event.keysym
    char = event.char

    if char in "0123456789.+-*/()":
        insert_at_cursor(char)
        return "break"

    if key in ("Return", "KP_Enter"):
        calculate()
        return "break"

    if key == "BackSpace":
        backspace()
        return "break"

    if key == "Escape":
        clear()
        return "break"

    return "break"

def on_enter(_event=None):
    calculate()
    return "break"

def on_escape(_event=None):
    clear()
    return "break"

root.bind("<Return>", on_enter)
root.bind("<KP_Enter>", on_enter)
root.bind("<Escape>", on_escape)
#root.bind("<Key>", on_key)


# ---------- Buttons (modern grid) ----------

grid = tk.Frame(left_panel, bg=BG)
grid.pack(fill="both", expand=True)


# 5 rows x 4 columns, with "=" as a full-width bottom button
layout = [
    ["(", ")", "C", "/"],
    ["7", "8", "9", "*"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["0", ".", "⌫", "="],
]

def make_btn(text: str):
    is_equal = (text == "=")
    is_clear = (text == "C")
    is_back = (text == "⌫")

    bg = BTN_BG
    abg = BTN_ACTIVE_BG

    if is_equal:
        bg = ACCENT_BG
        abg = ACCENT_ACTIVE_BG
    elif is_clear:
        bg = DANGER_BG
        abg = DANGER_ACTIVE_BG

    def on_press():
        if is_equal:
            calculate()
        elif is_clear:
            clear()
        elif is_back:
            backspace()
        else:
            click(text)

    return tk.Button(
        grid,
        text=text,
        font=FONT_BTN,
        bg=bg,
        fg=BTN_FG,
        activebackground=abg,
        activeforeground=BTN_FG,
        bd=0,
        relief="flat",
        command=on_press,
        cursor="hand2",
    )

for r, row in enumerate(layout):
    grid.rowconfigure(r, weight=1)
    for c, label in enumerate(row):
        grid.columnconfigure(c, weight=1)
        b = make_btn(label)
        b.grid(row=r, column=c, sticky="nsew", padx=6, pady=6, ipadx=6, ipady=10)

root.mainloop()
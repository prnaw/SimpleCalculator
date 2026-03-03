import tkinter as tk
import os
import sys
from tkinter import messagebox

root = tk.Tk()
root.title("Simple Calculator")
root.geometry("300x400")


APP_NAME = "Simple Calculator"
APP_VERSION = "1.0.0"
root.title(f"{APP_NAME} v{APP_VERSION}")

def show_about():
    messagebox.showinfo(
        "About",
        f"{APP_NAME} v{APP_VERSION}\n\nBuilt with Python + Tkinter\nKeyboard: Enter=Equals, Esc=Clear"
    )

menubar = tk.Menu(root)

appmenu = tk.Menu(menubar, tearoff=0)
appmenu.add_command(label="About", command=show_about)
appmenu.add_separator()
appmenu.add_command(label="Exit", command=root.quit)

menubar.add_cascade(label="App", menu=appmenu)
root.config(menu=menubar)

# Fix icon path for both dev and PyInstaller
def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)

try:
    root.iconbitmap(resource_path(os.path.join("assets", "calculator.ico")))
except Exception:
    pass

entry = tk.Entry(root, font=("Arial", 20), borderwidth=5, relief="ridge", state="readonly")
entry.pack(fill="both", ipadx=8, ipady=15, padx=10, pady=10)

# ---- Entry helpers ----
def set_entry(text: str):
    entry.config(state="normal")
    entry.delete(0, tk.END)
    entry.insert(0, text)
    entry.config(state="readonly")

def get_entry() -> str:
    return entry.get()

def append_to_entry(text: str):
    current = get_entry()
    set_entry(current + text)

def backspace():
    current = get_entry()
    if current:
        set_entry(current[:-1])

# ---- Calculator functions ----
def click(value):
    append_to_entry(str(value))

def clear():
    set_entry("")

def safe_eval(expr: str) -> float:
    # Allow only digits, operators, parentheses, decimal points, and spaces
    allowed = set("0123456789+-*/(). ")
    if any(ch not in allowed for ch in expr):
        raise ValueError("Invalid character")

    # Tokenize
    tokens = []
    num = ""
    for ch in expr:
        if ch.isdigit() or ch == ".":
            num += ch
        else:
            if num:
                tokens.append(num)
                num = ""
            if ch.strip():  # operator or parenthesis
                tokens.append(ch)
    if num:
        tokens.append(num)

    # Shunting-yard to convert to RPN
    prec = {"+": 1, "-": 1, "*": 2, "/": 2}
    output = []
    ops = []

    def is_number(s: str) -> bool:
        try:
            float(s)
            return True
        except:
            return False

    # Handle unary minus (e.g., -3, 5*-2, (-4))
    processed = []
    for i, t in enumerate(tokens):
        if t == "-" and (i == 0 or tokens[i-1] in ("+", "-", "*", "/", "(")):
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

    # Evaluate RPN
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

        # show clean integer when result is basically an int
        if abs(result - round(result)) < 1e-12:
            set_entry(str(int(round(result))))
        else:
            set_entry(str(result))
    except:
        set_entry("Error")



# ---- Keyboard support ----
def on_key(event):
    key = event.keysym
    char = event.char

    if char in "0123456789.+-*/()":
        append_to_entry(char)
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

# ---- Buttons ----
buttons = [
    '(' ,')','C','/',
    '7','8','9','*',
    '4','5','6','-',
    '1','2','3','+',
    '0','.'
]

frame = tk.Frame(root)
frame.pack()

row = 0
col = 0

for button in buttons:
    if button == "C":
        cmd = clear
    else:
        cmd = lambda b=button: click(b)

    tk.Button(frame, text=button, font=("Arial", 18),
              width=5, height=2,
              command=cmd).grid(row=row, column=col)

    col += 1
    if col > 3:
        col = 0
        row += 1

tk.Button(root, text="=", font=("Arial", 18),
          command=calculate).pack(fill="both", padx=10, pady=(0,10))

root.bind("<Key>", on_key)

root.mainloop()
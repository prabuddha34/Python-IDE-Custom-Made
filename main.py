from tkinter import *
from tkinter.filedialog import asksaveasfilename, askopenfilename
import subprocess
import sys
import os

compiler = Tk()
compiler.title("Prabuddha IDE - Untitled")
compiler.geometry("1000x700")
compiler.config(bg="#1e1e1e")

file_path = ""
AUTO_SAVE_TIME = 5000

keywords = [
    "False", "None", "True", "and", "as", "assert", "async", "await",
    "break", "class", "continue", "def", "del", "elif", "else",
    "except", "finally", "for", "from", "global", "if", "import",
    "in", "is", "lambda", "nonlocal", "not", "or", "pass",
    "raise", "return", "try", "while", "with", "yield"
]


def set_file_path(path):
    global file_path
    file_path = path
    compiler.title(f"Prabuddha IDE - {os.path.basename(path)}")


def update_line_numbers(event=None):
    line_numbers.config(state=NORMAL)
    line_numbers.delete("1.0", END)

    lines = editor.get("1.0", END).count("\n")
    for i in range(1, lines + 1):
        line_numbers.insert(END, str(i) + "\n")

    line_numbers.config(state=DISABLED)


def open_file():
    path = askopenfilename(filetypes=[("Python Files", "*.py")])

    if path == "":
        return

    with open(path, "r") as file:
        code = file.read()
        editor.delete("1.0", END)
        editor.insert("1.0", code)

    set_file_path(path)
    on_key_release()


def save_as():
    global file_path

    if file_path == "":
        path = asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python Files", "*.py")]
        )

        if path == "":
            return
    else:
        path = file_path

    with open(path, "w") as file:
        code = editor.get("1.0", END)
        file.write(code)

    set_file_path(path)
    status.config(text="Saved")


def auto_save():
    if file_path != "":
        with open(file_path, "w") as file:
            code = editor.get("1.0", END)
            file.write(code)

        status.config(text="Auto Saved")

    compiler.after(AUTO_SAVE_TIME, auto_save)


def run():
    if file_path == "":
        save_as()

    if file_path == "":
        return

    save_as()

    code_output.delete("1.0", END)
    status.config(text="Running...")

    command = f'"{sys.executable}" "{file_path}"'

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=True,
        text=True
    )

    output, error = process.communicate()

    if output:
        code_output.insert(END, output)

    if error:
        code_output.insert(END, error)

    status.config(text="Finished")


def new_file():
    global file_path
    file_path = ""
    editor.delete("1.0", END)
    code_output.delete("1.0", END)
    compiler.title("Prabuddha IDE - Untitled")
    on_key_release()


def exit_app():
    compiler.destroy()


def auto_indent(event):
    line = editor.get("insert linestart", "insert lineend")
    spaces = ""

    for ch in line:
        if ch == " ":
            spaces += " "
        else:
            break

    if line.strip().endswith(":"):
        spaces += "    "

    editor.insert(INSERT, "\n" + spaces)
    return "break"


def auto_close(event):
    pairs = {
        "(": ")",
        "[": "]",
        "{": "}",
        '"': '"',
        "'": "'"
    }

    ch = event.char

    if ch in pairs:
        editor.insert(INSERT, ch + pairs[ch])
        editor.mark_set(INSERT, "insert-1c")
        return "break"


def highlight_current_line(event=None):
    editor.tag_remove("current_line", "1.0", END)
    editor.tag_add("current_line", "insert linestart", "insert lineend+1c")
    editor.tag_config("current_line", background="#2a2a2a")


def highlight_python(event=None):
    editor.tag_remove("keyword", "1.0", END)

    for word in keywords:
        start = "1.0"

        while True:
            start = editor.search(r"\m" + word + r"\M", start, END, regexp=True)

            if not start:
                break

            end = start + f"+{len(word)}c"
            editor.tag_add("keyword", start, end)
            start = end

    editor.tag_config("keyword", foreground="#569cd6")


def toggle_comment(event=None):
    try:
        start = editor.index("sel.first")
        end = editor.index("sel.last")
    except:
        start = editor.index("insert linestart")
        end = editor.index("insert lineend")

    start_line = int(start.split(".")[0])
    end_line = int(end.split(".")[0])

    for line in range(start_line, end_line + 1):
        text = editor.get(f"{line}.0", f"{line}.end")

        if text.strip().startswith("#"):
            pos = text.find("#")
            editor.delete(f"{line}.{pos}")
        else:
            editor.insert(f"{line}.0", "#")

    return "break"


def on_key_release(event=None):
    update_line_numbers()
    highlight_current_line()
    highlight_python()


# Menu
menu_bar = Menu(compiler)

file_menu = Menu(menu_bar, tearoff=0)
file_menu.add_command(label="New", command=new_file, accelerator="Ctrl+N")
file_menu.add_command(label="Open", command=open_file, accelerator="Ctrl+O")
file_menu.add_command(label="Save", command=save_as, accelerator="Ctrl+S")
file_menu.add_separator()
file_menu.add_command(label="Exit", command=exit_app)
menu_bar.add_cascade(label="File", menu=file_menu)

run_menu = Menu(menu_bar, tearoff=0)
run_menu.add_command(label="Run", command=run, accelerator="F5")
menu_bar.add_cascade(label="Run", menu=run_menu)

compiler.config(menu=menu_bar)


# Toolbar
toolbar = Frame(compiler, bg="#252526", height=35)
toolbar.pack(fill=X)

Button(toolbar, text="New", command=new_file, bg="#333333", fg="white").pack(side=LEFT, padx=4, pady=4)
Button(toolbar, text="Open", command=open_file, bg="#333333", fg="white").pack(side=LEFT, padx=4)
Button(toolbar, text="Save", command=save_as, bg="#333333", fg="white").pack(side=LEFT, padx=4)
Button(toolbar, text="Run ▶", command=run, bg="#007acc", fg="white").pack(side=LEFT, padx=4)


# Editor area
main_frame = Frame(compiler)
main_frame.pack(fill=BOTH, expand=True)

line_numbers = Text(
    main_frame,
    width=4,
    bg="#252526",
    fg="#858585",
    insertbackground="white",
    state=DISABLED
)
line_numbers.pack(side=LEFT, fill=Y)

editor = Text(
    main_frame,
    bg="#1e1e1e",
    fg="#d4d4d4",
    insertbackground="white",
    font=("Consolas", 13),
    undo=True,
    wrap=NONE
)
editor.pack(side=LEFT, fill=BOTH, expand=True)

scrollbar = Scrollbar(main_frame, command=editor.yview)
scrollbar.pack(side=RIGHT, fill=Y)
editor.config(yscrollcommand=scrollbar.set)


# Output
output_label = Label(
    compiler,
    text="Output",
    bg="#252526",
    fg="white",
    anchor="w"
)
output_label.pack(fill=X)

code_output = Text(
    compiler,
    height=10,
    bg="#111111",
    fg="#00ff66",
    insertbackground="white",
    font=("Consolas", 12)
)
code_output.pack(fill=X)


# Status bar
status = Label(
    compiler,
    text="Ready",
    bg="#007acc",
    fg="white",
    anchor="w"
)
status.pack(fill=X)


# Shortcuts
compiler.bind("<Control-o>", lambda event: open_file())
compiler.bind("<Control-s>", lambda event: save_as())
compiler.bind("<Control-n>", lambda event: new_file())
compiler.bind("<F5>", lambda event: run())

editor.bind("<KeyRelease>", on_key_release)
editor.bind("<Return>", auto_indent)
editor.bind("<KeyPress>", auto_close)
editor.bind("<ButtonRelease-1>", highlight_current_line)

compiler.bind("<Control-slash>", toggle_comment)
compiler.bind("<Control-/>", toggle_comment)

update_line_numbers()
highlight_current_line()
highlight_python()
auto_save()

compiler.mainloop()

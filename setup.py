"""Optional graphical installer for the compiled local desktop build."""
from pathlib import Path
import os
import sys
import threading
from queue import Queue
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from install import install


def main():
    win = os.name == "nt"
    dist = "win_64/onlyoffice/DesktopEditors" if win else "linux_64/onlyoffice/desktopeditors"
    home = Path(sys.executable if getattr(sys, 'frozen', False) else __file__).resolve().parent
    payload = home / "editor"
    if not payload.is_dir():
        payload = home / "src/build_tools/out" / dist
    app = tk.Tk()
    app.title("Office Local · Установка")
    frame = ttk.Frame(app, padding=22)
    frame.grid(sticky="nsew")
    app.columnconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)
    src = tk.StringVar(value=str(payload))
    dst = tk.StringVar(value=str((Path(os.environ["LOCALAPPDATA"]) / "Programs" if win else Path.home() / "Apps") / "OfficeLocal"))
    templates = tk.BooleanVar(value=False)
    status = tk.StringVar()
    results = Queue()

    def choose(var, target):
        selected = filedialog.askdirectory(parent=app, mustexist=True)
        if selected:
            var.set(str(Path(selected) / "OfficeLocal") if target else selected)

    ttk.Label(frame, text="ONLYOFFICE · Office Local", font=("Arial", 17, "bold")).grid(
        row=0, columnspan=2, sticky="w", pady=(0, 14))
    for row, title, variable in [(1, "Папка собранного редактора / Compiled editor", src),
                                 (3, "Новая папка установки / New installation folder", dst)]:
        ttk.Label(frame, text=title).grid(row=row, columnspan=2, sticky="w")
        ttk.Entry(frame, textvariable=variable, width=62).grid(row=row+1, sticky="ew", pady=(4, 14))
        ttk.Button(frame, text="…", width=4, command=lambda v=variable: choose(v, v is dst)).grid(
            row=row+1, column=1, padx=(8, 0), pady=(4, 14))
    ttk.Checkbutton(frame, text="Онлайн-шаблоны / Online templates", variable=templates).grid(
        row=5, columnspan=2, sticky="w")
    ttk.Label(frame, text="Каталог откроется в браузере только по нажатию кнопки.\n"
                          "The catalog opens in your browser only when clicked.").grid(
        row=6, columnspan=2, sticky="w", pady=(4, 15))
    ttk.Label(frame, textvariable=status, wraplength=430).grid(row=7, sticky="w")

    def run(a, b, enabled):
        try:
            results.put(install(a, b, enabled))
        except Exception as exc:
            results.put(exc)

    def finish():
        if results.empty():
            app.after(150, finish)
            return
        result = results.get()
        button.state(["!disabled"])
        app.protocol("WM_DELETE_WINDOW", app.destroy)
        status.set("")
        if isinstance(result, Exception):
            messagebox.showerror("Ошибка / Error", str(result), parent=app)
        else:
            messagebox.showinfo("Готово / Installed", "Запуск / Launch\n" + str(result), parent=app)

    def start():
        if not src.get().strip() or not dst.get().strip():
            return
        button.state(["disabled"])
        app.protocol("WM_DELETE_WINDOW", lambda: None)
        status.set("Копирование файлов… / Copying files…")
        threading.Thread(target=run, args=(Path(src.get()), Path(dst.get()), templates.get())).start()
        app.after(150, finish)

    button = ttk.Button(frame, text="Установить / Install", command=start)
    button.grid(row=8, columnspan=2, sticky="e", pady=(10, 0))
    app.mainloop()


if __name__ == "__main__":
    main()

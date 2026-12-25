import os
import shutil
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import webbrowser

APP_TITLE = "AI-OS Preview"
QEMU_DOWNLOAD = "https://www.qemu.org/download/"

def find_qemu():
    found = shutil.which("qemu-system-x86_64.exe") or shutil.which("qemu-system-x86_64")
    if found:
        return found
    candidates = [
        r"C:\Program Files\qemu\qemu-system-x86_64.exe",
        r"C:\Program Files\QEMU\qemu-system-x86_64.exe",
        r"C:\qemu\qemu-system-x86_64.exe",
    ]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return None

class PreviewApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("620x430")
        self.root.minsize(560, 390)
        self.iso_path = tk.StringVar()
        self.ram = tk.IntVar(value=1024)
        self.cpus = tk.IntVar(value=2)
        self.qemu = find_qemu()
        self._build()

    def _build(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="AI-OS Preview", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="Пробный запуск AI-OS в виртуальной машине. Физические диски Windows не используются.",
            wraplength=560
        ).pack(anchor="w", pady=(6, 16))

        ttk.Label(outer, text="ISO-образ AI-OS").pack(anchor="w")
        line = ttk.Frame(outer)
        line.pack(fill="x", pady=(4, 12))
        ttk.Entry(line, textvariable=self.iso_path).pack(side="left", fill="x", expand=True)
        ttk.Button(line, text="Выбрать…", command=self.choose_iso).pack(side="left", padx=(8, 0))

        settings = ttk.LabelFrame(outer, text="Ресурсы виртуальной машины", padding=12)
        settings.pack(fill="x")
        ttk.Label(settings, text="Оперативная память (МБ)").grid(row=0, column=0, sticky="w")
        ttk.Spinbox(settings, from_=512, to=2048, increment=256, textvariable=self.ram, width=10).grid(row=0, column=1, padx=10)
        ttk.Label(settings, text="Виртуальные CPU").grid(row=1, column=0, sticky="w", pady=(10, 0))
        ttk.Spinbox(settings, from_=1, to=4, textvariable=self.cpus, width=10).grid(row=1, column=1, padx=10, pady=(10, 0))

        self.qemu_label = ttk.Label(
            outer,
            text=("QEMU найден: " + self.qemu) if self.qemu else "QEMU не найден. Для запуска потребуется отдельно установить QEMU for Windows.",
            wraplength=560
        )
        self.qemu_label.pack(anchor="w", pady=12)

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(6, 0))
        ttk.Button(actions, text="Запустить AI-OS", command=self.launch).pack(side="left")
        ttk.Button(actions, text="Страница QEMU", command=lambda: webbrowser.open(QEMU_DOWNLOAD)).pack(side="left", padx=8)

        ttk.Label(
            outer,
            text="Важно: Preview пока требует отдельный QEMU и готовый ISO. Не выделяйте виртуальной машине всю память компьютера.",
            wraplength=560,
            foreground="#9a5b00"
        ).pack(anchor="w", side="bottom", pady=(18, 0))

    def choose_iso(self):
        path = filedialog.askopenfilename(
            title="Выберите ISO AI-OS",
            filetypes=[("ISO images", "*.iso"), ("All files", "*.*")]
        )
        if path:
            self.iso_path.set(path)

    def launch(self):
        iso = self.iso_path.get().strip().strip('"')
        if not iso or not os.path.isfile(iso) or not iso.lower().endswith(".iso"):
            messagebox.showerror(APP_TITLE, "Выберите существующий ISO-файл AI-OS.")
            return
        qemu = find_qemu()
        if not qemu:
            messagebox.showwarning(
                APP_TITLE,
                "QEMU не установлен. Нажмите «Страница QEMU», установите QEMU for Windows и запустите Preview снова."
            )
            return
        try:
            ram = int(self.ram.get())
            cpus = int(self.cpus.get())
            if ram < 512 or ram > 2048 or cpus < 1 or cpus > 4:
                raise ValueError
        except (ValueError, tk.TclError):
            messagebox.showerror(APP_TITLE, "Проверьте значения RAM и CPU.")
            return
        command = [
            qemu, "-m", str(ram), "-smp", str(cpus),
            "-cdrom", iso, "-boot", "d",
            "-nic", "user,model=virtio-net-pci",
            "-display", "sdl"
        ]
        try:
            subprocess.Popen(command, cwd=os.path.dirname(qemu) or None)
        except OSError as exc:
            messagebox.showerror(APP_TITLE, "Не удалось запустить QEMU:\n" + str(exc))

if __name__ == "__main__":
    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista")
    except tk.TclError:
        pass
    PreviewApp(root)
    root.mainloop()

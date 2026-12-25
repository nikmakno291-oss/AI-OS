import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "AI-OS Preview"

def app_root():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def bundled_paths():
    root = app_root()
    iso = os.path.join(root, "runtime", "AI-OS-Live-amd64.iso")
    qemu_dir = os.path.join(root, "runtime", "qemu", "bin")
    qemu = os.path.join(qemu_dir, "qemu-system-x86_64.exe")
    data_dir = os.path.join(root, "runtime", "qemu", "share", "qemu")
    return iso, qemu, qemu_dir, data_dir

class PreviewApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("650x470")
        self.root.minsize(590, 420)
        self.iso_path = tk.StringVar()
        self.ram = tk.IntVar(value=768)
        self.cpus = tk.IntVar(value=1)
        self.internet = tk.BooleanVar(value=False)
        self.iso_default, self.qemu, self.qemu_dir, self.data_dir = bundled_paths()
        self.iso_path.set(self.iso_default if os.path.isfile(self.iso_default) else "")
        self._build()

    def _build(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="AI-OS Preview", font=("Segoe UI", 21, "bold")).pack(anchor="w")
        ttk.Label(
            outer,
            text="Пробная AI-OS уже входит в комплект. Отдельно искать ISO или устанавливать QEMU не требуется.",
            wraplength=600
        ).pack(anchor="w", pady=(6, 16))

        ttk.Label(outer, text="Образ системы").pack(anchor="w")
        line = ttk.Frame(outer)
        line.pack(fill="x", pady=(4, 12))
        ttk.Entry(line, textvariable=self.iso_path).pack(side="left", fill="x", expand=True)
        ttk.Button(line, text="Другой ISO…", command=self.choose_iso).pack(side="left", padx=(8, 0))

        settings = ttk.LabelFrame(outer, text="Ресурсы виртуальной машины", padding=12)
        settings.pack(fill="x")
        ttk.Label(settings, text="Оперативная память (МБ)").grid(row=0, column=0, sticky="w")
        ttk.Spinbox(settings, from_=512, to=2048, increment=256, textvariable=self.ram, width=10).grid(row=0, column=1, padx=10)
        ttk.Label(settings, text="Виртуальные CPU").grid(row=1, column=0, sticky="w", pady=(10, 0))
        ttk.Spinbox(settings, from_=1, to=4, textvariable=self.cpus, width=10).grid(row=1, column=1, padx=10, pady=(10, 0))
        ttk.Checkbutton(
            settings, text="Разрешить виртуальной системе доступ в интернет",
            variable=self.internet
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(12, 0))

        bundled_ok = os.path.isfile(self.qemu) and os.path.isdir(self.data_dir)
        status = "Встроенный QEMU найден." if bundled_ok else "В комплекте не найден QEMU. Переустановите полный комплект AI-OS Preview."
        ttk.Label(outer, text=status, wraplength=600).pack(anchor="w", pady=12)

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(6, 0))
        ttk.Button(actions, text="Запустить AI-OS", command=self.launch).pack(side="left")

        ttk.Label(
            outer,
            text="Безопасность: виртуальная система запускается без доступа к физическим дискам Windows. Интернет выключен, пока ты сам его не разрешишь. На слабом ПК виртуальная система может работать медленно.",
            wraplength=600,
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
            messagebox.showerror(APP_TITLE, "В комплекте не найден образ AI-OS. Выберите ISO-файл.")
            return
        if not os.path.isfile(self.qemu):
            messagebox.showerror(APP_TITLE, "Не найден встроенный QEMU. Установите полный комплект AI-OS Preview заново.")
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
            self.qemu, "-L", self.data_dir,
            "-m", str(ram), "-smp", str(cpus),
            "-cdrom", iso, "-boot", "d",
            "-display", "sdl",
            "-nic", "user,model=virtio-net-pci" if self.internet.get() else "none"
        ]
        try:
            subprocess.Popen(command, cwd=self.qemu_dir)
        except OSError as exc:
            messagebox.showerror(APP_TITLE, "Не удалось запустить виртуальную AI-OS:\n" + str(exc))

if __name__ == "__main__":
    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista")
    except tk.TclError:
        pass
    PreviewApp(root)
    root.mainloop()

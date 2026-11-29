import copy
import ctypes
import re
import tkinter as tk
from tkinter import ttk, messagebox
import winsound

import keyboard
import mss
import numpy as np
from PIL import Image, ImageOps
from rapidocr_onnxruntime import RapidOCR

# Фикс масштабирования Windows (чтобы координаты совпадали на обоих мониторах)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

DEFAULT_CODES = [0, 15, 31, 47, 63, 79, 95, 111, 127, 143, 159, 175, 191, 207, 223, 239, 255]
UNIT_MULT = {
    "k": 1e3,
    "": 1.0,
    "m": 1e-3,
    "u": 1e-6,
    "µ": 1e-6,
    "μ": 1e-6,
    "n": 1e-9,
}


def parse_voltages(ocr_result):
    """Группирует распознанные блоки по строкам сверху вниз и вытаскивает напряжения в вольтах."""
    if not ocr_result:
        return []

    # Собираем (y_center, x_left, text)
    items = []
    for box, text, _score in ocr_result:
        ys = [pt[1] for pt in box]
        xs = [pt[0] for pt in box]
        items.append((sum(ys) / 4.0, min(xs), text.strip()))

    items.sort(key=lambda t: t[0])

    # Склеиваем фрагменты, лежащие на одной горизонтальной строке
    lines = []
    for y, x, text in items:
        if lines and abs(y - lines[-1][0]) < 18:
            lines[-1][1].append((x, text))
        else:
            lines.append([y, [(x, text)]])

    voltages = []
    for _y, parts in lines:
        parts.sort(key=lambda p: p[0])
        line = " ".join(t for _, t in parts)
        # Убираем случайные пробелы вокруг точки/запятой
        line = re.sub(r"(\d)\s*([.,])\s*(\d)", r"\1.\3", line)
        m = re.search(r"([-+]?\d+(?:\.\d+)?)\s*([kKmMuUµμnN]?)\s*[vVВв]\b", line)
        if m:
            val = float(m.group(1))
            unit = m.group(2).lower()
            mult = UNIT_MULT.get(unit, 1.0)
            voltages.append(val * mult)

    return voltages


class OscParserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Парсер осциллографа Multisim (F8)")
        self.root.geometry("620x520+80+80")
        self.root.attributes("-topmost", True)

        self.ocr = RapidOCR()
        self.rows = []
        self.history = []
        self.current_n = 0

        self.auto_order = tk.BooleanVar(value=True)
        self.use_comma = tk.BooleanVar(value=False)

        self._build_ui()
        self._build_target_frame()
        self.reset_table()

        try:
            keyboard.add_hotkey("f8", lambda: self.root.after(0, self.capture))
        except Exception as e:
            self.status_var.set(f"Горячая клавиша F8 недоступна ({e}), жми кнопку.")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self):
        top = tk.Frame(self.root, padx=8, pady=6)
        top.pack(fill="x")

        tk.Button(top, text="Снять (F8)", bg="#2e7d32", fg="white", width=12, command=self.capture).pack(side="left", padx=3)
        tk.Button(top, text="Назад", width=8, command=self.undo).pack(side="left", padx=3)
        tk.Button(top, text="Копировать таблицу", bg="#1565c0", fg="white", command=self.copy_table).pack(side="left", padx=3)
        tk.Button(top, text="Сброс", width=7, command=self.reset_table).pack(side="right", padx=3)

        opts = tk.Frame(self.root, padx=8)
        opts.pack(fill="x")
        tk.Checkbutton(
            opts,
            text="Автопорядок (меньшее → n, большее → n+1; можно перешагивать одним курсором)",
            variable=self.auto_order,
        ).pack(anchor="w")
        tk.Checkbutton(
            opts,
            text="Запятая вместо точки (для русского Excel)",
            variable=self.use_comma,
            command=self.refresh_tree,
        ).pack(anchor="w")

        cols = ("idx", "code", "u", "step", "lsb")
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=17)
        headers = {
            "idx": ("№", 40),
            "code": ("Код N", 70),
            "u": ("uвых, В", 120),
            "step": ("Ступень, В", 130),
            "lsb": ("МЗР (/16), В", 130),
        }
        for col, (title, width) in headers.items():
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=8, pady=6)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        self.status_var = tk.StringVar(value="Наведи красную рамку на цифры под Channel_A и жми F8")
        tk.Label(self.root, textvariable=self.status_var, anchor="w", padx=8, pady=4, fg="#333").pack(fill="x")

        self.avg_var = tk.StringVar(value="Средняя ступень: — | Средний МЗР: —")
        tk.Label(self.root, textvariable=self.avg_var, anchor="w", padx=8, pady=4, font=("Segoe UI", 9, "bold")).pack(fill="x")

    def _build_target_frame(self):
        self.frame_win = tk.Toplevel(self.root)
        self.frame_win.title("Наведи на Channel_A")
        self.frame_win.geometry("140x110+740+300")
        self.frame_win.attributes("-topmost", True)

        trans_color = "#ff00ff"
        self.frame_win.config(bg="red")
        self.hole = tk.Frame(self.frame_win, bg=trans_color)
        self.hole.pack(fill="both", expand=True, padx=3, pady=3)
        self.frame_win.attributes("-transparentcolor", trans_color)

    def fmt(self, val, digits=3):
        if val is None:
            return ""
        s = f"{val:.{digits}f}"
        if digits > 3:
            s = s.rstrip("0").rstrip(".")
        return s.replace(".", ",") if self.use_comma.get() else s

    def reset_table(self):
        self.history.clear()
        self.rows = [{"N": code, "u": None, "step": None, "lsb": None} for code in DEFAULT_CODES]
        self.rows[0]["step"] = 0.0
        self.current_n = 0
        self.refresh_tree()
        self.status_var.set("Таблица очищена. Следующая пара: строка 1 (N=0) и строка 2 (N=15).")

    def on_row_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        idx = int(sel[0])
        if idx < len(self.rows) - 1:
            self.current_n = idx
            n1 = self.rows[idx]["N"]
            n2 = self.rows[idx + 1]["N"]
            self.status_var.set(f"Выбрана пара для замера: строка {idx + 1} (N={n1}) → строка {idx + 2} (N={n2})")

    def refresh_tree(self):
        self.tree.delete(*self.tree.get_children())
        steps, lsbs = [], []

        for i, row in enumerate(self.rows):
            u_str = self.fmt(row["u"], 3)
            if i == 0:
                step_str = "0"
                lsb_str = "–"
            else:
                step_str = self.fmt(row["step"], 3)
                lsb_str = self.fmt(row["lsb"], 6)
                if row["step"] is not None:
                    steps.append(row["step"])
                if row["lsb"] is not None:
                    lsbs.append(row["lsb"])

            self.tree.insert("", "end", iid=str(i), values=(i + 1, row["N"], u_str, step_str, lsb_str))

        if self.current_n < len(self.rows):
            self.tree.selection_set(str(self.current_n))
            self.tree.see(str(self.current_n))

        if steps:
            avg_step = sum(steps) / len(steps)
            avg_lsb = sum(lsbs) / len(lsbs)
            self.avg_var.set(
                f"Средняя ступень: {self.fmt(avg_step, 4)} В ({self.fmt(avg_step * 1000, 2)} мВ) | "
                f"Средний МЗР: {self.fmt(avg_lsb, 6)} В ({self.fmt(avg_lsb * 1000, 2)} мВ)"
            )
        else:
            self.avg_var.set("Средняя ступень: — | Средний МЗР: —")

    def capture(self):
        x = self.hole.winfo_rootx()
        y = self.hole.winfo_rooty()
        w = self.hole.winfo_width()
        h = self.hole.winfo_height()

        if w < 10 or h < 10:
            self.status_var.set("Слишком маленькая рамка!")
            return

        with mss.mss() as sct:
            sct_img = sct.grab({"left": x, "top": y, "width": w, "height": h})
            img = Image.frombytes("RGB", sct_img.size, sct_img.rgb)

        # Увеличиваем в 3 раза и добавляем белые поля для чёткого OCR мелкого шрифта
        img = img.resize((img.width * 3, img.height * 3), Image.Resampling.LANCZOS)
        img = ImageOps.expand(img, border=20, fill="white")

        result, _ = self.ocr(np.array(img))
        vals = parse_voltages(result)

        if len(vals) < 2:
            raw_text = " | ".join(r[1] for r in result) if result else "пусто"
            self.status_var.set(f"Не распознал числа (увидел: {raw_text}). Подвинь рамку точнее.")
            winsound.Beep(350, 150)
            return

        v1, v2 = vals[0], vals[1]
        v_diff = vals[2] if len(vals) >= 3 else (v2 - v1)

        if self.auto_order.get():
            v_n, v_n1 = min(v1, v2), max(v1, v2)
            v_step = abs(v_diff)
        else:
            v_n, v_n1 = v1, v2
            v_step = v_diff

        self.history.append((copy.deepcopy(self.rows), self.current_n))

        i = self.current_n
        if i + 1 >= len(self.rows):
            self.rows.append({"N": self.rows[-1]["N"] + 16, "u": None, "step": None, "lsb": None})

        self.rows[i]["u"] = v_n
        self.rows[i + 1]["u"] = v_n1
        self.rows[i + 1]["step"] = v_step
        self.rows[i + 1]["lsb"] = v_step / 16.0

        self.current_n = min(i + 1, len(self.rows) - 1)
        self.refresh_tree()

        winsound.Beep(900, 60)
        self.status_var.set(
            f"Записано [N={self.rows[i]['N']} → {self.rows[i+1]['N']}]: "
            f"u1={v_n:.3f} В, u2={v_n1:.3f} В, Δu={v_step:.3f} В"
        )

    def undo(self):
        if not self.history:
            return
        self.rows, self.current_n = self.history.pop()
        self.refresh_tree()
        self.status_var.set("Последний замер отменён.")

    def copy_table(self):
        lines = []
        for i, row in enumerate(self.rows):
            u_str = self.fmt(row["u"], 3)
            step_str = "0" if i == 0 else self.fmt(row["step"], 3)
            lsb_str = "–" if i == 0 else self.fmt(row["lsb"], 6)
            lines.append(f"{i + 1}\t{row['N']}\t{u_str}\t{step_str}\t{lsb_str}")

        self.root.clipboard_clear()
        self.root.clipboard_append("\n".join(lines))
        self.status_var.set("Таблица скопирована! Выдели строки в Word или Excel и нажми Ctrl+V.")

    def on_close(self):
        try:
            keyboard.unhook_all_hotkeys()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = OscParserApp(root)
    root.mainloop()
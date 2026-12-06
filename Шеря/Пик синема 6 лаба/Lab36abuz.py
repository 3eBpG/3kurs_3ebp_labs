import ctypes
import json
import os
import re
import time
import tkinter as tk

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from PIL import Image, ImageGrab, ImageOps
import pyautogui
from rapidocr_onnxruntime import RapidOCR

# Фикс масштабирования Windows (125% / 150%), чтобы координаты кликов и скриншотов совпадали
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    ctypes.windll.user32.SetProcessDPIAware()

pyautogui.FAILSAFE = True  # Резко уведи мышь в левый верхний угол экрана — экстренная остановка

# === НАСТРОЙКИ ===
VOLTAGES = [0.1, 0.2, 0.5, 1.0, 1.5, 2.0, 2.4, -0.5, -1.0, -2.0]
E1_PLUS_E2 = 5.0          # E1 = 2.5 В, E2 = 2.5 В
SIM_WAIT_SEC = 1.6        # Сколько секунд дать симуляции поработать перед стопом
CURSOR_HOLD_SEC = 0.8     # Сколько секунд держать кнопку "->" у T1, чтобы сдвинуть линию с нуля
COORDS_FILE = "coords.json"
EXCEL_FILE = "lab36_results.xlsx"
DEBUG_DIR = "debug_crops"

# === ВВОД НЕЗАВИСИМО ОТ РАСКЛАДКИ (RU/EN) ===
VK_CONTROL = 0x11
VK_A = 0x41
VK_V = 0x56
VK_RETURN = 0x0D
KEYEVENTF_KEYUP = 0x0002
user32 = ctypes.windll.user32


def set_clipboard(text: str):
    r = tk.Tk()
    r.withdraw()
    r.clipboard_clear()
    r.clipboard_append(text)
    r.update()
    r.destroy()


def press_key(vk):
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.03)
    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)


def press_ctrl(vk):
    user32.keybd_event(VK_CONTROL, 0, 0, 0)
    time.sleep(0.03)
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.03)
    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
    time.sleep(0.03)
    user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)


# === КАЛИБРОВКА ТОЧЕК ===
CALIBRATION_STEPS = [
    ("e3", "центр элемента E3 (куда делать двойной клик)"),
    ("run_btn", "кнопку ЗАПУСК симуляции (зелёный треугольник Run)"),
    ("stop_btn", "кнопку СТОП симуляции (красный квадрат Stop)"),
    ("t1_right", "кнопку со стрелкой вправо [->] рядом с T1 в осциллографе"),
    ("chan_b_tl", "ЛЕВЫЙ ВЕРХНИЙ угол числа в столбце Channel_B (строка T1, где например 117.187 mV)"),
    ("chan_b_br", "ПРАВЫЙ НИЖНИЙ угол этого же числа в Channel_B"),
    ("X7", "центр лампочки X7"),
    ("X6", "центр лампочки X6"),
    ("X5", "центр лампочки X5"),
    ("X4", "центр лампочки X4"),
    ("X3", "центр лампочки X3"),
    ("X2", "центр лампочки X2"),
    ("X1", "центр лампочки X1"),
    ("X0", "центр лампочки X0"),
]


def calibrate():
    print("\n=== КАЛИБРОВКА ТОЧЕК ===")
    print("Держи окно терминала активным, просто НАВОДИ мышь на нужную точку в Multisim (не кликая!) и жми Enter.\n")
    coords = {}
    for key, desc in CALIBRATION_STEPS:
        input(f"Наведи мышь на {desc} -> Enter...")
        x, y = pyautogui.position()
        coords[key] = [x, y]
        print(f"   записано {key}: ({x}, {y})")

    with open(COORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(coords, f, indent=2, ensure_ascii=False)
    print(f"\nТочки сохранены в {COORDS_FILE}\n")
    return coords


def load_or_calibrate():
    if os.path.exists(COORDS_FILE):
        ans = input(f"Найдены сохранённые точки ({COORDS_FILE}). Использовать их? [Y/n]: ").strip().lower()
        if ans in ("", "y", "д", "да"):
            with open(COORDS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    return calibrate()


# === ЧТЕНИЕ ЛАМПОЧЕК И ОСЦИЛЛОГРАФА ===
def read_probes(coords) -> str:
    """Если внутри лампочки есть цветной пиксель (не белый/серый/чёрный) — это 1, иначе 0."""
    bits = []
    for name in ["X7", "X6", "X5", "X4", "X3", "X2", "X1", "X0"]:
        x, y = coords[name]
        patch = ImageGrab.grab(bbox=(x - 3, y - 3, x + 4, y + 4))
        arr = np.array(patch)[:, :, :3]
        # Насыщенность цвета: у белых/чёрных/серых max-min близко к 0, у зелёных/жёлтых/красных/синих > 100
        chroma = arr.max(axis=2) - arr.min(axis=2)
        bits.append("1" if chroma.max() > 60 else "0")
    return "".join(bits)


def parse_voltage(raw_text: str):
    s = raw_text.strip()
    s = s.replace(",", ".").replace("—", "-").replace("–", "-").replace("−", "-")
    s = s.replace("rn", "m").replace("м", "m").replace("М", "m")
    s = s.replace("O", "0").replace("o", "0")
    s = re.sub(r"-\s+", "-", s)

    m = re.search(r"(-?\d+(?:\.\d+)?)\s*([mMuUµnNpPfFkK]?)\s*[vVyYвВ]?", s)
    if not m:
        return None

    val = float(m.group(1))
    prefix = m.group(2)

    mult = {
        "": 1.0,
        "k": 1e3, "K": 1e3,
        "m": 1e-3, "M": 1e-3,
        "u": 1e-6, "U": 1e-6, "µ": 1e-6,
        "n": 1e-9, "N": 1e-9,
        "p": 1e-12, "P": 1e-12,
        "f": 1e-15, "F": 1e-15,
    }.get(prefix, 1.0)

    res = val * mult

    # Страховка: выход ЦАП ограничен ±2.5 В. Если mV обрезалось или не считалось — делим на 1000
    if prefix == "" and abs(res) > 3.0:
        res /= 1000.0

    return round(res, 6)

def read_channel_b(coords, ocr: RapidOCR, tag: str):
    x1, y1 = coords["chan_b_tl"]
    x2, y2 = coords["chan_b_br"]
    bbox = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))

    img = ImageGrab.grab(bbox=bbox)
    os.makedirs(DEBUG_DIR, exist_ok=True)
    img.save(os.path.join(DEBUG_DIR, f"chanB_{tag}.png"))

    # Увеличиваем в 3 раза и добавляем белую рамку для точности OCR
    resample = getattr(Image, "Resampling", Image).LANCZOS
    big = img.resize((img.width * 3, img.height * 3), resample)
    big = ImageOps.expand(big, border=16, fill="white")

    result, _ = ocr(np.array(big))
    raw_text = " ".join(item[1] for item in result) if result else ""
    return parse_voltage(raw_text), raw_text


# === СОХРАНЕНИЕ В EXCEL ===
def save_excel(rows):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Таблица 36.1"

    headers = [
        "uвх, В",
        "uвых(ЦАП), В",
        "D(2)",
        "D(16)",
        "D(10)инв",
        "D(10)",
        "D(10)расч",
        "ΔU%",
        "OCR (проверка)",
    ]
    ws.append(headers)

    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF")
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for r_idx, item in enumerate(rows, start=2):
        u_in = item["u_in"]
        u_out = item["u_out"]
        d2 = item["d2"]
        d10_inv = int(d2, 2)
        d16 = f"{d10_inv:02X}"

        ws.cell(row=r_idx, column=1, value=u_in)
        ws.cell(row=r_idx, column=2, value=u_out if u_out is not None else "")

        c_d2 = ws.cell(row=r_idx, column=3, value=d2)
        c_d2.number_format = "@"
        c_d16 = ws.cell(row=r_idx, column=4, value=d16)
        c_d16.number_format = "@"

        ws.cell(row=r_idx, column=5, value=d10_inv)
        ws.cell(row=r_idx, column=6, value=f"=E{r_idx}-128")
        ws.cell(row=r_idx, column=7, value=f"=ROUND(256*A{r_idx}/{E1_PLUS_E2}, 2)")
        ws.cell(row=r_idx, column=8, value=f"=IF(ISNUMBER(B{r_idx}), ROUND(ABS(100*(B{r_idx}-A{r_idx})/A{r_idx}), 2), \"\")")
        ws.cell(row=r_idx, column=9, value=item["raw_ocr"])

        for c in range(1, 10):
            ws.cell(row=r_idx, column=c).alignment = Alignment(horizontal="center")

    widths = [10, 15, 13, 9, 11, 9, 12, 10, 20]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w

    wb.save(EXCEL_FILE)
    print(f"\nГотово! Таблица сохранена в {EXCEL_FILE}")
    print(f"Обрезки с осциллографа лежат в папке '{DEBUG_DIR}' (если захочешь перепроверить OCR).")


# === ОСНОВНОЙ ЦИКЛ ===
def main():
    coords = load_or_calibrate()
    print("Загружаю OCR...")
    ocr = RapidOCR()

    print("\nУбедись перед стартом:")
    print("1. Симуляция сейчас ОСТАНОВЛЕНА.")
    print("2. Окно осциллографа НЕ перекрывает E3 и лампочки X7..X0.")
    print("3. В окне E3 открывается вкладка Value (просто один раз открой/закрой её заранее).")
    input("\nЖми Enter — и через 3 секунды погнали! (Экстренная остановка: мышь в левый верхний угол)")
    time.sleep(3)

    rows = []
    for u_in in VOLTAGES:
        print(f"\n>>> Замер uвх = {u_in} В")

        # 1. Открываем E3 и вбиваем новое напряжение
        pyautogui.doubleClick(*coords["e3"])
        time.sleep(0.45)
        set_clipboard(str(u_in))
        press_ctrl(VK_A)
        time.sleep(0.05)
        press_ctrl(VK_V)
        time.sleep(0.05)
        press_key(VK_RETURN)
        time.sleep(0.3)

        # 2. Запускаем симуляцию и ждём, пока установится
        pyautogui.click(*coords["run_btn"])
        time.sleep(SIM_WAIT_SEC)

        # 3. Считываем лампочки X7..X0 прямо на работающей схеме
        d2 = read_probes(coords)

        # 4. Останавливаем симуляцию
        pyautogui.click(*coords["stop_btn"])
        time.sleep(0.35)

        # 5. Зажимаем стрелку [->] у T1, чтобы сдвинуть визир с 0 мс на ровную полку
        pyautogui.moveTo(*coords["t1_right"])
        pyautogui.mouseDown()
        time.sleep(CURSOR_HOLD_SEC)
        pyautogui.mouseUp()
        time.sleep(0.25)

        # 6. Читаем Channel_B через OCR
        u_out, raw_ocr = read_channel_b(coords, ocr, str(u_in).replace(".", "_"))
        d10 = int(d2, 2) - 128
        print(f"    uвых(ЦАП) = {u_out} В (OCR: '{raw_ocr}') | D(2) = {d2} | D(10) = {d10}")

        rows.append({
            "u_in": u_in,
            "u_out": u_out,
            "d2": d2,
            "raw_ocr": raw_ocr,
        })

    save_excel(rows)


if __name__ == "__main__":
    main()

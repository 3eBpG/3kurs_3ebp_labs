import math
import json
import os
import matplotlib.pyplot as plt

CONFIG_FILE = "config.json"

# ==========================================
# РАБОТА С ФАЙЛОМ КОНФИГУРАЦИИ
# ==========================================
def create_default_config():
    """Создает файл конфигурации по умолчанию, если его нет."""
    default_data = {
        "damping": {
            "name": "Затухающие колебания",
            "R": 0.0, "m": 1.0, "r": 0.5, "k": 10.0, "w": 0.0,
            "y0": 1.0, "v0": 0.0, "dt": 0.01, "Tk": 20.0
        },
        "resonance": {
            "name": "Резонанс (вынужденные)",
            "R": 5.0, "m": 1.0, "r": 0.1, "k": 10.0, "w": 3.0,
            "y0": 0.0, "v0": 0.0, "dt": 0.01, "Tk": 20.0
        }
    }
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(default_data, f, ensure_ascii=False, indent=2)
    print(f"[INFO] Создан файл конфигурации по умолчанию: {CONFIG_FILE}")

def load_config():
    """Загружает конфигурацию из файла."""
    if not os.path.exists(CONFIG_FILE):
        create_default_config()
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"[ERROR] Файл {CONFIG_FILE} поврежден. Пересоздаю.")
        create_default_config()
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)

# ==========================================
# МАТЕМАТИКА
# ==========================================
def simulate_system(R, m, r, k, w, y0, v0, dt, Tk):
    """Численное моделирование методом Эйлера."""
    v, y, t = v0, y0, 0.0
    ta, ya = [], []
    while t <= Tk + 1e-9:
        ta.append(t)
        ya.append(y)
        dv = ((R / m) * math.cos(w * t) - (r / m) * v - (k / m) * y) * dt
        dy = v * dt
        v += dv
        y += dy
        t += dt
    return ta, ya

# ==========================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ВВОДА
# ==========================================
def get_params_from_input(prompt_text="Введите параметры"):
    """Запрашивает параметры вручную."""
    print(f"\n--- {prompt_text} ---")
    print("Введите через пробел. Для отмены введите 'q'.")
    try:
        line1 = input("R m r k w: ").strip()
        if line1.lower() == 'q': return None
        R, m, r, k, w = map(float, line1.split())
        
        line2 = input("y0 v0: ").strip()
        if line2.lower() == 'q': return None
        y0, v0 = map(float, line2.split())
        
        line3 = input("dt Tk: ").strip()
        if line3.lower() == 'q': return None
        dt, Tk = map(float, line3.split())
        
        if dt <= 0 or Tk <= 0:
            print("Ошибка: dt и Tk должны быть > 0.")
            return None
            
        return {'R': R, 'm': m, 'r': r, 'k': k, 'w': w,
                'y0': y0, 'v0': v0, 'dt': dt, 'Tk': Tk}
    except ValueError:
        print("Ошибка: некорректные данные.")
        return None

def choose_from_config(config, multi=True):
    """
    Показывает список наборов из конфига и дает выбрать.
    Если multi=True, можно ввести несколько номеров через пробел или 'all'.
    Возвращает список ключей (строк) или пустой список.
    """
    if not config:
        print("Конфиг пуст.")
        return []
    
    keys = list(config.keys())
    print("\nДоступные наборы из файла:")
    for i, k in enumerate(keys, 1):
        name = config[k].get('name', k)
        print(f"  {i}. {name} ({k})")
    
    if multi:
        print("\nВведите номера через пробел (например: 1 3) или 'all' для всех:")
    else:
        print("\nВведите номер набора:")
    
    ans = input("Ваш выбор: ").strip().lower()
    
    if ans == 'all':
        return keys
    
    selected = []
    try:
        parts = ans.split()
        for p in parts:
            idx = int(p) - 1
            if 0 <= idx < len(keys):
                selected.append(keys[idx])
            else:
                print(f"  [WARN] Номер {p} вне диапазона, пропускаю.")
    except ValueError:
        print("Ошибка: нужно ввести числа.")
        return []
    
    return selected

# ==========================================
# ОТРИСОВКА
# ==========================================
def update_plots(fig, plots_data):
    """Перерисовывает все графики."""
    fig.clear()
    n = len(plots_data)
    if n == 0:
        return

    cols = 2 if n > 1 else 1
    rows = math.ceil(n / cols)
    
    for i, data in enumerate(plots_data):
        ax = fig.add_subplot(rows, cols, i + 1)
        ax.plot(data['ta'], data['ya'], 'b-')
        ax.set_title(data['title'])
        ax.set_xlabel('t')
        ax.set_ylabel('y')
        ax.grid(True)
        
        param_text = "Параметры:\n"
        for key in ['R', 'm', 'r', 'k', 'w', 'y0', 'v0', 'dt', 'Tk']:
            if key in data['params']:
                param_text += f"{key} = {data['params'][key]}\n"
            
        ax.text(0.02, -0.25, param_text, transform=ax.transAxes, 
                fontsize=8, verticalalignment='top', family='monospace',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    fig.tight_layout()
    plt.subplots_adjust(bottom=0.2 if n > 2 else 0.35)
    fig.canvas.draw()
    fig.canvas.flush_events()

def add_plot_from_params(all_plots, params, title):
    """Считает систему и добавляет график в список."""
    p = params.copy()
    p.pop('name', None)  # name не нужен для simulate_system
    ta, ya = simulate_system(**p)
    all_plots.append({'ta': ta, 'ya': ya, 'title': title, 'params': p})

# ==========================================
# ГЛАВНАЯ ПРОГРАММА
# ==========================================
def main():
    plt.ion()
    
    print("=" * 50)
    print("МОДЕЛИРОВАНИЕ СИСТЕМЫ (ДЗ по Мухину)")
    print("=" * 50)
    
    config = load_config()
    print(f"[INFO] Загружено наборов из {CONFIG_FILE}: {len(config)}")

    all_plots = []
    
    print("\nВыберите действие:")
    print("1 — Построить из config.json (с выбором наборов)")
    print("2 — Ручной ввод параметров")
    print("3 — Выход")
    
    choice = input("Ваш выбор: ").strip()
    
    if choice == '1':
        selected_keys = choose_from_config(config, multi=True)
        if not selected_keys:
            print("Ничего не выбрано. Выход.")
            return
        print(f"\nСтрою {len(selected_keys)} набор(ов)...")
        for key in selected_keys:
            params = config[key]
            name = params.get('name', key)
            print(f"  - {name} ({key})")
            add_plot_from_params(all_plots, params, name)
    
    elif choice == '2':
        params = get_params_from_input("Ручной ввод")
        if params:
            add_plot_from_params(all_plots, params, "Ручной расчет")
        else:
            print("Ввод отменен.")
            return
    else:
        print("Выход.")
        return

    fig = plt.figure(figsize=(12, 8))
    update_plots(fig, all_plots)
    print("\n>>> Окно с графиками открыто.")
    print(">>> В консоли можно добавлять новые графики.")

    while True:
        ans = input("\nДобавить еще график? (y/n): ").strip().lower()
        if ans == 'n':
            print("Завершение. Закройте окно графика.")
            plt.ioff()
            plt.show()
            break
        elif ans == 'y':
            print("\nОткуда взять параметры?")
            print("1 — Ввести вручную")
            print("2 — Выбрать из config.json")
            src = input("Выбор: ").strip()
            
            if src == '1':
                params = get_params_from_input("Новый график (ручной)")
                if params:
                    title = f"График {len(all_plots) + 1} (ручной)"
                    add_plot_from_params(all_plots, params, title)
                    update_plots(fig, all_plots)
                    print("График добавлен!")
            elif src == '2':
                selected_keys = choose_from_config(config, multi=True)
                if selected_keys:
                    for key in selected_keys:
                        params = config[key]
                        title = params.get('name', key)
                        add_plot_from_params(all_plots, params, title)
                        print(f"График '{title}' добавлен!")
                    update_plots(fig, all_plots)
                else:
                    print("Ничего не выбрано.")
            else:
                print("Неверный выбор.")
        else:
            print("Введите 'y' или 'n'.")

if __name__ == "__main__":
    main()

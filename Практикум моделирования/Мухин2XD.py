import math
import json
import os
import csv
import matplotlib.pyplot as plt

try:
    from tabulate import tabulate
    HAS_TABULATE = True
except ImportError:
    HAS_TABULATE = False

CONFIG_FILE = "config.json"

# ==========================================
# РАБОТА С ФАЙЛОМ КОНФИГУРАЦИИ
# ==========================================
def create_default_config():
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
    print(f"[INFO] Создан файл конфигурации: {CONFIG_FILE}")

def load_config():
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
# МАТЕМАТИКА (с сохранением v и t)
# ==========================================
def simulate_system_full(R, m, r, k, w, y0, v0, dt, Tk):
    """
    Возвращает списки: ta, ya, va — время, координата, скорость.
    """
    v, y, t = v0, y0, 0.0
    ta, ya, va = [], [], []
    while t <= Tk + 1e-9:
        ta.append(t)
        ya.append(y)
        va.append(v)
        dv = ((R / m) * math.cos(w * t) - (r / m) * v - (k / m) * y) * dt
        dy = v * dt
        v += dv
        y += dy
        t += dt
    return ta, ya, va

# ==========================================
# ВВОД
# ==========================================
def get_params_from_input(prompt_text="Введите параметры"):
    print(f"\n--- {prompt_text} ---")
    print("Введите через пробел. Для отмены 'q'.")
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
            print("Ошибка: dt и Tk > 0.")
            return None
        return {'R': R, 'm': m, 'r': r, 'k': k, 'w': w,
                'y0': y0, 'v0': v0, 'dt': dt, 'Tk': Tk}
    except ValueError:
        print("Ошибка: некорректные данные.")
        return None

def choose_from_config(config, multi=True):
    if not config:
        print("Конфиг пуст.")
        return []
    keys = list(config.keys())
    print("\nДоступные наборы из файла:")
    for i, k in enumerate(keys, 1):
        name = config[k].get('name', k)
        print(f"  {i}. {name} ({k})")
    if multi:
        print("\nВведите номера через пробел или 'all':")
    else:
        print("\nВведите номер:")
    ans = input("Ваш выбор: ").strip().lower()
    if ans == 'all':
        return keys
    selected = []
    try:
        for p in ans.split():
            idx = int(p) - 1
            if 0 <= idx < len(keys):
                selected.append(keys[idx])
            else:
                print(f"  [WARN] Номер {p} вне диапазона.")
    except ValueError:
        print("Ошибка: нужно число.")
        return []
    return selected

# ==========================================
# ВЫВОД ТАБЛИЦЫ В ТЕРМИНАЛ
# ==========================================
def print_table_terminal(ta, ya, va, title="Расчет", max_rows=30):
    """Печатает красивую таблицу. Если строк много — показывает начало и конец."""
    print(f"\n{'='*50}")
    print(f"ТАБЛИЦА ЗНАЧЕНИЙ: {title}")
    print(f"{'='*50}")
    
    headers = ["Шаг", "t", "y", "v"]
    rows = []
    
    n = len(ta)
    if n <= max_rows:
        indices = range(n)
    else:
        # Показываем первые max_rows//2 и последние max_rows//2
        half = max_rows // 2
        indices = list(range(half)) + ['...'] + list(range(n - half, n))
    
    for i in indices:
        if i == '...':
            rows.append(["...", "...", "...", "..."])
        else:
            rows.append([i, f"{ta[i]:.4f}", f"{ya[i]:.6f}", f"{va[i]:.6f}"])
    
    if HAS_TABULATE:
        print(tabulate(rows, headers=headers, tablefmt="fancy_grid", 
                       floatfmt=".4f", numalign="right"))
    else:
        # Ручная отрисовка, если tabulate нет
        print(f"{'Шаг':>5} | {'t':>10} | {'y':>12} | {'v':>12}")
        print("-" * 50)
        for r in rows:
            print(f"{r[0]:>5} | {r[1]:>10} | {r[2]:>12} | {r[3]:>12}")
    print(f"{'='*50}")
    print(f"Всего шагов: {n}")
    
    if n > max_rows:
        print(f"[INFO] Показаны только первые и последние {max_rows} строк. Полная таблица — в CSV.")

# ==========================================
# СОХРАНЕНИЕ В CSV
# ==========================================
def save_to_csv(ta, ya, va, filename):
    """Сохраняет таблицу в CSV."""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(["Шаг", "t", "y", "v"])
        for i in range(len(ta)):
            writer.writerow([i, f"{ta[i]:.6f}", f"{ya[i]:.6f}", f"{va[i]:.6f}"])
    print(f"[INFO] Таблица сохранена в файл: {filename}")

# ==========================================
# ОКНО С ТАБЛИЦЕЙ (matplotlib)
# ==========================================
def show_table_window(ta, ya, va, title="Таблица значений", max_rows=25):
    """
    Открывает отдельное окно с таблицей через matplotlib.
    Показывает не более max_rows строк (чтобы влезло).
    """
    n = len(ta)
    if n <= max_rows:
        indices = list(range(n))
    else:
        half = max_rows // 2
        indices = list(range(half)) + list(range(n - half, n))
    
    cell_text = []
    for i in indices:
        cell_text.append([str(i), f"{ta[i]:.4f}", f"{ya[i]:.5f}", f"{va[i]:.5f}"])
    
    fig, ax = plt.subplots(figsize=(8, max(4, len(indices) * 0.25 + 1)))
    ax.axis('tight')
    ax.axis('off')
    
    col_labels = ["Шаг", "t", "y", "v"]
    table = ax.table(cellText=cell_text, colLabels=col_labels, 
                     loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.5)
    
    # Красим заголовок
    for key, cell in table.get_celld().items():
        if key[0] == 0:
            cell.set_facecolor('#4CAF50')
            cell.set_text_props(color='white', weight='bold')
        elif key[1] % 2 == 0:
            cell.set_facecolor('#f2f2f2')
    
    plt.title(title, pad=20)
    plt.tight_layout()
    plt.show(block=False)  # Не блокирует
    print(f"[INFO] Окно с таблицей '{title}' открыто.")

# ==========================================
# ГРАФИКИ
# ==========================================
def update_plots(fig, plots_data):
    fig.clear()
    n = len(plots_data)
    if n == 0: return
    cols = 2 if n > 1 else 1
    rows = math.ceil(n / cols)
    for i, data in enumerate(plots_data):
        ax = fig.add_subplot(rows, cols, i + 1)
        ax.plot(data['ta'], data['ya'], 'b-', label='y(t)')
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
    p = params.copy()
    p.pop('name', None)
    ta, ya, va = simulate_system_full(**p)
    all_plots.append({'ta': ta, 'ya': ya, 'va': va, 'title': title, 'params': p})

# ==========================================
# ГЛАВНАЯ ПРОГРАММА
# ==========================================
# ==========================================
# ГЛАВНАЯ ПРОГРАММА (ИСПРАВЛЕННАЯ)
# ==========================================
def main():
    plt.ion()
    print("=" * 50)
    print("МОДЕЛИРОВАНИЕ СИСТЕМЫ (ДЗ по Мухину)")
    print("=" * 50)
    
    config = load_config()
    print(f"[INFO] Загружено наборов: {len(config)}")
    
    all_plots = []
    
    print("\nВыберите действие:")
    print("1 — Построить из config.json")
    print("2 — Ручной ввод")
    print("3 — Выход")
    choice = input("Ваш выбор: ").strip()
    
    if choice == '1':
        selected = choose_from_config(config, multi=True)
        if not selected:
            print("Ничего не выбрано.")
            return
        for key in selected:
            params = config[key]
            name = params.get('name', key)
            print(f"  - {name}")
            add_plot_from_params(all_plots, params, name)
    elif choice == '2':
        params = get_params_from_input("Ручной ввод")
        if params:
            add_plot_from_params(all_plots, params, "Ручной расчет")
        else:
            print("Отменено.")
            return
    else:
        print("Выход.")
        return

    fig = plt.figure(figsize=(12, 8))
    update_plots(fig, all_plots)
    print("\n>>> Окно с графиками открыто.")
    
    # --- ЦИКЛ ДОБАВЛЕНИЯ ---
    while True:
        ans = input("\nДобавить график? (y/n): ").strip().lower()
        if ans == 'n':
            print("Переход к просмотру таблиц...")
            break  # <--- ВЫХОДИМ ИЗ ЦИКЛА, НО НЕ ЗАВЕРШАЕМ ПРОГРАММУ
        elif ans == 'y':
            print("\n1 — Ручной ввод\n2 — Из config.json")
            src = input("Выбор: ").strip()
            if src == '1':
                params = get_params_from_input("Новый график")
                if params:
                    title = f"График {len(all_plots) + 1}"
                    add_plot_from_params(all_plots, params, title)
                    update_plots(fig, all_plots)
                    print("Добавлено!")
            elif src == '2':
                selected = choose_from_config(config, multi=True)
                for key in selected:
                    params = config[key]
                    title = params.get('name', key)
                    add_plot_from_params(all_plots, params, title)
                if selected:
                    update_plots(fig, all_plots)
            else:
                print("Неверно.")
        else:
            print("y или n.")

    # --- БЛОК ТАБЛИЦ (ТЕПЕРЬ ОН ВЫПОЛНЯЕТСЯ ВСЕГДА) ---
    print("\n" + "=" * 50)
    print("ХОТИТЕ ПОСМОТРЕТЬ ТАБЛИЦЫ ЗНАЧЕНИЙ?")
    print("=" * 50)
    
    # Если графиков нет (вдруг), выходим
    if not all_plots:
        print("Нет данных для таблицы.")
    else:
        for i, data in enumerate(all_plots, 1):
            print(f"  {i}. {data['title']}")
        print("  0. Пропустить")
        
        sel = input("Введите номер графика для таблицы (или 0): ").strip()
        
        try:
            idx = int(sel) - 1
            if 0 <= idx < len(all_plots):
                data = all_plots[idx]
                # Печатаем в консоль
                print_table_terminal(data['ta'], data['ya'], data['va'], data['title'])
                # Сохраняем в файл
                save_to_csv(data['ta'], data['ya'], data['va'], f"table_{idx+1}.csv")
                # Открываем окно с таблицей
                show_table_window(data['ta'], data['ya'], data['va'], data['title'])
            else:
                print("Пропущено.")
        except ValueError:
            print("Пропущено.")

    # --- ФИНАЛЬНОЕ ЗАВЕРШЕНИЕ ---
    print("\n" + "=" * 50)
    print("РАБОТА ЗАВЕРШЕНА.")
    print("Окна с графиками и таблицами останутся открытыми.")
    print("Нажмите Enter в консоли, чтобы закрыть всё и выйти.")
    print("=" * 50)
    
    # Отключаем интерактивный режим, чтобы окна не закрылись сразу
    plt.ioff() 
    input() # Ждем Enter
    
    # После Enter закрываем все окна
    plt.close('all')

if __name__ == "__main__":
    main()

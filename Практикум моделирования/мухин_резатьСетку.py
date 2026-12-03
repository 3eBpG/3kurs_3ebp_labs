import random
from collections import defaultdict, deque
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --- Настройки ---
GRID_SIZE = 6            # Размер сетки 6x6 см (шаг 1 см)
ANIMATION_SPEED_MS = 250 # Задержка между шагами в миллисекундах
START_HOLD_FRAMES = 4    # Сколько кадров держать начальную целую картинку


def create_grid_edges(n):
    """Создаёт список всех разрезаемых рёбер сетки n x n (без учёта боковых пластин)."""
    edges = []
    # Горизонтальные рёбра
    for y in range(n + 1):
        for x in range(n):
            edges.append(((x, y), (x + 1, y)))
    # Внутренние вертикальные рёбра (левый край x=0 и правый x=n — это пластины)
    for x in range(1, n):
        for y in range(n):
            edges.append(((x, y), (x, y + 1)))
    return edges


def has_current(active_edges, n):
    """Проверяет (BFS), есть ли путь от левой пластины (x=0) к правой (x=n)."""
    adj = defaultdict(list)
    for u, v in active_edges:
        adj[u].append(v)
        adj[v].append(u)

    # Все узлы на левой пластине находятся под одним потенциалом — стартуем со всех сразу
    queue = deque((0, y) for y in range(n + 1))
    visited = set(queue)

    while queue:
        x, y = queue.popleft()
        if x == n:  # Дошли до правой пластины
            return True
        for neighbor in adj[(x, y)]:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return False


def simulate_percolation(n):
    """Моделирует случайное вырезание рёбер до прекращения тока."""
    all_edges = create_grid_edges(n)
    shuffled_edges = all_edges.copy()
    random.shuffle(shuffled_edges)

    active_edges = set(all_edges)
    cut_sequence = []

    for edge in shuffled_edges:
        active_edges.remove(edge)
        cut_sequence.append(edge)
        if not has_current(active_edges, n):
            break

    return all_edges, cut_sequence


def main():
    all_edges, cut_sequence = simulate_percolation(GRID_SIZE)
    total_edges = len(all_edges)
    cut_count = len(cut_sequence)
    ratio = cut_count / total_edges

    # Вывод результата в консоль
    print(f"Всего разрезаемых рёбер: {total_edges}")
    print(f"Разрезано до обрыва тока: {cut_count}")
    print(f"Итоговое число (разрезано / всего): {cut_count} / {total_edges} = {ratio:.4f}")

    # --- Настройка графики ---
    fig, ax = plt.subplots(figsize=(7, 8))
    plt.subplots_adjust(bottom=0.22, top=0.90)

    ax.set_aspect('equal')
    ax.set_xlim(-0.7, GRID_SIZE + 0.7)
    ax.set_ylim(-0.5, GRID_SIZE + 0.5)
    ax.set_xticks(range(GRID_SIZE + 1))
    ax.set_yticks(range(GRID_SIZE + 1))
    ax.set_xlabel("см")
    ax.set_ylabel("см")

    # Рисуем левую и правую электрические пластины
    ax.plot([0, 0], [0, GRID_SIZE], color='#d62728', linewidth=6, solid_capstyle='butt', zorder=3)
    ax.plot([GRID_SIZE, GRID_SIZE], [0, GRID_SIZE], color='#1f77b4', linewidth=6, solid_capstyle='butt', zorder=3)
    ax.text(-0.45, GRID_SIZE / 2, "Пластина (+)", rotation=90, va='center', ha='center',
            color='#d62728', fontweight='bold', fontsize=10)
    ax.text(GRID_SIZE + 0.45, GRID_SIZE / 2, "Пластина (−)", rotation=90, va='center', ha='center',
            color='#1f77b4', fontweight='bold', fontsize=10)

    # Рисуем узлы сетки
    xs = [x for x in range(GRID_SIZE + 1) for _ in range(GRID_SIZE + 1)]
    ys = [y for _ in range(GRID_SIZE + 1) for y in range(GRID_SIZE + 1)]
    ax.scatter(xs, ys, color='#222222', s=25, zorder=4)

    # Создаём графические объекты для рёбер и крестиков зачёркивания
    edge_lines = {}
    cross_markers = {}
    for edge in all_edges:
        (x1, y1), (x2, y2) = edge
        line, = ax.plot([x1, x2], [y1, y2], color='#222222', linewidth=2.0, zorder=2)
        edge_lines[edge] = line

        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        cross, = ax.plot(mx, my, marker='x', color='#e63946', markersize=10,
                         markeredgewidth=2.5, visible=False, zorder=5)
        cross_markers[edge] = cross

    # Выделение последнего критического ребра (кружок вокруг крестика)
    last_x1, last_y1 = cut_sequence[-1][0]
    last_x2, last_y2 = cut_sequence[-1][1]
    last_highlight, = ax.plot((last_x1 + last_x2) / 2, (last_y1 + last_y2) / 2,
                              marker='o', markersize=16, markerfacecolor='none',
                              markeredgecolor='#b00020', markeredgewidth=2.5,
                              visible=False, zorder=6)

    # Текстовый блок под картинкой для хода процесса и финального расчёта
    info_text = fig.text(
        0.5, 0.08, "", ha='center', va='center', fontsize=11,
        bbox=dict(boxstyle='round,pad=0.6', facecolor='#f4f6f8', edgecolor='#cccccc')
    )

    def update(frame):
        # Вычисляем количество уже вырезанных рёбер на текущем кадре
        step = max(0, frame - START_HOLD_FRAMES + 1)
        cut_now = set(cut_sequence[:step])

        for edge in all_edges:
            if edge in cut_now:
                edge_lines[edge].set_color('#cccccc')
                edge_lines[edge].set_linestyle('--')
                edge_lines[edge].set_linewidth(1.2)
                cross_markers[edge].set_visible(True)
            else:
                edge_lines[edge].set_color('#222222')
                edge_lines[edge].set_linestyle('-')
                edge_lines[edge].set_linewidth(2.0)
                cross_markers[edge].set_visible(False)

        if step == 0:
            ax.set_title("Начальная сетка 6×6 см — Ток течёт", color='#2a9d8f', fontweight='bold')
            info_text.set_text(f"Разрезано рёбер: 0 из {total_edges}\nТок течёт свободно...")
            last_highlight.set_visible(False)
        elif step < cut_count:
            ax.set_title(f"Шаг {step}: вырезаем случайное ребро — Ток течёт", color='#2a9d8f', fontweight='bold')
            info_text.set_text(f"Разрезано рёбер: {step} из {total_edges}\nЦепь ещё замкнута — ток течёт")
            last_highlight.set_visible(False)
        else:
            ax.set_title(f"Шаг {cut_count}: ЦЕПЬ РАЗОРВАНА — Ток НЕ течёт!", color='#d62728', fontweight='bold')
            last_highlight.set_visible(True)
            info_text.set_text(
                f"Ток перестал течь!\n"
                f"Разрезано рёбер: {cut_count}   |   Всего рёбер: {total_edges}\n"
                f"Результат: {cut_count} / {total_edges} = {ratio:.4f}"
            )
            info_text.set_bbox(dict(boxstyle='round,pad=0.6', facecolor='#fdecea', edgecolor='#d62728', linewidth=1.5))

        return []

    total_frames = START_HOLD_FRAMES + cut_count
    ani = FuncAnimation(
        fig,
        update,
        frames=total_frames,
        interval=ANIMATION_SPEED_MS,
        repeat=False
    )

    plt.show()


if __name__ == "__main__":
    main()
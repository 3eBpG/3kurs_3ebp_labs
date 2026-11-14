import matplotlib.pyplot as plt
import numpy as np

# ================== ДАННЫЕ ==================
U_pr_V = np.array([0.5, 0.735, 0.917, 1.089, 1.26, 1.429, 1.597])
I_pr_mA = np.array([0.002536, 7.267, 41, 80, 120, 161, 201])

U_obr_V = np.array([-10.7, -21.4, -32.1, -53.5, -107, -108])
I_obr_uA = np.array([-1.07, -2.141, -3.211, -5.35, -10.7, -780])

# ================== ПЕРЕСЧЁТ ==================
U_pr_dV = U_pr_V * 10.0     # Uпр -> 0.1 В
I_pr_mA_ = I_pr_mA          # Iпр -> мА
U_obr_V_ = U_obr_V          # Uобр -> В
I_obr_uA_ = I_obr_uA        # Iобр -> мкА


# ============================================================
# ОКНО 1: три графика (прямая, обратная, общий-сводка)
# ============================================================
fig1 = plt.figure(num=1, figsize=(14, 9))
gs = fig1.add_gridspec(2, 2, hspace=0.3, wspace=0.25)

ax_pr  = fig1.add_subplot(gs[0, 0])
ax_obr = fig1.add_subplot(gs[0, 1])
ax_all_small = fig1.add_subplot(gs[1, :])

# ---------- Прямая ветвь ----------
ax_pr.plot(U_pr_V * 1000, I_pr_mA_, 'o-', color='crimson', linewidth=2, markersize=7)
ax_pr.set_xlabel('Uпр, мВ', color='crimson', fontsize=12)
ax_pr.set_ylabel('Iпр, мА', color='crimson', fontsize=12)
ax_pr.tick_params(axis='both', labelcolor='crimson')
ax_pr.set_title('Прямая ветвь ВАХ', fontsize=13)
ax_pr.grid(True, linestyle='--', alpha=0.6)

# ---------- Обратная ветвь ----------
ax_obr.plot(U_obr_V_, I_obr_uA_, 's-', color='steelblue', linewidth=2, markersize=7)
ax_obr.set_xlabel('Uобр, В', color='steelblue', fontsize=12)
ax_obr.set_ylabel('Iобр, мкА', color='steelblue', fontsize=12)
ax_obr.tick_params(axis='both', labelcolor='steelblue')
ax_obr.set_title('Обратная ветвь ВАХ', fontsize=13)
ax_obr.grid(True, linestyle='--', alpha=0.6)

# ---------- Общий (маленький) ----------
ax_all_small.plot(U_pr_dV, I_pr_mA_, 'o-', color='crimson',
                  linewidth=2, markersize=6, label='Прямая ветвь')
ax_all_small.plot(U_obr_V_, I_obr_uA_, 's-', color='steelblue',
                  linewidth=2, markersize=6, label='Обратная ветвь')
ax_all_small.spines['left'].set_position('zero')
ax_all_small.spines['bottom'].set_position('zero')
ax_all_small.spines['right'].set_color('none')
ax_all_small.spines['top'].set_color('none')
ax_all_small.set_xticks([])
ax_all_small.set_yticks([])
ax_all_small.set_xlim(-130, 20)
ax_all_small.set_ylim(-900, 260)
arrow_kw = dict(arrowstyle='-|>', color='black', lw=1.5, mutation_scale=15)
for xy in [(20, 0), (-130, 0), (0, 260), (0, -900)]:
    ax_all_small.annotate('', xy=xy, xytext=(0, 0),
                          arrowprops=arrow_kw, annotation_clip=False)
ax_all_small.text(17, -80, 'Uпр', color='red', fontsize=11, style='italic', ha='right')
ax_all_small.text(-128, -80, 'Uобр', color='red', fontsize=11, style='italic')
ax_all_small.text(1, 235, 'Iпр', color='red', fontsize=11, style='italic')
ax_all_small.text(1, -880, 'Iобр', color='red', fontsize=11, style='italic')
ax_all_small.text(-3, -60, '0', fontsize=11)
ax_all_small.grid(True, linestyle='--', alpha=0.4)
ax_all_small.legend(loc='upper right', fontsize=9)
ax_all_small.set_title('Общая ВАХ (сводка)', fontsize=13)

fig1.suptitle('Вольт-амперная характеристика диода', fontsize=15, y=0.98)
fig1.tight_layout()


# ============================================================
# ОКНО 2: общий график в отдельном квадратном окне
# ============================================================
fig2 = plt.figure(num=2, figsize=(8, 8))
ax2 = fig2.add_subplot(111)

# Рисуем обе ветви
ax2.plot(U_pr_dV, I_pr_mA_, 'o-', color='crimson',
         linewidth=2, markersize=7, label='Прямая ветвь (Iпр)')
ax2.plot(U_obr_V_, I_obr_uA_, 's-', color='steelblue',
         linewidth=2, markersize=7, label='Обратная ветвь (Iобр)')

# Оси крест-накрест через 0
ax2.spines['left'].set_position('zero')
ax2.spines['bottom'].set_position('zero')
ax2.spines['right'].set_color('none')
ax2.spines['top'].set_color('none')

ax2.set_xticks([])
ax2.set_yticks([])

# Пределы
ax2.set_xlim(-130, 20)
ax2.set_ylim(-900, 260)

# Стрелки на концах осей
arrow_kw2 = dict(arrowstyle='-|>', color='black', lw=1.8, mutation_scale=18)
ax2.annotate('', xy=(20, 0), xytext=(0, 0),
             arrowprops=arrow_kw2, annotation_clip=False)
ax2.annotate('', xy=(-130, 0), xytext=(0, 0),
             arrowprops=arrow_kw2, annotation_clip=False)
ax2.annotate('', xy=(0, 260), xytext=(0, 0),
             arrowprops=arrow_kw2, annotation_clip=False)
ax2.annotate('', xy=(0, -900), xytext=(0, 0),
             arrowprops=arrow_kw2, annotation_clip=False)

# Подписи осей
ax2.text(19, -80, 'Uпр, 0.1 В', color='red',
         fontsize=13, style='italic', ha='right')
ax2.text(-128, -80, 'Uобр, В', color='red',
         fontsize=13, style='italic')
ax2.text(1.5, 235, 'Iпр, мА', color='red',
         fontsize=13, style='italic')
ax2.text(1.5, -880, 'Iобр, мкА', color='red',
         fontsize=13, style='italic')
ax2.text(-4, -60, '0', fontsize=12)

ax2.grid(True, linestyle='--', alpha=0.5)
ax2.legend(loc='upper right', fontsize=10)
ax2.set_title('Общая ВАХ диода', fontsize=14, pad=15)

fig2.tight_layout()


# ============================================================
# ОДИН show() на оба окна
# ============================================================
plt.show()

import math
import matplotlib.pyplot as plt

def simulate():
    try:
        R=float(input("R: "))
        m=float(input("m: "))
        r=float(input("r: "))
        k=float(input("k: "))
        w=float(input("w: "))
        y0=float(input("y0: "))
        v0=float(input("v0: "))
        dt=float(input("dt: "))
        Tk=float(input("Tk: "))
    except ValueError:
        print("Ошибка: пожалуйста, вводите числовые значения.")
        return

    v=v0
    y=y0
    t=0.0

    t_val=[]
    y_val=[]
    v_val=[]


    print(f"\n{'Время (t)':<12} | {'Значение (y)':<15} | {'Скорость (v)':<15}")
    print("-" * 46)

    while t <= Tk:

        print(f"{t:<12.4f} | {y:<15.4f} | {v:<15.4f}")

        t_val.append(t)
        y_val.append(y)
        v_val.append(v)
        
        dv=(R/m*math.cos(w*t)-(r/m)*v-(k/m)*y)*dt
        dy=v*dt 
        
        v=v+dv
        y=y+dy
        
        t+=dt

    plt.figure(figsize=(10, 6))

    plt.plot(t_val, y_val, color='tab:blue', linewidth=2, label='y(t)')
    plt.plot(t_val, v_val, color='tab:orange', linewidth=2, label='v(t)')

    plt.title('поведение', fontsize=14)
    plt.xlabel('время t', fontsize=12)
    plt.ylabel('значения y и v', fontsize=12)
    plt.grid(True, linestyle='-', alpha=0.7)
    plt.legend(loc='upper left')

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    simulate()

"""Задание 3. Датчик температуры в теплице (SciPy + matplotlib)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar, root_scalar
from scipy.integrate import quad

NORM = 22.0

raw = {0: 17.5, 1: 17.0, 2: 16.6, 5: 16.2, 6: 17.0, 7: 18.9, 8: 21.0,
       12: 26.0, 13: 26.8, 14: 26.5, 15: 25.4, 17: 22.6, 18: 20.8, 19: 19.5,
       21: 18.3, 22: 17.9, 23: 17.6}
hours_known = np.array(sorted(raw))
temp_known = np.array([raw[h] for h in hours_known])

spline = CubicSpline(hours_known, temp_known)
hours_all = np.arange(24)
temp_all = spline(hours_all)
print("Температура по часам (* - восстановлено):")
for h, t in zip(hours_all, temp_all):
    print(f"  {h:02d}:00  {t:5.2f} °C {'*' if h not in raw else ''}")

bounds = (0, 23)
res_min = minimize_scalar(spline, bounds=bounds, method="bounded")
res_max = minimize_scalar(lambda x: -spline(x), bounds=bounds, method="bounded")
t_min, T_min = res_min.x, res_min.fun
t_max, T_max = res_max.x, -res_max.fun
fmt = lambda x: f"{int(x):02d}:{int(round((x % 1) * 60)):02d}"
print(f"\nМинимум: {T_min:.2f} °C в {fmt(t_min)}")
print(f"Максимум: {T_max:.2f} °C в {fmt(t_max)}")

integral, _ = quad(spline, 0, 23)
mean_temp = integral / 23
print(f"Средняя температура за день: {mean_temp:.2f} °C")

f = lambda x: spline(x) - NORM
grid = np.linspace(0, 23, 2301)
vals = f(grid)
crossings = []
for a, b, fa, fb in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]):
    if fa * fb < 0:
        r = root_scalar(f, bracket=[a, b], method="brentq")
        crossings.append(r.root)
print(f"\nПересечения отметки {NORM} °C:")
for c in crossings:
    direction = "вверх (стало жарче нормы)" if spline(c + 0.01) > NORM else "вниз (вернулось в норму)"
    print(f"  {fmt(c)} - {direction}")

x = np.linspace(0, 23, 500)
plt.figure(figsize=(11, 5.5))
plt.scatter(hours_known, temp_known, color="black", zorder=3, label="Исходные данные")
plt.plot(x, spline(x), color="tab:blue", label="Плавная кривая (CubicSpline)")
plt.scatter([t_min], [T_min], color="tab:green", s=90, zorder=4, label=f"Минимум {T_min:.1f} °C")
plt.scatter([t_max], [T_max], color="tab:red", s=90, zorder=4, label=f"Максимум {T_max:.1f} °C")
plt.axhline(NORM, color="orange", linestyle="--", label=f"Норма {NORM:.0f} °C")
plt.scatter(crossings, [NORM] * len(crossings), color="orange", marker="x", s=80, zorder=4)
plt.title("Температура в теплице за сутки")
plt.xlabel("Время, ч")
plt.ylabel("Температура, °C")
plt.xticks(range(0, 24, 2))
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("temperature.png", dpi=150)
print("\nГрафик сохранён: temperature.png")

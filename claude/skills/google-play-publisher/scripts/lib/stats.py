"""Статистика без сторонних библиотек: интервалы Уилсона и Пуассона, размер выборки."""
import math
Z = 1.96


def wilson(k, n, z=Z):
    """Доверительный интервал доли."""
    if n <= 0: return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))


def poisson(k, z=Z):
    """Интервал среднего Пуассона (Уилсон–Хилферти)."""
    lo = 0.0 if k == 0 else k * (1 - 1 / (9 * k) - z / (3 * math.sqrt(k))) ** 3
    k1 = k + 1; return (max(0.0, lo), k1 * (1 - 1 / (9 * k1) + z / (3 * math.sqrt(k1))) ** 3)


def cpi_ci(spend, installs):
    lo, hi = poisson(installs); return (spend / hi if hi else math.inf, spend / lo if lo else math.inf)


def n_prop(p, half): return math.ceil(Z * Z * p * (1 - p) / half ** 2)


def n_compare(p1, p2, power=.8):
    """Размер группы, чтобы отличить p1 от p2 (α=0.05)."""
    zb = {.8: .8416, .9: 1.2816}[power]; return math.ceil((Z + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p1 - p2) ** 2)


def power_fit(points):
    """r(t)=a·t^b по точкам удержания (день, доля). Нужно ≥3 точки."""
    pts = [(t, r) for t, r in points if t > 0 and r > 0]
    if len(pts) < 3: return None
    xs, ys = [math.log(t) for t, _ in pts], [math.log(r) for _, r in pts]; n = len(pts); mx, my = sum(xs) / n, sum(ys) / n
    sx = sum((x - mx) ** 2 for x in xs); b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sx; return math.exp(my - b * mx), b

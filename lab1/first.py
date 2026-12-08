import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button

def dft(x):
    N = len(x)
    X = np.zeros(N, dtype=complex)
    for k in range(N):
        s = 0
        for n in range(N):
            s += x[n] * np.exp(-2j * np.pi * k * n / N)
        X[k] = s
    return X

A = 6
f = 15
phi = np.pi / 10

t = np.linspace(0, 1, 10000)
y = A * np.sin(2 * np.pi * f * t + phi)

fmax = f
print(f"fmax: {fmax} Гц")

Fd = 2 * fmax
print(f"Fd_min: {Fd} Гц")

Fd = 40
td = np.arange(0, 1, 1/Fd)
yd = A * np.sin(2 * np.pi * f * td + phi)

print(f"Fd: {Fd} Гц, N: {len(yd)}")

N = len(yd)
Y = dft(yd)
fr = np.array([k * Fd / N for k in range(N)])

m = (fr >= 0) & (fr <= Fd / 2)
fp = fr[m]
Yp = np.abs(Y)[m] * (2/N)

df = Fd / N
print(f"df: {df:.2f} Гц")
print(f"float64: {N * 8} байт")
print(f"int32: {N * 4} байт")
print(f"int16: {N * 2} байт")

Fdn = Fd * 4
tdn = np.arange(0, 1, 1/Fdn)
ydn = A * np.sin(2 * np.pi * f * tdn + phi)

def q(s, b):
    mx = np.max(np.abs(s))
    lv = 2**b
    st = (2 * mx) / lv
    return np.round(s / st) * st

def e(o, qq):
    return np.mean((o - qq)**2)

yq = q(yd, 3)
Yq = dft(yq)
for b in [3, 4, 5, 6]:
    print(f"{b} бит: MSE={e(yd, q(yd, b)):.4f}")

fig, ax = plt.subplots(figsize=(10, 6))
plt.subplots_adjust(bottom=0.15)

def draw_sig():
    ax.clear()
    ax.plot(t, y)
    ax.set_title('Непрерывный сигнал')
    ax.set_xlabel('Время')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

def draw_disc():
    ax.clear()
    ax.stem(td, yd, basefmt=" ")
    ax.plot(t, y, 'r--', alpha=0.5)
    ax.set_title(f'Дискретизация (Fd={Fd} Гц)')
    ax.set_xlabel('Время')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

def draw_spec():
    ax.clear()
    ax.stem(fp, Yp)
    ax.set_title('Спектр')
    ax.set_xlabel('Частота')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

def draw_rec():
    ax.clear()
    ax.plot(td, yd, 'o-')
    ax.plot(t, y, 'r--', alpha=0.5)
    ax.set_title('Восстановление')
    ax.set_xlabel('Время')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

def draw_new():
    ax.clear()
    ax.plot(tdn, ydn, '.-')
    ax.plot(t, y, 'r--', alpha=0.5)
    ax.set_title(f'Дискретизация (Fd={Fdn} Гц)')
    ax.set_xlabel('Время')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

def draw_quant():
    ax.clear()
    ax.plot(td, yd, 'g--', alpha=0.7)
    ax.plot(td, yq, 'bo-')
    ax.set_title('Квантование (3 бит)')
    ax.set_xlabel('Время')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

def draw_qspec():
    ax.clear()
    ax.plot(fp, np.abs(Yq)[m] * (2/N), 'r.-')
    ax.plot(fp, Yp, 'b--', alpha=0.5)
    ax.set_title('Спектр квантованного сигнала (3 бит)')
    ax.set_xlabel('Частота')
    ax.set_ylabel('Амплитуда')
    ax.grid(True)

plots = [draw_sig, draw_disc, draw_spec, draw_rec, draw_new, draw_quant, draw_qspec]
idx = [0]

def update():
    plots[idx[0]]()
    fig.canvas.draw_idle()

def nxt(event):
    idx[0] = (idx[0] + 1) % len(plots)
    update()

def prv(event):
    idx[0] = (idx[0] - 1) % len(plots)
    update()

ax_n = plt.axes([0.7, 0.05, 0.1, 0.05])
ax_p = plt.axes([0.55, 0.05, 0.1, 0.05])
bn = Button(ax_n, '>')
bp = Button(ax_p, '<')
bn.on_clicked(nxt)
bp.on_clicked(prv)

update()
plt.show()
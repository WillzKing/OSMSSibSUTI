import math
import matplotlib.pyplot as plt

f_m = 1800
f_u = 1.8
bw_ul = 10e6
bw_dl = 20e6
nf_bs = 2.4
nf_ue = 6
sinr_dl = 2
sinr_ul = 4
tx_bs = 46
tx_ue = 24
g_bs = 21
mimo = 3
im = 1
pen = 15
fl = 2.9
sec = 3
area_m = 100
area_u = 4
hbs = 30
hms = 1.5

def tn(bw):
    return -174 + 10 * math.log10(bw)

def rs(nf, bw, sinr):
    return nf + tn(bw) + sinr

def mapl(tx, fl, g, mimo, rs, im, pen):
    return tx - fl + g + mimo - rs - im - pen

rxs_ue = rs(nf_ue, bw_dl, sinr_dl)
rxs_bs = rs(nf_bs, bw_ul, sinr_ul)

mapl_dl = mapl(tx_bs, fl, g_bs, mimo, rxs_ue, im, pen)
mapl_ul = mapl(tx_ue, fl, g_bs, mimo, rxs_bs, im, pen)

def cost231(d):
    if f_m < 1500:
        A = 69.55
        B = 26.16
    else:
        A = 46.3
        B = 33.9
    a = 3.2 * (math.log10(11.75 * hms))**2 - 4.97
    if d >= 1:
        s = 44.9 - 6.55 * math.log10(f_m)
    else:
        s = (47.88 + 13.9 * math.log10(f_m) - 13.9 * math.log10(hbs)) / math.log10(50)
    lc = 0
    return A + B * math.log10(f_m) - 13.82 * math.log10(hbs) - a + s * math.log10(d) + lc

def uminlos(d):
    return 26 * math.log10(f_u) + 22.7 + 36.7 * math.log10(d)

def fspm(d):
    c = 3e8
    return 20 * math.log10(4 * math.pi * d * f_u * 1e9 / c)

def find_d(func, mapl, start, step, dmax):
    d = start
    while d < dmax:
        if func(d) >= mapl:
            return d
        d += step
    return dmax

print("Чувствительность приемника UE (RxSens UE):", round(rxs_ue, 2), "дБм")
print("Чувствительность приемника BS (RxSens BS):", round(rxs_bs, 2), "дБм")
print("Максимально допустимые потери в DL (MAPL DL):", round(mapl_dl, 2), "дБ")
print("Максимально допустимые потери в UL (MAPL UL):", round(mapl_ul, 2), "дБ")

d_dl_m = find_d(cost231, mapl_dl, 0.1, 0.1, 100)
d_ul_m = find_d(cost231, mapl_ul, 0.1, 0.1, 100)
r_m = min(d_dl_m, d_ul_m)
a_m = 1.95 * r_m**2 * sec
n_m = math.ceil(area_m / a_m)

print("\n--- Макросоты (COST231) ---")
print("Радиус в DL (d DL):", round(d_dl_m, 2), "км")
print("Радиус в UL (d UL):", round(d_ul_m, 2), "км")
print("Радиус соты (r):", round(r_m, 2), "км")
print("Площадь одной соты:", round(a_m, 3), "кв. км")
print("Количество базовых станций (сайтов):", n_m)

d_dl_u = find_d(uminlos, mapl_dl, 0.1, 0.1, 5000)
d_ul_u = find_d(uminlos, mapl_ul, 0.1, 0.1, 5000)
r_u = min(d_dl_u, d_ul_u)
a_u = 1.95 * r_u**2 * sec / 1e6
n_u = math.ceil(area_u / a_u)

print("\n--- Микро/фемтосоты (UMiNLOS) ---")
print("Радиус в DL (d DL):", round(d_dl_u, 2), "м")
print("Радиус в UL (d UL):", round(d_ul_u, 2), "м")
print("Радиус соты (r):", round(r_u, 2), "м")
print("Площадь одной соты:", round(a_u, 4), "кв. км")
print("Количество базовых станций (сайтов):", n_u)

d1 = []
p1 = []
d2 = []
p2 = []
d3 = []
p3 = []

d = 0.1
while d < 100:
    d1.append(d)
    p1.append(cost231(d))
    d += 0.5

d = 0.5
while d < 5000:
    d2.append(d)
    p2.append(uminlos(d))
    d3.append(d)
    p3.append(fspm(d))
    d += 0.5

plt.figure()
plt.plot(d1, p1, label='PL (COST231)')
plt.axhline(mapl_dl, color='g', linestyle='--', label='MAPL DL')
plt.axhline(mapl_ul, color='b', linestyle='-.', label='MAPL UL')
plt.axvline(d_dl_m, color='g', linestyle=':', label='d DL (макро)')
plt.axvline(d_ul_m, color='b', linestyle=':', label='d UL (макро)')
plt.grid()
plt.xlabel('Расстояние между приемником и передатчиком, км')
plt.ylabel('Потери сигнала PL, дБ')
plt.title('Зависимость PL от расстояния (макросоты, COST231)')
plt.legend()
plt.show()

plt.figure()
plt.plot(d2, p2, label='PL (UMiNLOS)')
plt.plot(d3, p3, label='PL (FSPM)')
plt.axhline(mapl_dl, color='g', linestyle='--', label='MAPL DL')
plt.axhline(mapl_ul, color='b', linestyle='-.', label='MAPL UL')
plt.axvline(d_dl_u, color='g', linestyle=':', label='d DL (микро)')
plt.axvline(d_ul_u, color='b', linestyle=':', label='d UL (микро)')
plt.grid()
plt.xlabel('Расстояние между приемником и передатчиком, м')
plt.ylabel('Потери сигнала PL, дБ')
plt.title('Зависимость PL от расстояния (микро/фемтосоты, UMiNLOS и FSPM)')
plt.legend()
plt.show()
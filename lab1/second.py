import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from scipy.io import wavfile
from scipy.signal import resample_poly
import sounddevice as sd

try:
    fs, yv = wavfile.read('voice.wav')
    if len(yv.shape) > 1:
        yv = yv[:, 0]
    if yv.dtype == np.int16:
        yv = yv / 32768.0

    print(f"fs: {fs} Гц")

    dur = len(yv) / fs
    print(f"Длительность: {dur:.2f} сек, N: {len(yv)}")
    print(f"Расчетная Fs: {len(yv) / dur:.0f} Гц")

    dec = 10
    ydw = resample_poly(yv, 1, dec)
    fsn = fs // dec

    print(f"Fs после: {fsn} Гц")

    Yv = np.fft.fft(yv)
    frv = np.fft.fftfreq(len(yv), 1 / fs)

    Ydw = np.fft.fft(ydw)
    frdw = np.fft.fftfreq(len(ydw), 1 / fsn)

    fig, ax = plt.subplots(figsize=(12, 6))
    plt.subplots_adjust(bottom=0.2)


    def draw_orig():
        ax.clear()
        ax.plot(frv[frv >= 0], np.abs(Yv)[frv >= 0])
        ax.set_title('Оригинал')
        ax.set_xlabel('Частота')
        ax.set_ylabel('Амплитуда')
        ax.set_xlim(0, fs / 2)


    def draw_down():
        ax.clear()
        ax.plot(frdw[frdw >= 0], np.abs(Ydw)[frdw >= 0], color='orange')
        ax.set_title('Прореженный')
        ax.set_xlabel('Частота')
        ax.set_ylabel('Амплитуда')
        ax.set_xlim(0, fsn / 2)


    def draw_wave():
        ax.clear()
        ax.plot(ydw)
        ax.set_title(f'Fs={fsn} Гц')
        ax.set_xlabel('Отсчеты')
        ax.set_ylabel('Амплитуда')


    plots = [draw_orig, draw_down, draw_wave]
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


    def play_orig(event):
        sd.stop()
        sd.play(yv, fs)


    def play_down(event):
        sd.stop()
        sd.play(ydw, fsn)


    def stop_all(event):
        sd.stop()


    ax_n = plt.axes([0.75, 0.05, 0.08, 0.05])
    ax_p = plt.axes([0.65, 0.05, 0.08, 0.05])
    ax_o = plt.axes([0.35, 0.05, 0.08, 0.05])
    ax_d = plt.axes([0.45, 0.05, 0.08, 0.05])
    ax_s = plt.axes([0.55, 0.05, 0.08, 0.05])

    bn = Button(ax_n, '>')
    bp = Button(ax_p, '<')
    bo = Button(ax_o, 'Orig')
    bd = Button(ax_d, 'Down')
    bs = Button(ax_s, 'Stop')

    bn.on_clicked(nxt)
    bp.on_clicked(prv)
    bo.on_clicked(play_orig)
    bd.on_clicked(play_down)
    bs.on_clicked(stop_all)

    update()
    plt.show()

except FileNotFoundError:
    print("Файл не найден")
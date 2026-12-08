import pygame
import numpy as np
import matplotlib.pyplot as plt

pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

W, H = 800, 500
scr = pygame.display.set_mode((W, H))
pygame.display.set_caption('Пианино')

fs = 44100
dur = 0.5

keys = [
    (pygame.K_1, 261.63, '1'),
    (pygame.K_2, 293.66, '2'),
    (pygame.K_3, 329.63, '3'),
    (pygame.K_4, 349.23, '4'),
    (pygame.K_5, 392.00, '5'),
    (pygame.K_6, 440.00, '6'),
    (pygame.K_7, 493.88, '7'),
]


def gen(freqs):
    base_f = min(freqs) if freqs else 261.63
    n_per = int(round(fs / base_f))
    n_samp = int(fs * dur)
    n_samp = (n_samp // n_per) * n_per
    t = np.linspace(0, n_samp / fs, n_samp, False)
    wave = np.zeros_like(t)
    for f in freqs:
        wave += np.sin(2 * np.pi * f * t)
    if len(freqs) > 1:
        wave /= len(freqs)
    wave_i = (wave * 32767).astype(np.int16)
    wave_i = np.column_stack((wave_i, wave_i))
    return pygame.sndarray.make_sound(wave_i), wave


font = pygame.font.SysFont(None, 48)
font_s = pygame.font.SysFont(None, 36)

ch = pygame.mixer.Channel(0)
active = set()
cur = ''

plt.ion()
fig, ax = plt.subplots(figsize=(8, 3))
plt.subplots_adjust(bottom=0.2)
fig.canvas.manager.set_window_title('Сигнал')
line, = ax.plot([], [])
ax.set_xlim(0, dur)
ax.set_ylim(-1.1, 1.1)
ax.set_title('Сигнал')
ax.set_xlabel('Время')
ax.set_ylabel('Амплитуда')
ax.grid(True)
fig.show()


def upd(wave=None):
    if wave is None or len(wave) == 0:
        line.set_data([], [])
        ax.set_title('Сигнал: тишина')
    else:
        x = np.linspace(0, dur, len(wave))
        line.set_data(x, wave)
        names = [n for k, f, n in keys if f in active]
        ax.set_title('Сигнал: ' + ', '.join(names))
    fig.canvas.draw_idle()
    fig.canvas.flush_events()


running = True
while running:
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
        if ev.type == pygame.KEYDOWN:
            for k, f, n in keys:
                if ev.key == k and f not in active:
                    active.add(f)
                    cur = n
                    ch.stop()
                    if active:
                        snd, wv = gen(list(active))
                        ch.play(snd, loops=-1)
                        upd(wv)
                    break
        if ev.type == pygame.KEYUP:
            for k, f, n in keys:
                if ev.key == k:
                    active.discard(f)
                    ch.stop()
                    if active:
                        snd, wv = gen(list(active))
                        ch.play(snd, loops=-1)
                        upd(wv)
                    else:
                        upd()
                    break

    scr.fill((255, 255, 255))

    for i, (k, f, n) in enumerate(keys):
        x = 40 + i * 105
        y = 50
        w = 80
        h = 120

        color = (200, 200, 200)
        if pygame.key.get_pressed()[k]:
            color = (100, 100, 255)

        pygame.draw.rect(scr, color, (x, y, w, h))
        pygame.draw.rect(scr, (0, 0, 0), (x, y, w, h), 2)

        text = font.render(n, True, (0, 0, 0))
        scr.blit(text, (x + 30, y + 50))

        text_f = font_s.render(f'{f:.0f}Hz', True, (50, 50, 50))
        scr.blit(text_f, (x + 15, y + 110))

    if cur:
        text_cur = font.render(f'Нота: {cur}', True, (200, 0, 0))
        scr.blit(text_cur, (40, 10))

    pygame.display.flip()

    plt.pause(0.001)

pygame.quit()
plt.close(fig)
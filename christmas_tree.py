import tkinter as tk
import numpy as np
from numpy import sin, cos, exp, pi
from PIL import Image, ImageDraw, ImageFont, ImageTk
from time import perf_counter

N = 720
rng = np.random.default_rng(7)

x, y = np.meshgrid(
    np.linspace(-0.5, 0.5, 360),
    np.linspace(0, 1, 360)
)

x = x.astype('float32')
y = y.astype('float32')

# ASCII texture
mask = Image.new("L", (N, N), 101)
pen = ImageDraw.Draw(mask)
font = ImageFont.load_default(size=8)

for j in range(0, N, 8):
    for i in range(0, N, 5):
        pen.text(
            (i, j-2),
            rng.choice(list("01:*+x|/")),
            255,
            font
        )

texture = np.asarray(
    mask, dtype='f'
)[:, :, None] / 164

stars = (rng.random(x.shape) ** 180).astype('f')


def glow(d, w):
    return exp(-(d / w) ** 2)


def frame(t):

    p = 2 * pi * t / 12

    # Starry sky
    sky = stars * (120 + 80 * sin(2*p + 370*x))

    light = (
        sky[..., None] * [0.8, 0.9, 1.]
        + [2, 3, 9]
    )

    # Flowing aurora tree
    for k in reversed(range(6)):

        w = .085 + k * .049
        h = .20 + k * .10

        u = x / w

        a = 9*u + k + p

        edge = (
            h
            + .047 * abs(u)**1.6
            + .012 * sin(a)
            + .005 * sin(3*a)
        )

        d = edge - y

        v = u / np.maximum(
            .12, 1 - d / (.12 + k*.022)
        )

        rays = (
            .64
            + .22 * cos(16*v + p)
            + .13 * sin(47*v - p)
            + .1 * sin(95*v)
        )

        fade = glow(v, .96) * np.clip(
            (1.14 - abs(u)) * 7, 0, 1
        )

        body = glow(
            d, .08 + .014*k
        ) * np.clip(1 + d/.025, 0, 1)

        power = fade * (
            rays * body
            + .86 * glow(d, .009)
            + .23 * glow(d, .032)
        )

        pink = .5 + .5 * sin(
            2.6*u + .52*k + p
        )

        color = np.stack([
            20 + 218*pink,
            246 - 189*pink,
            154 + 58*pink
        ], axis=2)

        light += power[..., None] * color

    # Rotating golden spiral
    z = np.linspace(0, 1, 500)

    angle = 10*pi*z + p

    col = (
        (.5 + (.012 + .303*z)
         * sin(angle)) * 359
    ).astype(int)

    row = (
        (.126 + .59*z
         + .037*z*cos(angle)) * 359
    ).astype(int)

    lights = np.zeros_like(x)

    lights[row, col] = (
        (1 + cos(angle))
        * (.3 + sin(190*z + 2*p)**8)
    )

    halo = sum(
        np.roll(lights, i, axis)
        for i in range(-3, 4)
        for axis in (0, 1)
    )

    light += (
        lights + .11*halo
    )[..., None] * [255, 202, 122]

    # Glowing star
    b = y - .104
    r = np.hypot(x, b)

    star = (
        glow(r, .028)
        + glow(x, .003) * glow(b, .066)
        + glow(b, .003) * glow(x, .048)
    )

    light += (
        star[..., None]
        * [310, 240, 143]
        * (1 + .17*sin(3*p))
    )

    # Water reflection
    for i in range(290, 360):

        shift = int(
            5*sin(i*31 + 2*p)
            + 3*cos(i*5 - p)
        )

        light[i] = np.roll(
            light[288 - 2*(i-290)],
            shift,
            axis=0
        ) * (.31 + .18*sin(i*47 + p))

    light += glow(
        y - .805, .003
    )[..., None] * [18, 40, 60]

    # Apply ASCII texture
    img = Image.fromarray(
        light.clip(0, 255).astype('uint8')
    ).resize((N, N))

    return Image.fromarray(
        (np.asarray(img) * texture)
        .clip(0, 255)
        .astype('uint8')
    )


# Animation window
root = tk.Tk()
root.title("Evergreen")

screen = tk.Label(root, bd=0)
screen.pack()

start = perf_counter()


def animate():

    screen.image = ImageTk.PhotoImage(
        frame(perf_counter() - start)
    )

    screen.config(image=screen.image)

    root.after(10, animate)


root.bind("<Escape>", lambda e: root.destroy())

animate()
root.mainloop()

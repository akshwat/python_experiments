import tkinter as tk
import numpy as np
from PIL import Image, ImageTk
import time

root = tk.Tk()
root.title("Aurora Borealis")
root.configure(bg="black")

width, height = 800, 700

label = tk.Label(root, bg="black")
label.pack()

x, y = np.meshgrid(
    np.linspace(0, 1, width),
    np.linspace(0, 1, height)
)

stars = np.random.random((height, width)) > 0.999


def aurora():
    t = time.time() * 0.5

    wave1 = (
        0.35
        + 0.25 * np.sin(4 * x + t)
        + 0.08 * np.sin(12 * x + t)
    )

    wave2 = (
        0.55
        + 0.20 * np.cos(5 * x + t)
        + 0.06 * np.sin(15 * x - t)
    )

    green = np.exp(-((y - wave1) ** 2) / 0.025)
    pink = np.exp(-((y - wave2) ** 2) / 0.018)

    rays = 0.75 + 0.25 * np.sin(
        200 * x + 4 * np.sin(8 * y + t)
    )

    green *= rays
    pink *= rays

    red = 35 * green + 240 * pink
    blue = 170 * green + 220 * pink
    green_channel = 255 * green + 50 * pink

    frame = np.stack(
        [red, green_channel, blue], axis=2
    )

    frame[stars] = [255, 255, 255]

    frame = np.clip(frame, 0, 255).astype(np.uint8)

    image = Image.fromarray(frame)
    photo = ImageTk.PhotoImage(image)

    label.config(image=photo)
    label.image = photo

    root.after(30, aurora)


aurora()

root.bind("<Escape>", lambda e: root.destroy())
root.mainloop()

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame
import random
import time
import tkinter as tk

score = 0
rockets = []
sparks = []
snowflakes = []
last_sound = 0
special_until = 0

colors = ["#FC7373", "#F8EF68", "#FFB3F0",
          "#67F567", "#BDE0FE", "#816CF7"]


def explode(x, y):
    global score, last_sound, special_until

    score += 1
    canvas.itemconfig(score_text, text=f"Салютов: {score}")

    color = random.sample(colors, 3)

    for _ in range(45):
        r = random.randint(2, 5)
        spark = canvas.create_oval(x - r, y - r, x + r, y + r,
                                   fill=random.choice(color), outline="")
        sparks.append([spark,
                       random.uniform(-8, 8),
                       random.uniform(-8, 8),
                       random.randint(20, 35)])

    if score == 67:
        special_until = time.time() + 3
        channel = special.play()
        root.after(2000, channel.fadeout, 1000)
        text = canvas.create_text(width // 2, height // 2, text="67",
                                  font=("Arial", 160, "bold"), fill="white")
        root.after(3000, lambda: canvas.delete(text))
    elif time.time() >= special_until and time.time() - last_sound > 0.9:
        boom.play()
        last_sound = time.time()


def left_mouse(event):
    if len(rockets) >= 10:
        return
    rocket_id = canvas.create_image(event.x, height - 50, image=rocket)
    rockets.append([rocket_id, event.y])


def move_aim(event):
    global aim_x, aim_y
    canvas.move("aim", event.x - aim_x, event.y - aim_y)
    aim_x = event.x
    aim_y = event.y
    canvas.itemconfig("aim", state="normal")
    canvas.tag_raise("aim")


def hide_aim(event):
    canvas.itemconfig("aim", state="hidden")


def animate():
    for item in rockets[:]:
        canvas.move(item[0], 0, -12)
        if canvas.coords(item[0])[1] <= item[1]:
            x, y = canvas.coords(item[0])
            canvas.delete(item[0])
            rockets.remove(item)
            explode(x, y)

    for item in sparks[:]:
        canvas.move(item[0], item[1], item[2])
        item[2] += 0.35
        item[3] -= 1
        if item[3] <= 0:
            canvas.delete(item[0])
            sparks.remove(item)

    for flake in snowflakes:
        canvas.move(flake[0], flake[1], flake[2])
        x, y = canvas.coords(flake[0])[:2]
        if y > height + 15:
            canvas.move(flake[0], random.randint(0, width) - x, -height - 40)

    root.after(30, animate)


root = tk.Tk()
root.title("Салют")
root.resizable(False, False)

pygame.mixer.init()
boom = pygame.mixer.Sound("sound/firework_explosion.mp3")
special = pygame.mixer.Sound("sound/Gazan_67_short.mp3")

background = tk.PhotoImage(file="img/background.png")
width = background.width()
height = background.height()

canvas = tk.Canvas(root, width=width, height=height, highlightthickness=0)
canvas.pack()
canvas.create_image(0, 0, image=background, anchor=tk.NW)

snow_images = [tk.PhotoImage(file="img/snow.png").subsample(k, k)
               for k in (30, 40, 50)]

for _ in range(50):
    x = random.randint(0, width)
    y = random.randint(0, height)
    flake = canvas.create_image(x, y, image=random.choice(snow_images))
    snowflakes.append([flake, random.uniform(-0.8, 0.8),
                       random.uniform(1, 3)])

rocket = tk.PhotoImage(file="img/firework.png").subsample(3, 3)

score_text = canvas.create_text(24, 20, text="Салютов: 0",
                                font=("Arial", 24, "bold"),
                                fill="white", anchor=tk.NW)

canvas.create_text(width // 2, 18, text="САЛЮТ",
                   font=("Arial", 44, "bold"),
                   fill="white", anchor=tk.N)

canvas.create_text(width // 2, height - 16,
                   text="Кликай по небу и запускай салют!",
                   font=("Arial", 20, "bold"),
                   fill="white", anchor=tk.S)

aim_x = width // 2
aim_y = height // 2

aim = tk.PhotoImage(file="img/aim_cut.png")
canvas.create_image(aim_x, aim_y, image=aim, tags="aim")

canvas.config(cursor="none")
canvas.bind("<Motion>", move_aim)
canvas.bind("<Leave>", hide_aim)
canvas.bind("<Button-1>", left_mouse)
animate()
root.mainloop()

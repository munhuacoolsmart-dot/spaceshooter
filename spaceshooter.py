import turtle
import random
import time
import os

# --- 1. ENGINE & FILE I/O ---
screen = turtle.Screen()
screen.setup(600, 800)
screen.bgcolor("#0b0d17")
screen.title("Starship Commander: Delta Force")
screen.tracer(0)

def load_high_score():
    if os.path.exists("space_high_score.txt"):
        with open("space_high_score.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

# Game State
ship_stats = {"bullet_speed": 15, "fire_rate": 0.4, "double_shot": False, "shield_active": False}
score = 0
high_score = load_high_score()
last_shot_time = 0
game_on = True
MAX_BOSS_HEALTH = 50

# Object Lists
bullets, enemies, enemy_bullets, particles = [], [], [], []

# --- 2. THE ACTORS ---
player = turtle.Turtle(shape="triangle")
player.color("#00f5d4"); player.penup(); player.setheading(90); player.goto(0, -350)

shield = turtle.Turtle(shape="circle")
shield.color("#00bbf9"); shield.shapesize(4, 4); shield.penup(); shield.hideturtle()

# UI Pens
ui = turtle.Turtle(); ui.hideturtle(); ui.penup(); ui.color("white")
hb_pen = turtle.Turtle(); hb_pen.hideturtle(); hb_pen.penup(); hb_pen.pensize(15)

# Particle Pool (For Juiciness)
for _ in range(15):
    p = turtle.Turtle(shape="circle"); p.shapesize(0.1, 0.1); p.penup(); p.hideturtle()
    p.active = False; particles.append(p)

# --- 3. BOSS CLASS ---
class Boss(turtle.Turtle):
    def __init__(self):
        super().__init__(shape="square")
        self.shapesize(5, 10); self.color("#7209b7"); self.penup(); self.goto(0, 500)
        self.health = MAX_BOSS_HEALTH; self.direction = 1; self.active = False

    def move(self):
        if self.active:
            if self.ycor() > 250: self.sety(self.ycor() - 1)
            self.setx(self.xcor() + (self.direction * 3))
            if abs(self.xcor()) > 220: self.direction *= -1
            if random.random
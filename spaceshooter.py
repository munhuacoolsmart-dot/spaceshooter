import turtle
import random
import time
import os
import pygame  # For Professional Audio

# --- 1. ENGINE & AUDIO SETUP ---
pygame.mixer.init()
screen = turtle.Screen()
screen.setup(600, 800)
screen.bgcolor("#0b0d17")
screen.title("Starship Commander: Delta Force")
screen.tracer(0)

# Optional: Load your .wav files here
# laser_snd = pygame.mixer.Sound("laser.wav")
# expl_snd = pygame.mixer.Sound("explosion.wav")

def load_high_score():
    if os.path.exists("space_high_score.txt"):
        with open("space_high_score.txt", "r") as f:
            try: return int(f.read())
            except: return 0
    return 0

# Game State
ship_stats = {"bullet_speed": 16, "fire_rate": 0.35, "double_shot": False, "shield_active": False}
score = 0
bombs = 1
high_score = load_high_score()
last_shot_time = 0
game_on = True
MAX_BOSS_HEALTH = 60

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

for _ in range(25):
    p = turtle.Turtle(shape="circle"); p.shapesize(0.1, 0.1); p.penup(); p.hideturtle()
    p.active = False; p.speed_val = 0; particles.append(p)

# --- 3. BOSS CLASS ---
class Boss(turtle.Turtle):
    def __init__(self):
        super().__init__(shape="square")
        self.shapesize(5, 10); self.color("#7209b7"); self.penup(); self.goto(0, 500)
        self.health = MAX_BOSS_HEALTH; self.direction = 1; self.active = False

    def move(self):
        if self.active:
            if self.ycor() > 250: self.sety(self.ycor() - 1.5)
            self.setx(self.xcor() + (self.direction * 4))
            if abs(self.xcor()) > 220: self.direction *= -1
            if random.random() < 0.06: self.shoot()

    def shoot(self):
        eb = turtle.Turtle(shape="circle"); eb.color("#f72585"); eb.shapesize(0.8, 0.8)
        eb.penup(); eb.goto(self.xcor(), self.ycor() - 40); enemy_bullets.append(eb)

boss_obj = Boss()

# --- 4. COMBAT FUNCTIONS ---
def make_explosion(x, y, color):
    count = 0
    # expl_snd.play() # Uncomment if you have the file
    for p in particles:
        if not p.active and count < 6:
            p.goto(x, y); p.color(color); p.active = True; p.showturtle()
            p.setheading(random.randint(0, 360)); p.speed_val = random.randint(6, 14)
            count += 1

def fire_bullet():
    global last_shot_time
    if time.time() - last_shot_time < ship_stats["fire_rate"]: return
    last_shot_time = time.time()
    # laser_snd.play() # Uncomment if you have the file
    offsets = [-18, 18] if ship_stats["double_shot"] else [0]
    for off in offsets:
        b = turtle.Turtle(shape="square"); b.shapesize(0.6, 0.2); b.color("#fee440")
        b.penup(); b.goto(player.xcor() + off, player.ycor() + 25); bullets.append(b)

def use_bomb():
    global bombs, score
    if bombs > 0:
        bombs -= 1
        screen.bgcolor("white")
        for e in enemies[:]:
            make_explosion(e.xcor(), e.ycor(), "#ff0055")
            e.hideturtle(); enemies.remove(e); score += 10
        for eb in enemy_bullets[:]:
            eb.hideturtle(); enemy_bullets.remove(eb)
        if boss_obj.active: boss_obj.health -= 8
        screen.update(); time.sleep(0.1); screen.bgcolor("#0b0d17")

def open_shop():
    global score, bombs
    choice = screen.textinput("ARMORY", f"Credits: {score}\n1: Double Shot (600)\n2: Shield (400)\n3: Buy Bomb (300)")
    if choice == "1" and score >= 600: score -= 600; ship_stats["double_shot"] = True
    elif choice == "2" and score >= 400: score -= 400; ship_stats["shield_active"] = True; shield.showturtle()
    elif choice == "3" and score >= 300: score -= 300; bombs += 1

# --- 5. MAIN LOOP ---
screen.listen()
screen.onkeypress(lambda: player.setx(player.xcor()-30), "Left")
screen.onkeypress(lambda: player.setx(player.xcor()+30), "Right")
screen.onkeypress(fire_bullet, "space")
screen.onkeypress(use_bomb, "b")
screen.onkeypress(open_shop, "s")

while game_on:
    ui.clear(); ui.goto(-280, 360)
    ui.write(f"SCORE: {score}  HI: {high_score}  BOMBS: {bombs}", font=("Courier", 16, "bold"))
    
    if ship_stats["shield_active"]: shield.goto(player.xcor(), player.ycor())
    
    for p in particles:
        if p.active:
            p.forward(p.speed_val); p.speed_val *= 0.85
            if p.speed_val < 0.5: p.active = False; p.hideturtle()

    if score >= 1500 and not boss_obj.active:
        boss_obj.active = True; [e.hideturtle() for e in enemies]; enemies.clear()

    if boss_obj.active:
        boss_obj.move()
        ratio = max(0, boss_obj.health / MAX_BOSS_HEALTH)
        hb_pen.clear(); hb_pen.goto(-200, 330); hb_pen.color("#333"); hb_pen.pendown(); hb_pen.forward(400)
        hb_pen.penup(); hb_pen.goto(-200, 330); hb_pen.color("#00f5d4" if ratio > 0.4 else "#ff0055")
        hb_pen.pendown(); hb_pen.forward(400 * ratio); hb_pen.penup()

    if not boss_obj.active and random.random() < 0.05:
        e = turtle.Turtle(shape="circle"); e.color("#ff0055"); e.penup()
        e.goto(random.randint(-260, 260), 400); enemies.append(e)

    for b in bullets[:]:
        b.sety(b.ycor() + ship_stats["bullet_speed"])
        if b.ycor() > 400: b.hideturtle(); bullets.remove(b)
        elif boss_obj.active and b.distance(boss_obj) < 60:
            boss_obj.health -= 1; b.hideturtle(); bullets.remove(b)
            make_explosion(b.xcor(), b.ycor(), "#fee440")
            if boss_obj.health <= 0: 
                boss_obj.active = False; boss_obj.hideturtle(); score += 5000; hb_pen.clear()

    for e in enemies[:]:
        e.sety(e.ycor() - 6)
        if e.distance(player) < 35:
            if ship_stats["shield_active"]: ship_stats["shield_active"] = False; shield.hideturtle(); e.hideturtle(); enemies.remove(e)
            else: game_on = False
        for b in bullets[:]:
            if b.distance(e) < 30:
                score += 50; make_explosion(e.xcor(), e.ycor(), "#ff0055")
                e.hideturtle(); enemies.remove(e); b.hideturtle(); bullets.remove(b); break

    for eb in enemy_bullets[:]:
        eb.sety(eb.ycor() - 12)
        if eb.distance(player) < 35:
            if ship_stats["shield_active"]: ship_stats["shield_active"] = False; shield.hideturtle(); eb.hideturtle(); enemy_bullets.remove(eb)
            else: game_on = False
        elif eb.ycor() < -400: eb.hideturtle(); enemy_bullets.remove(eb)

    screen.update(); time.sleep(0.015)

# --- 6. SAVE & EXIT ---
if score > high_score:
    with open("space_high_score.txt", "w") as f: f.write(str(score))

ui.goto(0, 0); ui.color("red")
ui.write("MISSION COMPLETE" if boss_obj.health <= 0 else "GAME OVER", align="center", font=("Courier", 36, "bold"))
screen.update(); time.sleep(2); screen.exitonclick()

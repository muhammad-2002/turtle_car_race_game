"""
Car Racing Game — Python turtle, smooth free-roam controls + richer visuals
=============================================================================
Drive freely across the road (not locked to lanes), dodge oncoming traffic,
weave past scenery, and rack up your best distance.

CONTROLS
    Hold Left Arrow   -> steer left   (smooth, continuous)
    Hold Right Arrow  -> steer right  (smooth, continuous)
    R                 -> restart after crash
    Q / Esc            -> quit

RUN
    python car_racing_game.py
"""

import turtle
import random
import math

# ----------------------------------------------------------------------
# SCREEN
# ----------------------------------------------------------------------
WIDTH, HEIGHT = 560, 760
ROAD_LEFT, ROAD_RIGHT = -160, 160
CAR_HALF_W = 17

screen = turtle.Screen()
screen.title("Turtle Car Racing")
screen.setup(width=WIDTH, height=HEIGHT)
screen.bgcolor("#1b1f23")
screen.tracer(0)

# ----------------------------------------------------------------------
# BACKGROUND / ROAD RENDERING
# ----------------------------------------------------------------------
bg_pen = turtle.Turtle()
bg_pen.hideturtle()
bg_pen.speed(0)
bg_pen.penup()


def draw_rect(pen, x, y, w, h, color):
    pen.goto(x, y)
    pen.setheading(0)
    pen.fillcolor(color)
    pen.pendown()
    pen.begin_fill()
    for _ in range(2):
        pen.forward(w)
        pen.right(90)
        pen.forward(h)
        pen.right(90)
    pen.end_fill()
    pen.penup()


lane_offset = 0     # animates dashed center lines
tree_offset = 0      # animates roadside scenery
TREES = []
for side in (-1, 1):
    for i in range(5):
        TREES.append({"x": side * (220 + random.randint(-15, 15)),
                      "y": HEIGHT / 2 - i * 170,
                      "kind": random.choice(["tree", "bush", "rock"])})


def draw_tree(x, y, kind):
    if y < -HEIGHT / 2 - 40 or y > HEIGHT / 2 + 40:
        return
    if kind == "tree":
        # trunk
        draw_rect(bg_pen, x - 3, y - 10, 6, 18, "#5c4033")
        # canopy (layered circles via stamps using a dot)
        bg_pen.goto(x, y + 14)
        bg_pen.dot(34, "#2d6a4f")
        bg_pen.goto(x - 8, y + 6)
        bg_pen.dot(22, "#40916c")
    elif kind == "bush":
        bg_pen.goto(x, y)
        bg_pen.dot(26, "#40916c")
        bg_pen.goto(x + 8, y + 4)
        bg_pen.dot(16, "#52b788")
    else:  # rock
        bg_pen.goto(x, y)
        bg_pen.dot(18, "#6c757d")
        bg_pen.goto(x + 5, y + 3)
        bg_pen.dot(10, "#adb5bd")


def draw_scene():
    bg_pen.clear()

    # grass either side of the road
    draw_rect(bg_pen, -WIDTH / 2, HEIGHT / 2, WIDTH / 2 + ROAD_LEFT, HEIGHT, "#264d29")
    draw_rect(bg_pen, ROAD_RIGHT, HEIGHT / 2, WIDTH / 2 - ROAD_RIGHT, HEIGHT, "#264d29")

    # roadside scenery (parallax, scrolling)
    for t in TREES:
        y = t["y"] + tree_offset
        while y > HEIGHT / 2 + 40:
            y -= 850
        while y < -HEIGHT / 2 - 40:
            y += 850
        draw_tree(t["x"], y, t["kind"])

    # road surface with subtle texture strips
    draw_rect(bg_pen, ROAD_LEFT, HEIGHT / 2, ROAD_RIGHT - ROAD_LEFT, HEIGHT, "#3a3a3a")
    for i in range(0, HEIGHT, 40):
        shade = "#3f3f3f" if (i // 40) % 2 == 0 else "#363636"
        draw_rect(bg_pen, ROAD_LEFT, HEIGHT / 2 - i, ROAD_RIGHT - ROAD_LEFT, 20, shade)

    # rumble strips (red/white) along both edges
    strip_w = 10
    for x0 in (ROAD_LEFT - strip_w, ROAD_RIGHT):
        y = HEIGHT / 2 + lane_offset
        toggle = True
        while y > -HEIGHT / 2 - 30:
            draw_rect(bg_pen, x0, y, strip_w, 15, "#e63946" if toggle else "white")
            y -= 15
            toggle = not toggle

    # dashed center lane markers (double lane look)
    for lx in (-55, 55):
        y = HEIGHT / 2 + lane_offset
        while y > -HEIGHT / 2 - 30:
            draw_rect(bg_pen, lx - 3, y, 6, 26, "#f1c40f")
            y -= 46


# ----------------------------------------------------------------------
# CAR SHAPES — layered compound polygons for a more finished look
# ----------------------------------------------------------------------
def make_car_shape(name, body, accent, window="#bde0fe"):
    car = turtle.Shape("compound")

    shadow = ((-16, -33), (16, -33), (16, 31), (-16, 31))
    car.addcomponent(shadow, "#000000", "")

    body_poly = ((-15, -31), (-15, 14), (-11, 24), (-6, 29), (6, 29),
                 (11, 24), (15, 14), (15, -31))
    car.addcomponent(body_poly, body, "#111111")

    hood_accent = ((-15, -31), (15, -31), (13, -18), (-13, -18))
    car.addcomponent(hood_accent, accent, "")

    windshield = ((-9, 3), (-9, 16), (9, 16), (9, 3))
    car.addcomponent(windshield, window, "#111111")

    rear_window = ((-8, 20), (-8, 26), (8, 26), (8, 20))
    car.addcomponent(rear_window, window, "#111111")

    headlight_l = ((-14, -31), (-9, -31), (-9, -26), (-14, -26))
    headlight_r = ((14, -31), (9, -31), (9, -26), (14, -26))
    car.addcomponent(headlight_l, "#fff3b0", "")
    car.addcomponent(headlight_r, "#fff3b0", "")

    taillight_l = ((-13, 27), (-8, 27), (-8, 30), (-13, 30))
    taillight_r = ((13, 27), (8, 27), (8, 30), (13, 30))
    car.addcomponent(taillight_l, "#e63946", "")
    car.addcomponent(taillight_r, "#e63946", "")

    mirror_l = ((-17, 8), (-15, 8), (-15, 12), (-17, 12))
    mirror_r = ((17, 8), (15, 8), (15, 12), (17, 12))
    car.addcomponent(mirror_l, "#111111", "")
    car.addcomponent(mirror_r, "#111111", "")

    screen.register_shape(name, car)


make_car_shape("player_car", "#e63946", "#8d0801")
make_car_shape("enemy_blue", "#457b9d", "#1d3557")
make_car_shape("enemy_orange", "#f4a261", "#e76f51")
make_car_shape("enemy_green", "#2a9d8f", "#264653")
make_car_shape("enemy_purple", "#9d4edd", "#5a189a")

ENEMY_SHAPES = ["enemy_blue", "enemy_orange", "enemy_green", "enemy_purple"]

# ----------------------------------------------------------------------
# PLAYER (smooth, continuous horizontal control)
# ----------------------------------------------------------------------
player = turtle.Turtle()
player.shape("player_car")
player.shapesize(1.15, 1.15)
player.penup()
player.speed(0)
player.setheading(90)
player.goto(0, -HEIGHT / 2 + 90)

moving_left = False
moving_right = False
STEER_SPEED = 9
MAX_TILT = 12
current_tilt = 0

# ----------------------------------------------------------------------
# ENEMY CARS
# ----------------------------------------------------------------------
NUM_ENEMIES = 5
enemies = []
for i in range(NUM_ENEMIES):
    e = turtle.Turtle()
    e.shape(random.choice(ENEMY_SHAPES))
    e.shapesize(1.1, 1.1)
    e.penup()
    e.speed(0)
    e.setheading(90)
    lane_x = random.uniform(ROAD_LEFT + 30, ROAD_RIGHT - 30)
    e.goto(lane_x, HEIGHT / 2 + i * 190 + 120)
    enemies.append(e)

# ----------------------------------------------------------------------
# PARTICLES (crash burst)
# ----------------------------------------------------------------------
particles = []


def spawn_burst(x, y):
    for _ in range(18):
        p = turtle.Turtle()
        p.hideturtle()
        p.penup()
        p.shape("circle")
        p.shapesize(random.uniform(0.2, 0.5))
        p.color(random.choice(["#ff595e", "#ffca3a", "#ffffff", "#ff924c"]))
        p.goto(x, y)
        p.showturtle()
        angle = random.uniform(0, 360)
        speed = random.uniform(3, 9)
        p.dx = math.cos(math.radians(angle)) * speed
        p.dy = math.sin(math.radians(angle)) * speed
        p.life = random.randint(15, 28)
        particles.append(p)


def update_particles():
    for p in particles[:]:
        p.goto(p.xcor() + p.dx, p.ycor() + p.dy)
        p.dy -= 0.15
        p.life -= 1
        if p.life <= 0:
            p.hideturtle()
            particles.remove(p)

# ----------------------------------------------------------------------
# HUD
# ----------------------------------------------------------------------
score = 0
high_score = 0
game_over = False
base_speed = 6.5

hud = turtle.Turtle()
hud.hideturtle()
hud.penup()
hud.speed(0)

message_pen = turtle.Turtle()
message_pen.hideturtle()
message_pen.penup()
message_pen.color("white")
message_pen.goto(0, 0)


def draw_hud():
    hud.clear()
    hud.color("white")
    hud.goto(-WIDTH / 2 + 20, HEIGHT / 2 - 34)
    hud.write(f"Score: {int(score)}", font=("Arial", 15, "bold"))
    hud.goto(-WIDTH / 2 + 20, HEIGHT / 2 - 54)
    hud.write(f"Best:  {int(high_score)}", font=("Arial", 12, "normal"))

    # speed gauge (bar) top-right
    gx, gy, gw, gh = WIDTH / 2 - 130, HEIGHT / 2 - 30, 110, 14
    draw_rect(hud, gx, gy, gw, gh, "#333333")
    pct = min(1.0, (base_speed - 6.5) / 14)
    fill_color = "#52b788" if pct < 0.6 else ("#f4a261" if pct < 0.85 else "#e63946")
    draw_rect(hud, gx + 2, gy - 2, max(2, (gw - 4) * pct), gh - 4, fill_color)
    hud.goto(gx, gy - gh - 14)
    hud.color("white")
    hud.write("SPEED", font=("Arial", 9, "normal"))


# ----------------------------------------------------------------------
# CONTROLS (smooth: key-down/key-up flags, not discrete lane jumps)
# ----------------------------------------------------------------------
def left_down():
    global moving_left
    moving_left = True


def left_up():
    global moving_left
    moving_left = False


def right_down():
    global moving_right
    moving_right = True


def right_up():
    global moving_right
    moving_right = False


def restart_game():
    global score, game_over, base_speed
    if game_over:
        score = 0
        base_speed = 6.5
        game_over = False
        message_pen.clear()
        player.goto(0, -HEIGHT / 2 + 90)
        for i, e in enumerate(enemies):
            lane_x = random.uniform(ROAD_LEFT + 30, ROAD_RIGHT - 30)
            e.goto(lane_x, HEIGHT / 2 + i * 190 + 120)
            e.shape(random.choice(ENEMY_SHAPES))
            e.showturtle()
        game_loop()


def quit_game():
    screen.bye()


screen.listen()
screen.onkeypress(left_down, "Left")
screen.onkeyrelease(left_up, "Left")
screen.onkeypress(right_down, "Right")
screen.onkeyrelease(right_up, "Right")
screen.onkeypress(restart_game, "r")
screen.onkeypress(quit_game, "q")
screen.onkeypress(quit_game, "Escape")


def cars_collide(a, b, threshold=30):
    return a.distance(b) < threshold


# ----------------------------------------------------------------------
# MAIN LOOP
# ----------------------------------------------------------------------
def game_loop():
    global score, game_over, high_score, lane_offset, tree_offset
    global base_speed, current_tilt

    if game_over:
        return

    # --- smooth steering ---
    dx = 0
    if moving_left:
        dx -= STEER_SPEED
    if moving_right:
        dx += STEER_SPEED
    new_x = player.xcor() + dx
    new_x = max(ROAD_LEFT + CAR_HALF_W, min(ROAD_RIGHT - CAR_HALF_W, new_x))
    player.setx(new_x)

    # subtle lean into the turn for a livelier feel
    target_tilt = (-MAX_TILT if moving_left else (MAX_TILT if moving_right else 0))
    current_tilt += (target_tilt - current_tilt) * 0.3
    player.setheading(90 + current_tilt)

    # --- scrolling world ---
    lane_offset -= base_speed
    if lane_offset <= -46:
        lane_offset = 0
    tree_offset -= base_speed
    if tree_offset <= -850:
        tree_offset = 0
    draw_scene()

    # --- enemies ---
    for e in enemies:
        e.sety(e.ycor() - base_speed)
        if e.ycor() < -HEIGHT / 2 - 50:
            lane_x = random.uniform(ROAD_LEFT + 30, ROAD_RIGHT - 30)
            e.goto(lane_x, HEIGHT / 2 + random.randint(60, 220))
            e.shape(random.choice(ENEMY_SHAPES))
            score += 10

        if cars_collide(player, e):
            game_over = True
            spawn_burst(player.xcor(), player.ycor())
            player.hideturtle()
            e.hideturtle()

        score += 0.05

    base_speed = 6.5 + score / 180.0
    draw_hud()
    update_particles()

    if game_over:
        high_score = max(high_score, score)
        message_pen.goto(0, 0)
        message_pen.write(
            "CRASH!\nPress R to restart   |   Q to quit",
            align="center",
            font=("Arial", 20, "bold"),
        )
        screen.update()
        if not particles:
            return
        screen.ontimer(lambda: fade_out_particles(), 30)
        return

    screen.update()
    screen.ontimer(game_loop, 20)


def fade_out_particles():
    update_particles()
    draw_hud()
    screen.update()
    if particles:
        screen.ontimer(fade_out_particles, 30)


# ----------------------------------------------------------------------
# START
# ----------------------------------------------------------------------
draw_scene()
draw_hud()
game_loop()
screen.mainloop()
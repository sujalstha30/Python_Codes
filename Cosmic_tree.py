import turtle
import math
import random
import colorsys

# Setup Screen
screen = turtle.Screen()
screen.setup(width=1000, height=850)
screen.bgcolor("#03020c")
screen.title("Cosmic Tree with Moon, Stars & Shooting Star")
screen.colormode(1.0)
screen.tracer(5)

# Background Turtles
t = turtle.Turtle()
t.hideturtle()
t.speed(0)

pen = turtle.Turtle()
pen.hideturtle()
pen.speed(0)

# Screen Refresh Helper
step_count = 0
def refresh(step, interval=4):
    if step % interval == 0:
        screen.update()

def get_hsv(h, s=0.85, v=1.0):
    return colorsys.hsv_to_rgb(h % 1.0, s, v)

random.seed(42)

# 1. Draw Starry Background (with 4-point stars)
for _ in range(250):
    x = random.randint(-480, 480)
    y = random.randint(-380, 380)
    size = random.uniform(0.5, 3.0)
    
    t.penup()
    t.goto(x, y)
    t.pendown()
    
    bright = random.uniform(0.4, 1.0)
    t.color((bright, bright, bright))
    t.dot(size)
    
    if random.random() < 0.15:
        star_len = random.uniform(3, 8)
        t.pensize(1)
        for angle in [0, 90, 180, 270]:
            t.penup()
            t.goto(x, y)
            t.setheading(angle)
            t.pendown()
            t.forward(star_len)

# 2. Draw Shooting Star (Top-Left)
def draw_shooting_star(start_x, start_y, angle, length):
    rad = math.radians(angle)
    end_x = start_x + length * math.cos(rad)
    end_y = start_y + length * math.sin(rad)
    
    segments = 30
    for i in range(segments):
        ratio = i / segments
        curr_x = start_x + (end_x - start_x) * ratio
        curr_y = start_y + (end_y - start_y) * ratio
        next_x = start_x + (end_x - start_x) * ((i + 1) / segments)
        next_y = start_y + (end_y - start_y) * ((i + 1) / segments)
        
        t.penup()
        t.goto(curr_x, curr_y)
        t.pendown()
        t.pensize(1 + ratio * 2.5)
        t.color((ratio, ratio, 1.0))
        t.goto(next_x, next_y)
        
    t.penup()
    t.goto(end_x, end_y)
    t.color("#ffffff")
    t.dot(6)

draw_shooting_star(start_x=-450, start_y=350, angle=-25, length=220)

# 3. Draw Glowing Crescent Moon
def draw_moon(center_x, center_y, radius):
    t.penup()
    for glow_r in range(radius + 15, radius, -2):
        alpha = (radius + 15 - glow_r) / 15
        t.goto(center_x, center_y - glow_r)
        t.color((0.9 * alpha, 0.9 * alpha, 1.0 * alpha))
        t.begin_fill()
        t.circle(glow_r)
        t.end_fill()

    t.goto(center_x, center_y - radius)
    t.color("#fffdf0")
    t.begin_fill()
    t.circle(radius)
    t.end_fill()

    t.goto(center_x + (radius * 0.45), center_y - (radius * 0.95))
    t.color("#03020c")
    t.begin_fill()
    t.circle(radius * 0.9)
    t.end_fill()

draw_moon(center_x=320, center_y=260, radius=50)

# 4. Draw Cosmic Concentric Rings / Orbits
base_y = -200
t.penup()

for r_idx, (rx, ry) in enumerate([(150, 20), (250, 35), (350, 50), (450, 65)]):
    t.color(get_hsv(0.4 + r_idx * 0.05, 0.5, 0.4))
    t.pensize(1)
    t.goto(0, base_y - ry)
    t.pendown()
    
    for angle in range(0, 361, 5):
        rad = math.radians(angle)
        x_pos = rx * math.sin(rad)
        y_pos = base_y + ry * math.cos(rad)
        t.goto(x_pos, y_pos)
    t.penup()

# 5. Draw Root System
num_roots = 25
for i in range(num_roots):
    angle = random.uniform(200, 340)
    length = random.uniform(60, 140)
    
    pen.penup()
    pen.goto(0, base_y)
    pen.setheading(angle)
    pen.pensize(random.uniform(1, 2.5))
    pen.pencolor(get_hsv(0.08 + random.uniform(-0.02, 0.02), 0.8, 0.7))
    pen.pendown()
    
    curr_len = 0
    while curr_len < length:
        pen.forward(4)
        pen.right(random.uniform(-5, 5))
        curr_len += 4

# 6. Draw Glowing Fractal Tree
def draw_branch(x, y, angle, length, thickness, hue, depth):
    global step_count
    step_count += 1
    refresh(step_count, interval=2)

    if depth == 0 or length < 5:
        pen.penup()
        pen.goto(x, y)
        pen.color(get_hsv(hue + 0.5, 0.7, 1.0))
        pen.pendown()
        pen.dot(random.uniform(4, 8))
        return

    pen.penup()
    pen.goto(x, y)
    pen.setheading(angle)
    pen.pensize(thickness)
    pen.pencolor(get_hsv(hue, 0.85, 0.95))
    pen.pendown()
    
    curve = random.uniform(-4, 4)
    steps = 5
    segment_len = length / steps
    
    curr_x, curr_y = x, y
    curr_angle = angle
    
    for _ in range(steps):
        curr_angle += curve
        rad = math.radians(curr_angle)
        curr_x += segment_len * math.cos(rad)
        curr_y += segment_len * math.sin(rad)
        pen.goto(curr_x, curr_y)

    num_sub = random.choice([2, 3])
    angle_spread = random.uniform(20, 35)
    
    for i in range(num_sub):
        next_angle = curr_angle + (i - (num_sub - 1) / 2) * angle_spread + random.uniform(-8, 8)
        next_length = length * random.uniform(0.68, 0.78)
        next_thick = max(1, thickness * 0.7)
        next_hue = hue + 0.04
        
        draw_branch(curr_x, curr_y, next_angle, next_length, next_thick, next_hue, depth - 1)

# Start Tree Growth
draw_branch(
    x=0, 
    y=base_y, 
    angle=90, 
    length=130, 
    thickness=12, 
    hue=0.08, 
    depth=7
)

screen.update()
screen.mainloop()
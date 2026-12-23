import turtle as t
import math as m
import random as r

# Window Setup
t.setup(width=800, height=800)
t.tracer(0)
t.hideturtle()
t.bgcolor("black")

SCALE = 180

def heart(u, v):
    x = 16 * m.sin(u)**3
    y = 13 * m.cos(u) - 5 * m.cos(2*u) - 2 * m.cos(3*u) - m.cos(4*u)
    z = (v - 0.5) * 6
    return x, y, z

N = 1000
pts = []
for i in range(N):
    u = r.uniform(0, 2 * m.pi)
    v = r.random()
    b_x, b_y, b_z = heart(u, v)
    rad = (b_x**2 + b_y**2)**0.5
    s_x = b_x + rad * r.uniform(-0.1, 0.1)
    s_y = b_y + rad * r.uniform(-0.1, 0.1)
    s_z = b_z
    pts.append((s_x, s_y, s_z))

def get_color(z):
    norm_z = (z + 3) / 6
    norm_z = max(0, min(1, norm_z))
    r1, g1, b1 = 255, 30, 60
    r2, g2, b2 = 255, 180, 200
    r_val = int(r1 + (r2 - r1) * norm_z)
    g_val = int(g1 + (g2 - g1) * norm_z)
    b_val = int(b1 + (b2 - b1) * norm_z)
    return (r_val / 255, g_val / 255, b_val / 255)

theta = 0
step = 0.015

def loop():
    global theta
    t.clear()
    cs, sn = m.cos(theta), m.sin(theta)
    
    proj = []
    for x, y, z in pts:
        rx = x * cs - z * sn
        ry = y
        rz = x * sn + z * cs
        proj.append((rx, ry, rz))
        
    proj.sort(key=lambda p: p[2])
    
    for px, py, pz in proj:
        # Prevent division by zero or negative values in depth mapping
        depth = (pz + 20) / 10
        p_x = px * (SCALE / depth) / 3
        p_y = py * (SCALE / depth) / 3
        
        dot_size = max(1, 3 * (depth ** 0.5))
        p_color = get_color(pz)
        
        t.penup()
        t.goto(p_x, p_y)
        t.dot(dot_size, p_color)
        
    t.update()
    theta += step
    t.ontimer(loop, 20)

loop()
t.done()
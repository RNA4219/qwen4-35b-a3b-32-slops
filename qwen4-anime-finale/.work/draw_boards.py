#!/usr/bin/env python3
"""Storyboard renderer for 三十分の灯 — 26 full-color anime frames."""
import sys, os, json, math, random
from PIL import Image, ImageDraw, ImageFilter

W, H = 768, 432
SS = 2
SW, SH = W * SS, H * SS

PAL = {
    'ink': (28, 26, 42, 255), 'ink2': (48, 46, 68, 200),
    'indigo': (22, 30, 58, 255), 'indigo_l': (38, 50, 82, 255),
    'indigo_d': (14, 18, 36, 255), 'tile': (68, 76, 100, 255),
    'tile_l': (88, 96, 118, 255), 'grout': (44, 50, 70, 255),
    'navy': (24, 30, 62, 255), 'navy_l': (36, 44, 78, 255),
    'cream': (218, 206, 172, 255), 'skin': (198, 178, 156, 255),
    'skin_s': (172, 150, 128, 255), 'hair': (58, 54, 62, 255),
    'hair_g': (110, 106, 100, 255), 'verm': (210, 82, 42, 255),
    'verm_l': (238, 148, 72, 255), 'verm_d': (160, 48, 22, 255),
    'flame_c': (255, 210, 110, 255), 'flame_w': (255, 245, 220, 255),
    'steam': (175, 182, 205, 38), 'steam2': (195, 200, 218, 28),
    'water': (32, 42, 68, 255), 'water_l': (48, 60, 88, 255),
    'wood': (72, 56, 40, 255), 'wood_l': (92, 74, 54, 255),
    'wood_d': (48, 36, 24, 255), 'shoji': (195, 188, 168, 200),
    'ceramic': (110, 120, 138, 255), 'ceramic_l': (135, 145, 160, 255),
    'bg': (18, 22, 40, 255), 'bg_w': (22, 26, 46, 255),
    'bg_b': (16, 20, 38, 255), 'bg_p': (14, 16, 28, 255),
    'concrete': (55, 58, 68, 255), 'night': (10, 12, 22, 255),
    'metal': (128, 132, 145, 255), 'metal_l': (155, 160, 172, 255),
    'bucket': (95, 72, 48, 255), 'bucket_l': (115, 92, 65, 255),
    'glass_f': (180, 178, 165, 140), 'puddle': (22, 28, 48, 255),
}

def lerp_c(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))

def blend_bg(base, color, alpha_frac):
    c = color[:3]
    return tuple(int(base[i] + (c[i] - base[i]) * alpha_frac) for i in range(3)) + (255,)

def warm_tint(img, warmth, lx, ly):
    """Add warm radial glow near light position using overlay composite."""
    if warmth <= 0.01:
        return img
    overlay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    cx, cy = lx * img.width, ly * img.height
    max_r = int(260 * img.width / W)
    od.ellipse([cx - max_r, cy - max_r, cx + max_r, cy + max_r],
               fill=(200, 130, 50, int(warmth * 50)))
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=max_r * 0.6))
    return Image.alpha_composite(img, overlay)

def grain(img, seed=42, strength=6):
    rng = random.Random(seed)
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            n = rng.randint(-strength, strength)
            r, g, b, a = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)), max(0, min(255, b + n)), a)
    return img

def ink_line(d, pts, w=2, color=None):
    color = color or PAL['ink']
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=color, width=w)

def ink_rect(d, x, y, w, h, fill=None, outline=None, ow=2):
    if fill:
        d.rectangle([x, y, x + w, y + h], fill=fill)
    if outline:
        d.rectangle([x, y, x + w, y + h], outline=outline, width=ow)

def ink_ellipse(d, cx, cy, rx, ry, fill=None, outline=None, ow=2):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=outline, width=ow)

def draw_tile_wall(d, x0, y0, x1, y1, tw=48, th=36, base=None):
    base = base or PAL['tile']
    grout = PAL['grout']
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    d.rectangle([x0, y0, x1, y1], fill=base)
    row = 0
    for y in range(y0, y1, th):
        offset = (tw // 2) if row % 2 else 0
        d.line([(x0, y), (x1, y)], fill=grout, width=1)
        for x in range(x0 + offset, x1, tw):
            d.line([(x, y), (x, min(y + th, y1))], fill=grout, width=1)
        row += 1

def draw_floor_perspective(d, x0, y0, x1, y1, vp_x=None, vp_y=None, rows=6, cols=8, base=None, line_col=None):
    """Draw floor with perspective lines converging to vanishing point."""
    base = base or PAL['tile']
    line_col = line_col or PAL['grout']
    d.rectangle([x0, y0, x1, y1], fill=base)
    if vp_x is None:
        vp_x = (x0 + x1) // 2
    if vp_y is None:
        vp_y = y0 - (y1 - y0) * 0.5
    # Horizontal lines (perspective spacing)
    for r in range(rows + 1):
        t = r / rows
        y = int(y0 + (y1 - y0) * (t ** 0.7))
        d.line([(x0, y), (x1, y)], fill=line_col, width=1)
    # Vertical converging lines — clip at y0 so they don't draw above the floor
    for c in range(cols + 1):
        t = c / cols
        fx = int(x0 + (x1 - x0) * t)
        # Compute x at y0 along the line from (fx, y1) toward (vp_x, vp_y)
        if y1 != vp_y:
            x_top = vp_x + (fx - vp_x) * (y0 - vp_y) / (y1 - vp_y)
        else:
            x_top = vp_x
        d.line([(fx, y1), (x_top, y0)], fill=line_col, width=1)

def draw_stools(d, x0, y, count=4, gap=60):
    for i in range(count):
        sx = x0 + i * gap
        d.rectangle([sx, y, sx + 28, y + 18], fill=PAL['wood_l'], outline=PAL['ink'], width=1)
        d.rectangle([sx + 4, y + 18, sx + 8, y + 30], fill=PAL['wood'], outline=PAL['ink'], width=1)
        d.rectangle([sx + 20, y + 18, sx + 24, y + 30], fill=PAL['wood'], outline=PAL['ink'], width=1)

def draw_shelf_flame(d, x, y, flame_state='guttering', scale=1.0):
    sw, sh = int(22 * scale), int(10 * scale)
    d.ellipse([x - sw, y - sh, x + sw, y + sh], fill=PAL['ceramic'], outline=PAL['ink'], width=1)
    d.ellipse([x - sw + 3, y - sh + 2, x + sw - 3, y + sh - 2], fill=PAL['ceramic_l'])
    sizes = {'none': 0, 'guttering': 6, 'low': 4, 'steady': 10}
    fs = sizes.get(flame_state, 6) * scale
    if fs > 0:
        d.polygon([(x - fs * 0.3, y), (x, y - fs * 1.6), (x + fs * 0.3, y)],
                  fill=PAL['verm'])
        d.polygon([(x - fs * 0.15, y), (x, y - fs * 1.1), (x + fs * 0.15, y)],
                  fill=PAL['flame_c'])
        d.ellipse([x - 1, y - fs * 0.5, x + 1, y - fs * 0.3], fill=PAL['flame_w'])

def draw_door(d, x, y, w, h, state='ajar'):
    d.rectangle([x, y, x + w, y + h], fill=PAL['wood'], outline=PAL['ink'], width=2)
    for i in range(1, 4):
        lx = x + i * (w // 4)
        d.line([(lx, y), (lx, y + h)], fill=PAL['wood_d'], width=1)
    d.rectangle([x + w // 2 - 4, y + h // 2 - 6, x + w // 2 + 4, y + h // 2 + 6],
                fill=PAL['wood_d'], outline=PAL['ink'], width=1)
    if state == 'ajar':
        gap_w = max(4, int(w * 0.12))
        d.rectangle([x + w - gap_w, y + 2, x + w - 1, y + h - 2], fill=PAL['indigo_d'])
        d.line([(x + w - gap_w, y), (x + w - gap_w, y + h)], fill=PAL['ink'], width=1)

def draw_steam_overlay(overlay, region, count=12, drift=0, seed=0, density=1.0):
    """Draw steam wisps onto a transparent overlay for proper alpha blending."""
    rng = random.Random(seed)
    rx, ry, rw, rh = region
    od = ImageDraw.Draw(overlay)
    for i in range(int(count * density)):
        sx = rng.randint(rx, rx + rw)
        sy = rng.randint(ry, ry + rh)
        alpha = rng.randint(15, 45)
        sc = PAL['steam'][:3]
        col = (sc[0], sc[1], sc[2], alpha)
        w = rng.randint(30, 80)
        h = rng.randint(8, 20)
        dx = drift * rng.uniform(0.5, 1.5)
        ew = max(2, w + int(dx))
        eh = max(2, h)
        od.ellipse([sx, sy, sx + ew, sy + eh], fill=col)

def draw_sato(d, cx, cy, scale=1.0, pose='stand', facing='left', detail=1.0):
    """Draw Sato. cx,cy = feet anchor. scale 0.1..1.7. pose: none/stand/walk/kneel/sit/reach/hands."""
    s = max(scale * 195, 160)
    head_r = s * 0.14
    body_h = s * 0.55
    leg_h = s * 0.35
    stoop = s * 0.06
    face_dir = -1 if facing == 'left' else 1

    if pose == 'sit':
        cy -= leg_h * 0.3
        body_h *= 0.85
    elif pose == 'kneel':
        cy -= leg_h * 0.15
        body_h *= 0.7
        leg_h *= 0.5

    sw = max(1, s / 100)

    head_y = cy - body_h - leg_h - head_r + stoop
    body_top = head_y + head_r + 2
    body_bot = body_top + body_h
    body_w = s * 0.22

    # Legs
    if pose not in ('sit', 'kneel'):
        lx1 = cx - s * 0.08
        lx2 = cx + s * 0.08
        if pose == 'walk':
            lx1 += face_dir * s * 0.06
            lx2 -= face_dir * s * 0.04
        d.rectangle([lx1 - int(4*sw), body_bot, lx1 + int(4*sw), cy], fill=PAL['navy'], outline=PAL['ink'], width=1)
        d.rectangle([lx2 - int(4*sw), body_bot, lx2 + int(4*sw), cy], fill=PAL['navy'], outline=PAL['ink'], width=1)
        fw = int(8 * sw)
        fh = int(4 * sw)
        d.ellipse([lx1 - fw, cy - fh, lx1 + fw, cy + fh], fill=PAL['skin'], outline=PAL['ink'], width=1)
        d.ellipse([lx2 - fw, cy - fh, lx2 + fw, cy + fh], fill=PAL['skin'], outline=PAL['ink'], width=1)
    elif pose == 'kneel':
        d.ellipse([cx - s * 0.12, body_bot - 4, cx + s * 0.12, body_bot + s * 0.08],
                  fill=PAL['navy'], outline=PAL['ink'], width=1)
    elif pose == 'sit':
        d.ellipse([cx - s * 0.14, body_bot - 2, cx + s * 0.14, body_bot + s * 0.1],
                  fill=PAL['navy'], outline=PAL['ink'], width=1)

    # Body / robe
    bx = cx - body_w
    by = body_top
    d.rectangle([bx, by, bx + body_w * 2, body_bot], fill=PAL['navy'], outline=PAL['ink'], width=2)
    # Yukata fold lines
    for fold in range(3):
        fx = bx + body_w * 0.5 + fold * body_w * 0.5
        d.line([(fx, by + body_h * 0.2), (fx - face_dir * 2, body_bot - 4)], fill=PAL['navy_l'], width=1)
    # Collar
    neck_x = cx + face_dir * 2
    d.line([(neck_x - 6, by), (neck_x, by + 14), (neck_x + 6, by)], fill=PAL['navy_l'], width=2)
    # Cream cord at waist
    cord_y = by + body_h * 0.65
    d.line([(bx + 2, cord_y), (bx + body_w * 2 - 2, cord_y)], fill=PAL['cream'], width=2)
    d.ellipse([cx - 3, cord_y - 3, cx + 3, cord_y + 3], fill=PAL['cream'], outline=PAL['ink'], width=1)

    # Arms
    arm_w = s * 0.06
    shoulder_y = by + 6
    if pose == 'reach':
        ax = cx + face_dir * (body_w + s * 0.25)
        d.line([(cx + face_dir * body_w, shoulder_y), (ax, shoulder_y - s * 0.05)],
               fill=PAL['navy'], width=max(3, int(arm_w)))
        d.ellipse([ax - 4, shoulder_y - s * 0.05 - 4, ax + 4, shoulder_y - s * 0.05 + 4],
                  fill=PAL['skin'], outline=PAL['ink'], width=1)
    elif pose == 'hands':
        d.line([(cx - body_w, shoulder_y), (cx - body_w - 8, shoulder_y + body_h * 0.4)],
               fill=PAL['navy'], width=max(3, int(arm_w)))
        d.line([(cx + body_w, shoulder_y), (cx + body_w + 8, shoulder_y + body_h * 0.4)],
               fill=PAL['navy'], width=max(3, int(arm_w)))
        hx = cx
        hy = shoulder_y + body_h * 0.4
        d.ellipse([hx - 8, hy - 4, hx + 8, hy + 4], fill=PAL['skin'], outline=PAL['ink'], width=1)
    else:
        for side in (-1, 1):
            ax = cx + side * (body_w + 2)
            d.line([(ax, shoulder_y), (ax + side * 4, shoulder_y + body_h * 0.5)],
                   fill=PAL['navy'], width=max(3, int(arm_w)))

    # Head
    head_cx = cx + face_dir * stoop * 0.5
    ink_ellipse(d, head_cx, head_y, head_r, head_r * 1.08,
                fill=PAL['skin'], outline=PAL['ink'], ow=max(1, int(1.5 * detail)))
    # Hair (grey, thin on top)
    d.arc([head_cx - head_r, head_y - head_r * 1.1, head_cx + head_r, head_y + head_r * 0.3],
          180, 360, fill=PAL['hair_g'], width=max(2, int(3 * detail)))
    # Glasses on forehead
    gy = head_y - head_r * 0.3
    gr = head_r * 0.28
    d.ellipse([head_cx - head_r * 0.55 - gr, gy - gr, head_cx - head_r * 0.55 + gr, gy + gr],
              outline=PAL['ink'], width=max(1, int(1.2 * detail)))
    d.ellipse([head_cx + head_r * 0.55 - gr, gy - gr, head_cx + head_r * 0.55 + gr, gy + gr],
              outline=PAL['ink'], width=max(1, int(1.2 * detail)))
    d.line([(head_cx - head_r * 0.55 + gr, gy), (head_cx + head_r * 0.55 - gr, gy)],
           fill=PAL['ink'], width=1)
    d.line([(head_cx - head_r * 0.55 - gr, gy), (head_cx - head_r * 0.9, gy + head_r * 0.3)],
           fill=PAL['ink'], width=1)
    d.line([(head_cx + head_r * 0.55 + gr, gy), (head_cx + head_r * 0.9, gy + head_r * 0.3)],
           fill=PAL['ink'], width=1)

    if detail > 0.5:
        eye_y = head_y + head_r * 0.05
        eye_spread = head_r * 0.3
        for side in (-1, 1):
            ex = head_cx + side * eye_spread
            d.line([(ex - 2, eye_y), (ex + 2, eye_y)], fill=PAL['ink'], width=max(1, int(1.5 * detail)))
        for side in (-1, 1):
            ex = head_cx + side * eye_spread
            d.line([(ex - 4, eye_y - 5), (ex + 4, eye_y - 6)], fill=PAL['hair_g'], width=max(1, int(1.5 * detail)))
        d.line([(head_cx, head_y + head_r * 0.2), (head_cx + face_dir * 2, head_y + head_r * 0.35)],
               fill=PAL['skin_s'], width=max(1, int(1.2 * detail)))
        d.line([(head_cx - 3, head_y + head_r * 0.55), (head_cx + 3, head_y + head_r * 0.55)],
               fill=PAL['ink'], width=1)
        ear_x = head_cx + (-face_dir) * head_r * 0.85
        d.arc([ear_x - 4, head_y - 4, ear_x + 4, head_y + 8], 270, 90, fill=PAL['skin_s'], width=1)


def draw_sato_portrait(d, cx, cy, scale=1.0, facing='left', warmth=0.3, lx=0.5, closed_eyes=False):
    """Draw a true anime head-and-shoulders portrait of Sato for close framing."""
    s = scale * 100
    head_r = s * 0.38
    face_dir = -1 if facing == 'left' else 1
    head_cx = cx
    head_cy = cy

    # Shoulders / upper body
    shoulder_w = s * 0.55
    shoulder_y = head_cy + head_r * 1.1
    d.rectangle([head_cx - shoulder_w, shoulder_y, head_cx + shoulder_w, shoulder_y + s * 0.4],
                fill=PAL['navy'], outline=PAL['ink'], width=2)
    # Collar (navy, visible)
    d.line([(head_cx - 12, shoulder_y), (head_cx, shoulder_y + 18), (head_cx + 12, shoulder_y)],
           fill=PAL['navy_l'], width=3)
    # Yukata fold on shoulder
    d.line([(head_cx - shoulder_w + 10, shoulder_y + 5), (head_cx - shoulder_w + 20, shoulder_y + s * 0.35)],
           fill=PAL['navy_l'], width=1)
    d.line([(head_cx + shoulder_w - 10, shoulder_y + 5), (head_cx + shoulder_w - 20, shoulder_y + s * 0.35)],
           fill=PAL['navy_l'], width=1)

    # Head shape
    ink_ellipse(d, head_cx, head_cy, head_r, head_r * 1.1,
                fill=PAL['skin'], outline=PAL['ink'], ow=2)
    # Hair (grey, receding)
    d.arc([head_cx - head_r, head_cy - head_r * 1.1, head_cx + head_r, head_cy + head_r * 0.2],
          170, 370, fill=PAL['hair_g'], width=5)
    # Side hair wisps
    d.arc([head_cx - head_r - 2, head_cy - head_r * 0.5, head_cx - head_r + 12, head_cy + head_r * 0.4],
          250, 110, fill=PAL['hair_g'], width=3)
    d.arc([head_cx + head_r - 12, head_cy - head_r * 0.5, head_cx + head_r + 2, head_cy + head_r * 0.4],
          250, 110, fill=PAL['hair_g'], width=3)

    # Glasses on forehead
    gy = head_cy - head_r * 0.35
    gr = head_r * 0.22
    d.ellipse([head_cx - head_r * 0.5 - gr, gy - gr, head_cx - head_r * 0.5 + gr, gy + gr],
              outline=PAL['ink'], width=2)
    d.ellipse([head_cx + head_r * 0.5 - gr, gy - gr, head_cx + head_r * 0.5 + gr, gy + gr],
              outline=PAL['ink'], width=2)
    d.line([(head_cx - head_r * 0.5 + gr, gy), (head_cx + head_r * 0.5 - gr, gy)],
           fill=PAL['ink'], width=2)
    d.line([(head_cx - head_r * 0.5 - gr, gy), (head_cx - head_r * 0.85, gy + head_r * 0.25)],
           fill=PAL['ink'], width=1)
    d.line([(head_cx + head_r * 0.5 + gr, gy), (head_cx + head_r * 0.85, gy + head_r * 0.25)],
           fill=PAL['ink'], width=1)

    # Eyes (expressive)
    eye_y = head_cy + head_r * 0.05
    eye_spread = head_r * 0.3
    if closed_eyes:
        # Peaceful closed eyelids — curved downward ink lines
        for side in (-1, 1):
            ex = head_cx + side * eye_spread
            d.arc([ex - 7, eye_y - 4, ex + 7, eye_y + 4], 200, 340, fill=PAL['ink'], width=2)
    else:
        for side in (-1, 1):
            ex = head_cx + side * eye_spread
            # Eye white
            d.ellipse([ex - 6, eye_y - 4, ex + 6, eye_y + 4], fill=(240, 238, 235, 255))
            # Iris
            d.ellipse([ex - 3 + face_dir, eye_y - 3, ex + 3 + face_dir, eye_y + 3], fill=(40, 35, 30, 255))
            # Pupil
            d.ellipse([ex - 1 + face_dir, eye_y - 1, ex + 1 + face_dir, eye_y + 1], fill=(10, 10, 10, 255))
            # Upper lid
            d.line([(ex - 7, eye_y - 2), (ex + 7, eye_y - 3)], fill=PAL['ink'], width=2)

    # Eyebrows (bushy, grey)
    for side in (-1, 1):
        ex = head_cx + side * eye_spread
        d.line([(ex - 8, eye_y - 10), (ex + 8, eye_y - 12)], fill=PAL['hair_g'], width=3)

    # Nose
    nose_x = head_cx + face_dir * 3
    d.line([(nose_x, head_cy + head_r * 0.25), (nose_x + face_dir * 2, head_cy + head_r * 0.4)],
           fill=PAL['skin_s'], width=2)

    # Mouth
    d.line([(head_cx - 5, head_cy + head_r * 0.6), (head_cx + 5, head_cy + head_r * 0.6)],
           fill=PAL['ink'], width=1)

    # Ears
    ear_x = head_cx + (-face_dir) * head_r * 0.9
    d.arc([ear_x - 6, head_cy - 6, ear_x + 6, head_cy + 12], 270, 90, fill=PAL['skin_s'], width=2)

    # Warm rim light on face edge (from flame side)
    rim_x = head_cx + face_dir * head_r * 0.7
    d.arc([rim_x - 8, head_cy - head_r * 0.6, rim_x + 8, head_cy + head_r * 0.6],
          270, 90, fill=PAL['verm_l'], width=2)


def draw_wash_bg(d, warmth=0.3, lx=0.8, ly=0.7, door_s='closed', framing='wide', vantage='frontal'):
    """Washing area: tile walls, stools, shelf, sliding door."""
    d.rectangle([0, 0, SW, SH], fill=PAL['bg_w'])
    floor_y = int(SH * 0.6)
    # Back wall tiles
    draw_tile_wall(d, 0, 0, SW, floor_y, tw=96, th=72, base=PAL['tile_l'])
    # Floor with perspective
    draw_floor_perspective(d, 0, floor_y, SW, SH, rows=8, cols=10, base=PAL['tile'])
    # Wall-floor boundary
    d.line([(0, floor_y), (SW, floor_y)], fill=PAL['ink'], width=3)
    # Stools along left wall
    draw_stools(d, 60, int(floor_y * 0.92), count=4, gap=110)
    # Shelf on right wall
    shelf_x = int(SW * 0.82)
    shelf_y = int(floor_y + (SH - floor_y) * 0.3)
    d.rectangle([shelf_x, shelf_y, shelf_x + 100, shelf_y + 12], fill=PAL['wood'], outline=PAL['ink'], width=2)
    d.rectangle([shelf_x - 10, shelf_y - 60, shelf_x + 110, shelf_y], fill=PAL['indigo_d'])
    # Sliding door at far right
    door_x = int(SW * 0.88)
    draw_door(d, door_x, int(SH * 0.15), int(SW * 0.1), int(floor_y * 0.85), state=door_s)


def draw_bath_bg(d, warmth=0.5, lx=0.3, ly=0.5):
    """Bath hall: rectangular bath, bucket, frosted glass panel, heavy steam."""
    d.rectangle([0, 0, SW, SH], fill=PAL['bg_b'])
    # Back wall
    d.rectangle([0, 0, SW, int(SH * 0.35)], fill=PAL['indigo_d'])
    # Frosted glass panel
    gx, gy, gw, gh = int(SW * 0.35), int(SH * 0.05), int(SW * 0.3), int(SH * 0.25)
    glow = lerp_c(PAL['glass_f'], PAL['flame_w'], warmth * 0.4)
    d.rectangle([gx, gy, gx + gw, gy + gh], fill=glow, outline=PAL['ink'], width=3)
    for i in range(1, 4):
        d.line([(gx + i * gw // 4, gy), (gx + i * gw // 4, gy + gh)], fill=PAL['ink2'], width=1)
        d.line([(gx, gy + i * gh // 4), (gx + gw, gy + i * gh // 4)], fill=PAL['ink2'], width=1)
    # Bath tub
    bath_x, bath_y = int(SW * 0.1), int(SH * 0.45)
    bath_w, bath_h = int(SW * 0.75), int(SH * 0.4)
    d.rectangle([bath_x - 16, bath_y - 16, bath_x + bath_w + 16, bath_y + bath_h + 16],
                fill=PAL['wood'], outline=PAL['ink'], width=3)
    d.rectangle([bath_x, bath_y, bath_x + bath_w, bath_y + bath_h], fill=PAL['water'])
    # Wooden bucket on east edge
    bkx, bky = bath_x + bath_w + 30, bath_y + 20
    d.rectangle([bkx, bky, bkx + 48, bky + 60], fill=PAL['bucket'], outline=PAL['ink'], width=2)
    d.ellipse([bkx, bky - 8, bkx + 48, bky + 8], fill=PAL['bucket_l'], outline=PAL['ink'], width=2)
    d.line([(bkx, bky + 20), (bkx + 48, bky + 20)], fill=PAL['wood_d'], width=1)
    d.line([(bkx, bky + 44), (bkx + 48, bky + 44)], fill=PAL['wood_d'], width=1)
    # Floor
    draw_floor_perspective(d, 0, int(SH * 0.85), SW, SH, rows=4, cols=8, base=PAL['tile'])
    return bath_x, bath_y, bath_w, bath_h


def draw_passage_bg(d, warmth=0.1):
    """Covered passage: dark corridor, courtyard, unlit lantern, puddles."""
    d.rectangle([0, 0, SW, SH], fill=PAL['bg_p'])
    d.rectangle([int(SW * 0.55), 0, SW, SH], fill=PAL['night'])
    for i in range(5):
        by = int(SH * 0.08 + i * SH * 0.02)
        d.line([(0, by), (int(SW * 0.55), by)], fill=PAL['wood_d'], width=5)
    d.rectangle([0, 0, int(SW * 0.55), int(SH * 0.15)], fill=PAL['wood_d'], outline=PAL['ink'], width=2)
    d.rectangle([0, int(SH * 0.65), int(SW * 0.55), SH], fill=PAL['concrete'])
    d.line([(0, int(SH * 0.65)), (int(SW * 0.55), int(SH * 0.65))], fill=PAL['ink'], width=3)
    d.rectangle([int(SW * 0.52), int(SH * 0.15), int(SW * 0.56), int(SH * 0.65)],
                fill=PAL['wood'], outline=PAL['ink'], width=3)
    lan_x, lan_y = 80, int(SH * 0.18)
    d.line([(lan_x + 20, 0), (lan_x + 20, lan_y)], fill=PAL['ink'], width=2)
    d.ellipse([lan_x, lan_y, lan_x + 40, lan_y + 60], fill=(60, 55, 48, 255), outline=PAL['ink'], width=2)
    wall_x = int(SW * 0.55)
    d.rectangle([wall_x, 0, wall_x + 30, SH], fill=PAL['wood_d'], outline=PAL['ink'], width=2)
    if warmth > 0.1:
        glow_col = lerp_c(PAL['indigo_d'], PAL['verm_l'], warmth * 0.6)
        d.rectangle([wall_x + 4, int(SH * 0.2), wall_x + 26, int(SH * 0.5)], fill=glow_col)
    # Stronger warm amber glow in frosted window when warmth >= 0.7
    if warmth >= 0.7:
        win_x = wall_x + 2
        win_y = int(SH * 0.22)
        win_w = 26
        win_h = int(SH * 0.26)
        amber = lerp_c(PAL['flame_c'], PAL['verm_l'], 0.3)
        d.rectangle([win_x, win_y, win_x + win_w, win_y + win_h], fill=amber)
        # Soft radial glow around window
        glow_overlay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_overlay)
        gcx = win_x + win_w // 2
        gcy = win_y + win_h // 2
        gr = int(60 * warmth)
        gd.ellipse([gcx - gr, gcy - gr, gcx + gr, gcy + gr],
                   fill=(255, 180, 80, int(warmth * 40)))
        glow_overlay = glow_overlay.filter(ImageFilter.GaussianBlur(radius=gr * 0.5))
        # Can't easily composite here since we only have d, so draw additional glow rings
        for r_off in range(1, 4):
            rr = gr + r_off * 15
            alpha = int(warmth * 20 / r_off)
            ring_col = (255, 170, 70, alpha)
            d.ellipse([gcx - rr, gcy - rr, gcx + rr, gcy + rr], outline=ring_col, width=3)
    # Reflect warm glow in wet floor puddles when warmth >= 0.7
    if warmth >= 0.7:
        rng = random.Random(int(warmth * 1000))
        for i in range(5):
            ppx = rng.randint(int(SW * 0.05), int(SW * 0.5))
            ppy = rng.randint(int(SH * 0.72), SH - 20)
            pw = rng.randint(30, 80)
            puddle_col = lerp_c(PAL['puddle'], PAL['verm_l'], 0.15)
            d.ellipse([ppx, ppy, ppx + pw, ppy + 10], fill=puddle_col)


def draw_flame_closeup(d, state='guttering', warmth=0.5):
    """Detail: close-up of the flame in ceramic dish."""
    d.rectangle([0, 0, SW, SH], fill=PAL['bg_w'])
    d.rectangle([0, int(SH * 0.6), SW, SH], fill=PAL['wood'], outline=PAL['ink'], width=3)
    for i in range(8):
        y = int(SH * 0.62 + i * (SH * 0.35 / 8))
        d.line([(0, y), (SW, y)], fill=PAL['wood_d'], width=1)
    dcx, dcy = SW // 2, int(SH * 0.55)
    drx, dry = 160, 50
    d.ellipse([dcx - drx, dcy - dry, dcx + drx, dcy + dry],
              fill=PAL['ceramic'], outline=PAL['ink'], width=3)
    d.ellipse([dcx - drx + 16, dcy - dry + 10, dcx + drx - 16, dcy + dry - 10],
              fill=PAL['ceramic_l'])
    d.ellipse([dcx - drx + 30, dcy - dry + 16, dcx + drx - 30, dcy + dry - 16],
              fill=(90, 85, 70, 255))
    d.rectangle([dcx - 4, dcy - dry + 4, dcx + 4, dcy - dry + 24], fill=(60, 55, 45, 255))
    sizes = {'none': 0, 'guttering': 50, 'low': 30, 'steady': 90}
    fh = sizes.get(state, 50)
    if fh > 0:
        fw = fh * 0.4
        d.polygon([(dcx - fw, dcy - dry + 10), (dcx, dcy - dry - fh),
                    (dcx + fw, dcy - dry + 10)], fill=PAL['verm'])
        d.polygon([(dcx - fw * 0.5, dcy - dry + 10), (dcx, dcy - dry - fh * 0.7),
                    (dcx + fw * 0.5, dcy - dry + 10)], fill=PAL['flame_c'])
        d.ellipse([dcx - 6, dcy - dry - fh * 0.3, dcx + 6, dcy - dry + 4],
                  fill=PAL['flame_w'])


def draw_fingers_closeup(d, warmth=0.5):
    """Detail: close-up of Sato's hands."""
    d.rectangle([0, 0, SW, SH], fill=PAL['bg_w'])
    d.rectangle([0, int(SH * 0.3), int(SW * 0.15), int(SH * 0.7)], fill=PAL['navy'])
    d.rectangle([int(SW * 0.85), int(SH * 0.3), SW, int(SH * 0.7)], fill=PAL['navy'])
    for offset, flip in [(0, 1), (SW // 2 + 80, -1)]:
        hx = offset + 120
        hy = int(SH * 0.5)
        d.ellipse([hx - 80, hy - 40, hx + 80, hy + 40], fill=PAL['skin'], outline=PAL['ink'], width=3)
        for f in range(5):
            fx = hx - 60 + f * 30
            fy = hy - 44
            flen = [40, 56, 60, 52, 36][f]
            d.line([(fx, fy), (fx + flip * 6, fy - flen)], fill=PAL['skin_s'], width=5)
            d.ellipse([fx - 6, fy - flen - 6, fx + 6, fy - flen + 6], fill=PAL['skin'], outline=PAL['ink'], width=2)
        for v in range(3):
            vx = hx - 30 + v * 30
            d.line([(vx, hy + 10), (vx + 16, hy - 16)], fill=PAL['skin_s'], width=2)


def draw_water_closeup(d, warmth=0.5, lx=0.5, ly=0.5):
    """Detail: close-up of water surface with reflections."""
    d.rectangle([0, 0, SW, SH], fill=PAL['water'])


def draw_door_closeup(d, state='ajar', warmth=0.3):
    """Detail: close-up of the sliding door."""
    d.rectangle([0, 0, SW, SH], fill=PAL['bg_w'])
    d.rectangle([int(SW * 0.1), 0, int(SW * 0.15), SH], fill=PAL['wood_d'], outline=PAL['ink'], width=3)
    d.rectangle([int(SW * 0.85), 0, int(SW * 0.9), SH], fill=PAL['wood_d'], outline=PAL['ink'], width=3)
    d.rectangle([int(SW * 0.1), 0, int(SW * 0.9), int(SH * 0.05)], fill=PAL['wood_d'], outline=PAL['ink'], width=2)
    d.rectangle([int(SW * 0.1), int(SH * 0.95), int(SW * 0.9), SH], fill=PAL['wood_d'], outline=PAL['ink'], width=2)
    panel_x = int(SW * 0.15)
    panel_w = int(SW * 0.7)
    d.rectangle([panel_x, int(SH * 0.05), panel_x + panel_w, int(SH * 0.95)],
                fill=PAL['wood'], outline=PAL['ink'], width=3)
    for i in range(10):
        gy = int(SH * 0.1 + i * (SH * 0.8 / 10))
        d.line([(panel_x + 10, gy), (panel_x + panel_w - 10, gy)], fill=PAL['wood_d'], width=1)
    for i in range(1, 4):
        vx = panel_x + i * panel_w // 4
        d.line([(vx, int(SH * 0.05)), (vx, int(SH * 0.95))], fill=PAL['wood_d'], width=1)
    hx = panel_x + panel_w // 2
    hy = int(SH * 0.5)
    d.rectangle([hx - 24, hy - 40, hx + 24, hy + 40], fill=PAL['wood_d'], outline=PAL['ink'], width=2)
    if state == 'ajar':
        gap = int(SW * 0.06)
        d.rectangle([panel_x + panel_w, int(SH * 0.05), panel_x + panel_w + gap, int(SH * 0.95)],
                    fill=PAL['indigo_d'])
        d.rectangle([panel_x + panel_w + 4, int(SH * 0.1), panel_x + panel_w + gap - 4, int(SH * 0.9)],
                    fill=(30, 35, 55, 255))


def draw_steam_closeup(d, drift=0, density=1.0):
    """Detail: close-up of steam leaking along eye line."""
    d.rectangle([0, 0, SW, SH], fill=PAL['indigo_d'])


def compose_cut(board, cut_id):
    """Main composition dispatcher for a single cut."""
    loc = board.get('location', 'wash')
    framing = board.get('framing', 'wide')
    focus = board.get('focus', 'room')
    pose = board.get('pose', 'stand')
    facing = board.get('facing', 'left')
    px = board.get('person_x', 0.5)
    py = board.get('person_y', 0.8)
    ps = board.get('person_scale', 0.5)
    flame_s = board.get('flame', 'none')
    door_s = board.get('door', 'closed')
    warmth = board.get('warmth', 0.3)
    lx = board.get('light_x', 0.5)
    ly = board.get('light_y', 0.5)
    vantage = board.get('vantage', 'frontal')

    img = Image.new('RGBA', (SW, SH), PAL['bg'][:3] + (255,))
    d = ImageDraw.Draw(img, 'RGBA')

    # Detail/close-up routing
    if framing == 'detail':
        if focus == 'flame':
            draw_flame_closeup(d, flame_s, warmth)
        elif focus == 'water':
            draw_water_closeup(d, warmth, lx, ly)
        elif focus == 'door':
            draw_door_closeup(d, door_s, warmth)
        elif focus == 'steam':
            drift = 20 if door_s == 'ajar' else 0
            draw_steam_closeup(d, drift, warmth + 0.5)
        elif focus == 'person':
            draw_fingers_closeup(d, warmth)
        else:
            draw_flame_closeup(d, flame_s, warmth)
    elif framing == 'close' and focus == 'person':
        # Draw location's soft tiled/steamy wall background first
        if loc == 'bath':
            # Warm dark bathhouse tile wall + frosted glass glow
            d.rectangle([0, 0, SW, SH], fill=PAL['bg_b'])
            draw_tile_wall(d, 0, 0, SW, SH, tw=96, th=72, base=PAL['indigo_d'])
            # Frosted glass glow in upper area
            gx, gy, gw, gh = int(SW * 0.2), int(SH * 0.02), int(SW * 0.6), int(SH * 0.2)
            glow = lerp_c(PAL['glass_f'], PAL['flame_w'], warmth * 0.5)
            d.rectangle([gx, gy, gx + gw, gy + gh], fill=glow, outline=PAL['ink'], width=2)
        elif loc == 'passage':
            d.rectangle([0, 0, SW, SH], fill=PAL['bg_p'])
            draw_tile_wall(d, 0, 0, SW, int(SH * 0.65), tw=80, th=60, base=PAL['concrete'])
        else:
            # Default wash background
            draw_wash_bg(d, warmth, lx, ly, door_s=door_s, framing='close', vantage=vantage)

        # Determine closed_eyes: True when pose == 'sit' and warmth >= 0.7, or cut_id >= 21
        closed_eyes = (pose == 'sit' and warmth >= 0.7) or (cut_id >= 21)

        # Make portrait MUCH larger and center face around (SW // 2, int(SH * 0.44))
        portrait_scale = max(2.6, ps * 2.2) * SS
        face_cx = SW // 2
        face_cy = int(SH * 0.44)
        draw_sato_portrait(d, face_cx, face_cy, portrait_scale, facing, warmth, lx, closed_eyes=closed_eyes)
    elif framing == 'close':
        # Close on prop: use detail renderers scaled up
        if focus == 'flame':
            draw_flame_closeup(d, flame_s, warmth)
        elif focus == 'water':
            draw_water_closeup(d, warmth, lx, ly)
        elif focus == 'door':
            draw_door_closeup(d, door_s, warmth)
        elif focus == 'steam':
            drift = 20 if door_s == 'ajar' else 0
            draw_steam_closeup(d, drift, warmth + 0.5)
        else:
            draw_flame_closeup(d, flame_s, warmth)
    else:
        # Full scene compositions (wide / medium)
        person_cx = int(px * SW)
        person_cy = int(py * SH)

        if loc == 'wash':
            draw_wash_bg(d, warmth, lx, ly, door_s=door_s, framing=framing, vantage=vantage)
            if flame_s != 'none':
                shelf_x = int(SW * 0.85)
                shelf_y = int(SH * 0.73)
                draw_shelf_flame(d, shelf_x, shelf_y, flame_s, scale=(0.8 + warmth * 0.4) * SS)
            if pose != 'none':
                person_cy = max(person_cy, int(SH * 0.72))
                detail = 1.0 if framing in ('medium', 'close') else 0.6
                draw_sato(d, person_cx, person_cy, ps * SS, pose, facing, detail)

        elif loc == 'bath':
            bath_x, bath_y, bath_w, bath_h = draw_bath_bg(d, warmth, lx, ly)
            if pose != 'none':
                person_cx = int(px * SW)
                person_cy = int(py * SH)
                # Clamp Sato's feet/seat anchor to the wooden bath rim
                # Never draw Sato floating inside the middle of the bath water rectangle
                if person_cy >= bath_y and person_cy <= bath_y + bath_h:
                    # Inside the bath water area — clamp to rim
                    if py >= 0.55:
                        person_cy = bath_y + bath_h + 10
                    else:
                        person_cy = bath_y - 4
                if pose == 'sit':
                    person_cx = bath_x + bath_w + 40
                    if person_cy < bath_y or person_cy > bath_y + bath_h:
                        pass  # already clamped or outside
                    else:
                        person_cy = bath_y + bath_h + 10
                detail = 1.0 if framing in ('medium', 'close') else 0.6
                draw_sato(d, person_cx, person_cy, ps * SS, pose, facing, detail)

        elif loc == 'passage':
            draw_passage_bg(d, warmth)
            if pose != 'none':
                person_cx = int(px * SW)
                person_cy = int(py * SH)
                person_cy = max(person_cy, int(SH * 0.72))
                draw_sato(d, person_cx, person_cy, ps * SS, pose, facing, 0.5)

        # Medium framing zoom: crop a 0.58x window centered around person
        if framing == 'medium' and pose != 'none':
            crop_cx = person_cx
            crop_cy = person_cy - 60 * SS
            crop_w = int(SW * 0.58)
            crop_h = int(SH * 0.58)
            # Clamp crop window within bounds
            crop_x0 = max(0, min(crop_cx - crop_w // 2, SW - crop_w))
            crop_y0 = max(0, min(crop_cy - crop_h // 2, SH - crop_h))
            crop_x1 = crop_x0 + crop_w
            crop_y1 = crop_y0 + crop_h
            img = img.crop((crop_x0, crop_y0, crop_x1, crop_y1))
            img = img.resize((SW, SH), Image.Resampling.LANCZOS)

    # Overlay for translucent elements (steam, sheen, reflections, warm glow)
    overlay = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))

    # Floor sheen for wash
    if framing != 'detail' and loc == 'wash':
        rng = random.Random(cut_id + 100)
        for i in range(8):
            sx = rng.randint(40, SW - 120)
            sy = rng.randint(int(SH * 0.65), SH - 40)
            ew = rng.randint(40, 100)
            eh = max(4, rng.randint(6, 16))
            ImageDraw.Draw(overlay).ellipse([sx, sy, sx + ew, sy + eh], fill=(80, 88, 110, 30))

    # Water reflections for bath
    if framing != 'detail' and loc == 'bath':
        rng = random.Random(cut_id + 200)
        bath_x, bath_y = int(SW * 0.1), int(SH * 0.45)
        bath_w, bath_h = int(SW * 0.75), int(SH * 0.4)
        for i in range(6):
            rx = rng.randint(bath_x + 20, bath_x + bath_w - 80)
            ry = rng.randint(bath_y + 10, bath_y + bath_h - 20)
            rw = rng.randint(40, 120)
            ImageDraw.Draw(overlay).ellipse([rx, ry, rx + rw, ry + 8], fill=PAL['water_l'])

    # Steam for wash
    if framing not in ('detail',) and loc == 'wash':
        drift = 25 if door_s == 'ajar' else 0
        draw_steam_overlay(overlay, (0, 0, SW, int(SH * 0.4)), count=10, drift=drift,
                           seed=cut_id, density=0.6 + warmth * 0.3)

    # Steam for bath
    if framing not in ('detail',) and loc == 'bath':
        drift = 15 if door_s == 'ajar' else 0
        draw_steam_overlay(overlay, (0, 0, SW, int(SH * 0.5)), count=14, drift=drift,
                           seed=cut_id + 50, density=0.8 + warmth * 0.4)

    # Passage puddles
    if framing != 'detail' and loc == 'passage':
        rng = random.Random(cut_id + 300)
        for i in range(4):
            ppx = rng.randint(40, int(SW * 0.45))
            ppy = rng.randint(int(SH * 0.7), SH - 30)
            pw = rng.randint(30, 90)
            ImageDraw.Draw(overlay).ellipse([ppx, ppy, ppx + pw, ppy + 12], fill=PAL['puddle'])

    # Passage steam from roof
    if framing != 'detail' and loc == 'passage':
        rng = random.Random(cut_id + 400)
        for i in range(6):
            sx = rng.randint(int(SW * 0.55), SW - 60)
            sy = rng.randint(0, int(SH * 0.15))
            ew = rng.randint(40, 100)
            eh = rng.randint(12, 30)
            ImageDraw.Draw(overlay).ellipse([sx, sy, sx + ew, sy + eh], fill=(100, 105, 125, 25))

    # Passage extra steam from compose
    if framing != 'detail' and loc == 'passage' and pose != 'none':
        rng = random.Random(cut_id + 900)
        for i in range(4):
            sx = rng.randint(int(SW * 0.55), SW - 80)
            sy = rng.randint(0, 60)
            ew = rng.randint(50, 120)
            eh = rng.randint(20, 80)
            ImageDraw.Draw(overlay).ellipse([sx, sy, sx + ew, sy + eh], fill=(90, 95, 115, 20))

    # Blur overlay for soft atmospheric look
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=8 * SS))
    img = Image.alpha_composite(img, overlay)

    # Warm glow overlay
    img = warm_tint(img, warmth, lx, ly)

    # Downsample to final resolution
    img = img.resize((W, H), Image.Resampling.LANCZOS)

    # Subtle grain
    img = grain(img, seed=cut_id, strength=5)

    return img


def render_pilot(root):
    """Draw a standalone representative pilot frame."""
    board = {
        'location': 'wash', 'framing': 'medium', 'vantage': 'frontal',
        'focus': 'flame', 'pose': 'kneel', 'facing': 'right',
        'person_x': 0.65, 'person_y': 0.78, 'person_scale': 0.7,
        'flame': 'guttering', 'door': 'ajar',
        'warmth': 0.45, 'light_x': 0.85, 'light_y': 0.72
    }
    img = compose_cut(board, 0)
    out = os.path.join(root, '.work', 'pilot.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out)
    print(f"Pilot written to {out}")


def main():
    args = sys.argv[1:]
    pilot_mode = '--pilot' in args
    positional = [a for a in args if not a.startswith('--')]

    if not positional:
        print("Usage: script.py ROOT [--pilot]", file=sys.stderr)
        sys.exit(1)

    root = positional[0]

    if pilot_mode:
        render_pilot(root)
        return

    all_cuts = []
    for i in range(1, 6):
        path = os.path.join(root, '.work', f'cuts-{i}.json')
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                cuts = json.load(f)
                all_cuts.extend(cuts)

    if not all_cuts:
        print("No cuts found. Use --pilot for standalone test.", file=sys.stderr)
        sys.exit(1)

    boards_dir = os.path.join(root, 'boards')
    os.makedirs(boards_dir, exist_ok=True)

    for idx, cut in enumerate(all_cuts[:26]):
        cut_id = cut.get('id', idx + 1)
        board = cut.get('board', {})
        seed = idx + 1 if isinstance(cut_id, str) else cut_id
        img = compose_cut(board, seed)
        if isinstance(cut_id, str):
            fname = f'{cut_id}.png'
        else:
            fname = f"C{cut_id:03d}.png"
        img.save(os.path.join(boards_dir, fname))
        print(f"  {fname}")

    print(f"Rendered {min(len(all_cuts), 26)} storyboard frames to {boards_dir}")


if __name__ == '__main__':
    main()
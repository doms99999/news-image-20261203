#!/usr/bin/env python3
import os
from PIL import Image, ImageDraw, ImageFont

# Colors
BG_COLOR = (247, 241, 227)       # #f7f1e3 cream newsprint
NAVY = (22, 40, 63)              # #16283f ink navy
RED = (179, 32, 44)              # #b3202c accent red
WHITE = (255, 255, 255)
PANEL_BG = (255, 253, 246)       # #fffdf6 white-ish card background
GREEN = (46, 125, 50)            # #2e7d32 confirmed badge
OLIVE = (122, 100, 20)           # #7a6414 reported badge
GRAY_NAVY = (80, 95, 115)
BORDER_COLOR = (22, 40, 63)
MAP_DOT = (215, 205, 185)
MAP_BG = (242, 236, 220)
DATE_CHECK_BG = (253, 235, 235)
DATE_CHECK_BORDER = (179, 32, 44)

# Fonts
PROG_DIR = os.path.dirname(os.path.realpath(__file__))
FONT_DIR = os.path.join(PROG_DIR, "fonts")
SYS_FONT_DIR = "/usr/share/fonts/truetype/liberation"

def _resolve_font(filename):
    bundled = os.path.join(FONT_DIR, filename)
    if os.path.exists(bundled):
        return bundled
    return os.path.join(SYS_FONT_DIR, filename)

SERIF = _resolve_font("LiberationSerif-Regular.ttf")
SERIF_BOLD = _resolve_font("LiberationSerif-Bold.ttf")
SERIF_ITALIC = _resolve_font("LiberationSerif-Italic.ttf")
SANS = _resolve_font("LiberationSans-Regular.ttf")
SANS_BOLD = _resolve_font("LiberationSans-Bold.ttf")

def get_font(path, size):
    return ImageFont.truetype(path, max(6, float(size)))

def text_width(draw, text, font):
    return draw.textlength(text, font=font)

def word_wrap(draw, text, font, max_width):
    words = text.split()
    lines = []
    current_line = []
    for word in words:
        test_line = " ".join(current_line + [word])
        if text_width(draw, test_line, font) <= max_width or not current_line:
            current_line.append(word)
        else:
            lines.append(" ".join(current_line))
            current_line = [word]
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def auto_fit(draw, text, font_path, max_width, max_height, start_size=24, min_size=10):
    size = float(start_size)
    while size >= min_size:
        font = get_font(font_path, size)
        lines = word_wrap(draw, text, font, max_width)
        ascent, descent = font.getmetrics()
        line_height = ascent + descent
        total_height = len(lines) * line_height
        if total_height <= max_height:
            return font, lines
        size -= 0.5
    return get_font(font_path, min_size), word_wrap(draw, text, get_font(font_path, min_size), max_width)

def fit_single_line(draw, text, font_path, max_width, start_size=9.5, min_size=8.0):
    size = float(start_size)
    while size >= min_size:
        font = get_font(font_path, size)
        if text_width(draw, text, font) <= max_width:
            return font
        size -= 0.25
    return get_font(font_path, min_size)

def fit_chip_label(draw, text, max_width, start_size=8.5, min_size=8.0):
    size = float(start_size)
    while size >= min_size:
        font = get_font(SANS_BOLD, size)
        if text_width(draw, text, font) <= max_width:
            return font
        size -= 0.25
    return get_font(SANS_BOLD, min_size)

def draw_badge(draw, x, y, status, font):
    if status == "CONFIRMED":
        bg = GREEN
        txt = "CONFIRMED"
    elif status == "OFFICIAL":
        bg = NAVY
        txt = "OFFICIAL"
    else:
        bg = OLIVE
        txt = "REPORTED"
    
    pad_x, pad_y = 5, 2
    tw = text_width(draw, txt, font)
    ascent, descent = font.getmetrics()
    th = ascent + descent
    w = tw + pad_x * 2
    h = th + pad_y * 2
    
    draw.rounded_rectangle([x - w, y, x, y + h], radius=3, fill=bg)
    draw.text((x - w + pad_x, y + pad_y - 1), txt, fill=WHITE, font=font)
    return w, h

def draw_hero_scene(draw, bx, by, bw, bh, card_id):
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(235, 227, 210))
    
    if card_id == 1:
        # Classical bank building with pediment, 4 distinct cream vertical columns under pediment, steps, rising sun disc
        sun_cx, sun_cy = bx + bw // 2, by + 35
        draw.ellipse([sun_cx - 22, sun_cy - 22, sun_cx + 22, sun_cy + 22], fill=(245, 190, 110))
        step_y = by + bh - 15
        for i in range(3):
            draw.rectangle([bx + 20 + i*10, step_y + i*4, bx + bw - 20 - i*10, step_y + i*4 + 4], fill=NAVY)
        p_top = by + 28
        p_left = bx + 45
        p_right = bx + bw - 45
        p_bottom = by + 50
        
        # Two small trees flanking the steps
        for tx in [bx + 12, bx + bw - 18]:
            draw.line([tx, step_y + 12, tx, step_y + 4], fill=NAVY, width=2)
            draw.ellipse([tx - 6, step_y - 2, tx + 6, step_y + 8], fill=(46, 125, 50))
            
        # Building face behind columns (NAVY wall) with grid of small cream windows
        draw.rectangle([p_left + 4, p_bottom + 6, p_right - 4, step_y], fill=NAVY)
        for wy in range(p_bottom + 10, step_y - 6, 8):
            for wx in range(p_left + 10, p_right - 10, 10):
                draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(250, 245, 232))

        draw.polygon([(bx + bw//2, p_top), (p_left, p_bottom), (p_right, p_bottom)], fill=NAVY)
        draw.rectangle([p_left, p_bottom, p_right, p_bottom + 6], fill=NAVY)
        
        # Small flag on a pole above the pediment
        draw.line([bx + bw//2, p_top, bx + bw//2, p_top - 12], fill=NAVY, width=1)
        draw.polygon([(bx + bw//2, p_top - 12), (bx + bw//2 + 10, p_top - 9), (bx + bw//2, p_top - 6)], fill=(179, 32, 44))

        # 4 distinct cream vertical columns under the pediment
        col_y1 = p_bottom + 6
        col_y2 = step_y
        col_w = 12
        col_spacing = (p_right - p_left - 4 * col_w) // 5
        cx_curr = p_left + col_spacing
        for _ in range(4):
            draw.rectangle([cx_curr, col_y1, cx_curr + col_w, col_y2], fill=(250, 245, 232))
            cx_curr += col_w + col_spacing

        # Door between the middle columns at the steps
        door_x = p_left + int(col_spacing * 2.5 + col_w * 2) - 4
        draw.rectangle([door_x, step_y - 14, door_x + 8, step_y], fill=NAVY)

    elif card_id == 2:
        draw.rectangle([bx + 10, by + 30, bx + bw - 10, by + bh - 8], fill=(50, 130, 70))
        for sx in range(bx + 20, bx + bw - 10, 24):
            draw.rectangle([sx, by + 30, sx + 12, by + bh - 8], fill=(60, 145, 80))
            
        # White field lines: centre line and centre circle arc
        draw.line([bx + bw//2, by + 30, bx + bw//2, by + bh - 8], fill=WHITE, width=1)
        draw.arc([bx + bw//2 - 14, by + 40, bx + bw//2 + 14, by + bh - 18], start=0, end=360, fill=WHITE, width=1)
        
        # Row of tiny spectator dots along the top edge
        for spx in range(bx + 12, bx + bw - 10, 6):
            draw.point([spx, by + 32], fill=WHITE)
            
        draw.rectangle([bx + 15, by + 45, bx + 22, by + bh - 20], outline=WHITE, width=2)
        
        # Net mesh (thin white cross-hatch) inside the goal frame
        for gx in range(bx + 17, bx + 22, 2):
            draw.line([gx, by + 45, gx, by + bh - 20], fill=WHITE, width=1)
        for gy in range(by + 47, by + bh - 20, 3):
            draw.line([bx + 15, gy, bx + 22, gy], fill=WHITE, width=1)

        draw.line([bx + 22, by + 45, bx + 32, by + 52], fill=WHITE, width=2)
        draw.line([bx + 22, by + bh - 20, bx + 32, by + bh - 24], fill=WHITE, width=2)
        
        # Dotted white trail behind the ball
        for dt_x in [bx + bw//2 - 8, bx + bw//2 - 14, bx + bw//2 - 20]:
            draw.point([dt_x, by + 59], fill=WHITE)
            draw.point([dt_x, by + 58], fill=WHITE)

        draw.ellipse([bx + bw//2 - 4, by + 55, bx + bw//2 + 4, by + 63], fill=WHITE)
        for px in [bx + 25, bx + bw - 35]:
            draw.line([px, by + 55, px, by + 15], fill=NAVY, width=2)
            draw.rectangle([px - 8, by + 12, px + 8, by + 18], fill=NAVY)

    elif card_id == 3:
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(15, 25, 40))
        
        # Scattered small 4-point stars in the sky & small crescent moon top-right
        for st_x, st_y in [(bx + 30, by + 10), (bx + 80, by + 12), (bx + 130, by + 8), (bx + 250, by + 14), (bx + 290, by + 8)]:
            draw.line([st_x - 3, st_y, st_x + 3, st_y], fill=WHITE, width=1)
            draw.line([st_x, st_y - 3, st_x, st_y + 3], fill=WHITE, width=1)
            
        moon_x, moon_y = bx + bw - 22, by + 14
        draw.ellipse([moon_x - 7, moon_y - 7, moon_x + 7, moon_y + 7], fill=(230, 210, 120))
        draw.ellipse([moon_x - 4, moon_y - 8, moon_x + 10, moon_y + 6], fill=(15, 25, 40))

        buildings = [
            (bx + 15, by + 35, 40, 43),
            (bx + 60, by + 20, 50, 58),
            (bx + 115, by + 40, 35, 38),
            (bx + 155, by + 15, 55, 63),
            (bx + 215, by + 30, 45, 48),
            (bx + 265, by + 25, 42, 53)
        ]
        for bx1, by1, bw1, bh1 in buildings:
            draw.rectangle([bx1, by1, bx1 + bw1, by1 + bh1], fill=(25, 38, 55))
            for wy in range(by1 + 6, by1 + bh1 - 8, 8):
                for wx in range(bx1 + 6, bx1 + bw1 - 6, 8):
                    draw.rectangle([wx, wy, wx + 4, wy + 4], fill=(230, 210, 120))
                    
        # A few more lit yellow windows on darkest buildings
        for bx1, by1, bw1, bh1 in [buildings[0], buildings[2]]:
            for wy in range(by1 + 10, by1 + bh1 - 4, 6):
                draw.rectangle([bx1 + 4, wy, bx1 + 8, wy + 3], fill=(230, 210, 120))
                draw.rectangle([bx1 + bw1 - 8, wy, bx1 + bw1 - 4, wy + 3], fill=(230, 210, 120))

        burst_x, burst_y = bx + 180, by + 25
        draw.ellipse([burst_x - 14, burst_y - 14, burst_x + 14, burst_y + 14], fill=(220, 100, 20))
        draw.ellipse([burst_x - 7, burst_y - 7, burst_x + 7, burst_y + 7], fill=(255, 200, 50))
        
        # Second smaller orange explosion glow at a different building
        burst2_x, burst2_y = bx + 85, by + 32
        draw.ellipse([burst2_x - 10, burst2_y - 10, burst2_x + 10, burst2_y + 10], fill=(220, 100, 20))
        draw.ellipse([burst2_x - 5, burst2_y - 5, burst2_x + 5, burst2_y + 5], fill=(255, 200, 50))

        for dx, dy in [(bx + 90, by + 15), (bx + 230, by + 18)]:
            draw.line([dx - 6, dy - 2, dx + 6, dy - 2], fill=WHITE, width=2)
            draw.line([dx, dy - 5, dx, dy + 2], fill=WHITE, width=2)

def draw_small_scene(draw, bx, by, bw, bh, card_id):
    draw.rectangle([bx, by, bx + bw, by + bh], fill=(238, 230, 214))
    
    if card_id == 4:
        for i in range(4):
            rx = bx + 12 + i * 42
            ry = by + 22
            draw.polygon([(rx, ry + 16), (rx + 18, ry), (rx + 36, ry + 16)], fill=NAVY)
            draw.rectangle([rx + 4, ry + 16, rx + 32, by + bh - 4], fill=(180, 172, 155))
            
        # One small hut (triangle roof + rectangle) at the foot of the leftmost mountain
        hut_rx = bx + 16
        draw.rectangle([hut_rx + 4, by + bh - 12, hut_rx + 14, by + bh - 4], fill=NAVY)
        draw.polygon([(hut_rx, by + bh - 12), (hut_rx + 9, by + bh - 18), (hut_rx + 18, by + bh - 12)], fill=(179, 32, 44))

        # Small pale sun disc top-right & one small bird silhouette (two short arcs) in sky
        draw.ellipse([bx + bw - 32, by + 6, bx + bw - 14, by + 24], fill=(245, 220, 170))
        bird_x, bird_y = bx + bw // 2 - 10, by + 10
        draw.arc([bird_x, bird_y, bird_x + 8, bird_y + 6], start=180, end=360, fill=NAVY, width=1)
        draw.arc([bird_x + 7, bird_y, bird_x + 15, bird_y + 6], start=180, end=360, fill=NAVY, width=1)

        for sx in [bx + 60, bx + 130]:
            draw.ellipse([sx - 8, by + 8, sx + 8, by + 22], fill=(160, 160, 160))
            draw.ellipse([sx - 12, by + 2, sx + 4, by + 14], fill=(180, 180, 180))

    elif card_id == 5:
        # Hall with red roof and flag
        hx, hy = bx + 75, by + 10
        draw.rectangle([hx, hy + 14, hx + 85, by + bh - 4], fill=(220, 212, 195))
        draw.polygon([(hx - 5, hy + 14), (hx + 42, hy), (hx + 90, hy + 14)], fill=RED)
        draw.line([hx + 42, hy, hx + 42, hy - 8], fill=NAVY, width=1)
        draw.rectangle([hx + 42, hy - 8, hx + 50, hy - 4], fill=RED)
        # Train: 3 separate cars with small window squares
        tx, ty = bx + 10, by + 26
        for c in range(3):
            car_x = tx + c * 22
            draw.rectangle([car_x, ty, car_x + 20, ty + 14], fill=(30, 75, 45))
            for wx in [car_x + 3, car_x + 11]:
                draw.rectangle([wx, ty + 3, wx + 5, ty + 8], fill=(240, 240, 200))

    elif card_id == 6:
        dx, dy = bx + bw // 2, by + 24
        # Thin dark slot on top of the ballot box
        draw.line([dx - 10, dy + 2, dx + 10, dy + 2], fill=NAVY, width=2)
        
        draw.arc([dx - 35, dy - 15, dx + 35, dy + 25], start=180, end=360, fill=(130, 122, 105), width=3)
        draw.rectangle([dx - 22, dy + 5, dx + 22, by + bh - 4], fill=(130, 122, 105))
        bx_paper = bx + 45
        draw.rectangle([bx_paper, by + 10, bx_paper + 100, by + bh - 4], fill=WHITE, outline=NAVY, width=1)
        
        # Three short horizontal lines on the ballot paper below the circles
        for ly in [by + 36, by + 40, by + 44]:
            draw.line([bx_paper + 12, ly, bx_paper + 85, ly], fill=(150, 150, 150), width=1)

        font_s = get_font(SANS_BOLD, 11)
        draw.ellipse([bx_paper + 12, by + 16, bx_paper + 28, by + 32], outline=RED, width=2)
        
        # Small red tick mark inside the circled '1'
        draw.line([bx_paper + 15, by + 24, bx_paper + 19, by + 28], fill=RED, width=2)
        draw.line([bx_paper + 19, by + 28, bx_paper + 25, by + 20], fill=RED, width=2)

        draw.text((bx_paper + 17, by + 17), "1", fill=NAVY, font=font_s)
        draw.ellipse([bx_paper + 55, by + 16, bx_paper + 71, by + 32], outline=NAVY, width=2)
        draw.text((bx_paper + 60, by + 17), "2", fill=NAVY, font=font_s)

    elif card_id == 7:
        for wy in [by + 28, by + 36]:
            draw.arc([bx + 10, wy, bx + 90, wy + 16], start=0, end=180, fill=NAVY, width=2)
            draw.arc([bx + 90, wy, bx + 170, wy + 16], start=0, end=180, fill=NAVY, width=2)
        draw.polygon([(bx + 30, by + 26), (bx + 140, by + 26), (bx + 125, by + 40), (bx + 45, by + 40)], fill=NAVY)
        draw.rectangle([bx + 70, by + 16, bx + 100, by + 26], fill=NAVY)
        draw.line([bx + 110, by + 38, bx + 170, by + 10], fill=RED, width=3)
        draw.polygon([(bx + 170, by + 10), (bx + 160, by + 10), (bx + 170, by + 20)], fill=RED)

    elif card_id == 8:
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(12, 18, 28))
        import math
        cx, cy = bx + bw // 2, by + bh // 2
        for i in range(40):
            angle = i * 0.35
            r = i * 1.1
            px = int(cx + r * math.cos(angle))
            py = int(cy + r * math.sin(angle))
            draw.ellipse([px - 1, py - 1, px + 2, py + 2], fill=(220, 230, 255))
        sat_x, sat_y = bx + 140, by + 14
        draw.rectangle([sat_x, sat_y, sat_x + 12, sat_y + 6], fill=WHITE)
        draw.line([sat_x - 6, sat_y + 3, sat_x, sat_y + 3], fill=(150, 170, 200), width=2)
        draw.line([sat_x + 12, sat_y + 3, sat_x + 18, sat_y + 3], fill=(150, 170, 200), width=2)

    elif card_id == 9:
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(190, 195, 205))
        # Two wavy water lines under the hull
        for wy in [by + 34, by + 40]:
            draw.arc([bx + 15, wy - 3, bx + 95, wy + 3], start=0, end=180, fill=NAVY, width=2)
            draw.arc([bx + 95, wy - 3, bx + 175, wy + 3], start=180, end=360, fill=NAVY, width=2)
        # Hull as a filled trapezoid (wider at top)
        hx_center = bx + 95
        draw.polygon([
            (hx_center - 28, by + 22), 
            (hx_center + 28, by + 22), 
            (hx_center + 18, by + 33), 
            (hx_center - 18, by + 33)
        ], fill=(130, 60, 40))
        # Vertical mast
        draw.line([hx_center, by + 8, hx_center, by + 22], fill=NAVY, width=2)
        # White triangle sail
        draw.polygon([
            (hx_center, by + 8), 
            (hx_center + 22, by + 18), 
            (hx_center, by + 22)
        ], fill=WHITE)

    elif card_id == 10:
        # Capitol dome: semicircle dome on a columned base on the left, and shield on the right
        cx, cy_dome = bx + 50, by + 20
        draw.rectangle([cx - 16, cy_dome + 8, cx + 16, by + bh - 4], fill=NAVY)
        for col_x in [cx - 10, cx - 3, cx + 4]:
            draw.line([col_x, cy_dome + 10, col_x, by + bh - 6], fill=(238, 230, 214), width=1)
        draw.arc([cx - 16, cy_dome - 6, cx + 16, cy_dome + 12], start=180, end=360, fill=NAVY, width=2)
        draw.pieslice([cx - 16, cy_dome - 6, cx + 16, cy_dome + 12], 180, 360, fill=NAVY)
        
        sx, sy = rgb = bx + 125, by + 14
        draw.polygon([(sx, sy), (sx + 22, sy), (sx + 22, sy + 18), (sx + 11, sy + 28), (sx, sy + 18)], fill=RED)
        draw.text((sx + 7, sy + 4), "★", fill=WHITE, font=get_font(SANS_BOLD, 12))

    elif card_id == 11:
        ax, ay = bx + 15, by + 10
        draw.rectangle([ax, ay + 12, ax + 90, by + bh - 4], fill=(150, 142, 125))
        for cx_col in [ax + 15, ax + 40, ax + 65]:
            draw.rectangle([cx_col, ay + 16, cx_col + 8, by + bh - 6], fill=NAVY)
            
        # Grid of small windows on the building face
        for wy in range(ay + 18, by + bh - 8, 8):
            for wx in range(ax + 4, ax + 85, 10):
                if not any(cx_col <= wx <= cx_col + 8 for cx_col in [ax + 15, ax + 40, ax + 65]):
                    draw.rectangle([wx, wy, wx + 4, wy + 4], fill=(238, 230, 214))

        # Small dome (semicircle + tiny spire) on the roof centre
        dome_cx = ax + 45
        dome_cy = ay + 12
        draw.arc([dome_cx - 10, dome_cy - 10, dome_cx + 10, dome_cy], start=180, end=360, fill=NAVY, width=2)
        draw.pieslice([dome_cx - 10, dome_cy - 10, dome_cx + 10, dome_cy], 180, 360, fill=NAVY)
        draw.line([dome_cx, dome_cy - 10, dome_cx, dome_cy - 15], fill=NAVY, width=1)

        # Small vertical tricolore flag (blue-white-red stripes) on a pole above the building
        flag_x = ax + 15
        draw.line([flag_x, ay + 12, flag_x, ay + 2], fill=NAVY, width=1)
        draw.rectangle([flag_x, ay + 2, flag_x + 3, ay + 7], fill=NAVY)
        draw.rectangle([flag_x + 3, ay + 2, flag_x + 6, ay + 7], fill=WHITE)
        draw.rectangle([flag_x + 6, ay + 2, flag_x + 9, ay + 7], fill=RED)

        dx, dy = bx + 115, by + 8
        draw.rectangle([dx, dy, dx + 55, dy + 32], fill=WHITE, outline=NAVY, width=1)
        draw.text((dx + 8, dy + 8), "49.3", fill=RED, font=get_font(SANS_BOLD, 14))

    elif card_id == 12:
        draw.arc([bx - 20, by + 26, bx + bw + 20, by + 76], start=190, end=350, fill=NAVY, width=2)
        
        # Second wider arc below the existing arc suggesting Earth's curve
        draw.arc([bx - 30, by + 34, bx + bw + 30, by + 90], start=190, end=350, fill=NAVY, width=1)
        
        # Scatter of tiny white stars across the dark sky area
        for st_x, st_y in [(bx + 15, by + 8), (bx + 40, by + 12), (bx + 75, by + 6), (bx + 115, by + 10), (bx + 155, by + 7), (bx + 175, by + 14)]:
            draw.point([st_x, st_y], fill=WHITE)

        # Centred in upper half: sat_cx = bx + bw // 2, sat_cy = by + 17
        sat_cx, sat_cy = bx + bw // 2, by + 17
        # Dark navy body rectangle about 26x10px
        draw.rectangle([sat_cx - 13, sat_cy - 5, sat_cx + 13, sat_cy + 5], fill=NAVY)
        # Lighter window dot
        draw.rectangle([sat_cx - 3, sat_cy - 2, sat_cx + 3, sat_cy + 2], fill=(238, 230, 214))
        # Two red solar-panel rectangles about 20x8px attached on each side with thin gaps
        draw.rectangle([sat_cx - 35, sat_cy - 4, sat_cx - 15, sat_cy + 4], fill=RED)
        draw.rectangle([sat_cx + 15, sat_cy - 4, sat_cx + 35, sat_cy + 4], fill=RED)
        # Small shield outline below-left
        shx, shy = bx + 12, by + 24
        draw.polygon([(shx, shy), (shx + 10, shy), (shx + 10, shy + 10), (shx + 5, shy + 15), (shx, shy + 10)], outline=NAVY, width=2)

    elif card_id == 13:
        draw.ellipse([bx + 15, by + 8, bx + 45, by + 38], fill=(240, 140, 30))
        
        # Short straight sun rays around the sun disc
        sun_cx, sun_cy = bx + 30, by + 23
        for angle_deg in range(0, 360, 45):
            import math
            rad = math.radians(angle_deg)
            x1 = int(sun_cx + 16 * math.cos(rad))
            y1 = int(sun_cy + 16 * math.sin(rad))
            x2 = int(sun_cx + 21 * math.cos(rad))
            y2 = int(sun_cy + 21 * math.sin(rad))
            draw.line([x1, y1, x2, y2], fill=(240, 140, 30), width=2)

        # Three wavy horizontal heat-shimmer lines above the rooftops
        for hsy in [by + 16, by + 20, by + 24]:
            draw.arc([bx + 55, hsy - 2, bx + 135, hsy + 2], start=0, end=180, fill=(200, 120, 20), width=1)
            draw.arc([bx + 135, hsy - 2, bx + 175, hsy + 2], start=180, end=360, fill=(200, 120, 20), width=1)

        tx, ty = bx + bw - 35, by + 8
        draw.rectangle([tx, ty, tx + 8, ty + 28], outline=NAVY, width=1, fill=WHITE)
        draw.ellipse([tx - 2, ty + 24, tx + 10, ty + 36], outline=NAVY, width=1, fill=RED)
        draw.rectangle([tx + 2, ty + 12, tx + 6, ty + 28], fill=RED)
        
        # Roof silhouettes (existing two + one more small roof silhouette between them)
        for rx in [bx + 50, bx + 90, bx + 130]:
            draw.polygon([(rx, by + bh - 4), (rx + 15, by + 22), (rx + 30, by + bh - 4)], fill=NAVY)

def main():
    os.makedirs("/output", exist_ok=True)
    img = Image.new("RGB", (1024, 1024), BG_COLOR)
    draw = ImageDraw.Draw(img)
    
    # 0. Frame border inset 10px
    draw.rectangle([10, 10, 1014, 1014], outline=NAVY, width=2)
    draw.rectangle([13, 13, 1011, 1011], outline=NAVY, width=1)
    
    # 1. Kicker bar y14-36
    draw.text((20, 16), "THE WORLD IN ONE DAY", fill=RED, font=get_font(SANS_BOLD, 17))
    right_text = "41 STORIES · 9 REGIONS · 27 SOURCES"
    rw = text_width(draw, right_text, get_font(SANS_BOLD, 13))
    draw.text((1004 - rw, 18), right_text, fill=NAVY, font=get_font(SANS_BOLD, 13))
    
    draw.line([16, 36, 1008, 36], fill=NAVY, width=1)
    draw.line([16, 38, 1008, 38], fill=NAVY, width=3)
    
    # 2. Date y40-110: "THURSDAY 3 DECEMBER 2026"
    date_text = "THURSDAY 3 DECEMBER 2026"
    date_font, _ = auto_fit(draw, date_text, SERIF_BOLD, 992, 70, start_size=66, min_size=30)
    dw = text_width(draw, date_text, date_font)
    date_x = 16 + (992 - dw) // 2
    draw.text((date_x, 42), date_text, fill=NAVY, font=date_font)
    
    draw.line([16, 110, 1008, 110], fill=NAVY, width=1)
    
    # 3. Sub-headline y114-138
    sub_text = "Berkshire's first morning after Buffett · Persib perfect in Asia · Drones strike Kyiv again"
    sub_font, _ = auto_fit(draw, sub_text, SERIF_ITALIC, 992, 24, start_size=20, min_size=12)
    sw = text_width(draw, sub_text, sub_font)
    sub_x = 16 + (992 - sw) // 2
    draw.text((sub_x, 114), sub_text, fill=RED, font=sub_font)
    
    draw.line([16, 139, 1008, 139], fill=NAVY, width=1)
    
    # 4. Counts strip y144-170
    box_w = 324
    box_gap = (992 - 3 * box_w) // 2
    c_boxes = [
        ("41 STORIES", "TOTAL COVERAGE"),
        ("9 REGIONS", "GLOBAL SPREAD"),
        ("27 SOURCES · 15 FIELDS", "VERIFIED CHANNELS")
    ]
    for i, (num_str, lbl_str) in enumerate(c_boxes):
        bx = 16 + i * (box_w + box_gap)
        draw.rectangle([bx, 144, bx + box_w, 170], outline=NAVY, width=1, fill=(252, 248, 238))
        font_num = get_font(SERIF_BOLD, 15)
        font_lbl = get_font(SANS_BOLD, 11)
        tx_start = bx + (box_w - text_width(draw, num_str, font_num) - text_width(draw, "   " + lbl_str, font_lbl)) // 2
        draw.text((tx_start, 149), num_str, fill=RED, font=font_num)
        nw = text_width(draw, num_str, font_num)
        draw.text((tx_start + nw + 6, 151), lbl_str, fill=NAVY, font=font_lbl)

    draw.line([16, 173, 1008, 173], fill=NAVY, width=1)
    
    # 5. Timeline strip y176-202 (Defect 1 rework)
    # Heading fixed left block 150px wide (x 16 to 166)
    draw.text((20, 180), "AROUND THE CLOCK (UTC)", fill=RED, font=get_font(SANS_BOLD, 9))
    
    timeline_entries = [
        ("01:07", "Buffett death announced"),
        ("10:00", "Persib kick off in Hanoi"),
        ("11:00", "Gaia DR4 released, Madrid"),
        ("OVERNIGHT", "Drones strike Kyiv"),
        ("ALL DAY", "Brent tops $96 — Hormuz")
    ]
    
    col_w_timeline = (1008 - 16 - 150) / 5.0
    for i, (time_part, desc_part) in enumerate(timeline_entries):
        cx = 16 + 150 + i * col_w_timeline
        c_width = int(col_w_timeline)
        
        size = 10.0
        while size >= 8.5:
            f_bold = get_font(SANS_BOLD, size)
            f_reg = get_font(SANS, size)
            w = text_width(draw, time_part, f_bold) + 3 + text_width(draw, desc_part, f_reg)
            if w <= c_width - 6:
                break
            size -= 0.25
        else:
            size = 8.5
            f_bold = get_font(SANS_BOLD, size)
            f_reg = get_font(SANS, size)
            
        tx = int(cx + 4)
        ty = 179
        draw.text((tx, ty), time_part, fill=NAVY, font=f_bold)
        tw = text_width(draw, time_part, f_bold)
        draw.text((tx + tw + 3, ty), desc_part, fill=NAVY, font=f_reg)
        
        if i > 0:
            draw.line([int(cx), 176, int(cx), 202], fill=(215, 205, 185), width=1)

    draw.line([16, 204, 1008, 204], fill=NAVY, width=2)
    
    # 6. HERO ROW y208-404: three cards, width 322, gaps 13
    hero_cards = [
        {
            "id": 1,
            "kicker": "1 · N. AMERICA · U.S. — ECONOMY",
            "tag": "DIED 1 DEC",
            "headline": "Berkshire's first morning of the Abel era",
            "summary": "Warren Buffett died on Tue 1 Dec, aged 96. Greg Abel has led Berkshire since January, so the $1.2tn group opened calmly; shares eased ~1%.",
            "source": "Morningstar",
            "badge": "CONFIRMED"
        },
        {
            "id": 2,
            "kicker": "2 · S.E. ASIA · INDONESIA — SPORT",
            "tag": "2 DEC",
            "headline": "Persib perfect: six wins from six in Asia",
            "summary": "Uilliam Barros's 30th-minute header beat Viettel 1-0 in Hanoi — six wins from six, the only 100% record of 32 clubs, a first for Indonesia.",
            "source": "Persib.co.id",
            "badge": "CONFIRMED"
        },
        {
            "id": 3,
            "kicker": "3 · EUROPE · UKRAINE — WAR",
            "tag": "2 DEC",
            "headline": "Kyiv hit again: 8 dead, embassy damaged",
            "summary": "Russian drones killed eight people in Kyiv and damaged the German embassy; six more died at a Kharkiv bus station.",
            "source": "AAP",
            "badge": "CONFIRMED"
        }
    ]
    
    hw = 322
    h_gap = 13
    for i, card in enumerate(hero_cards):
        cx = 16 + i * (hw + h_gap)
        cy = 208
        ch = 196
        draw.rectangle([cx, cy, cx + hw, cy + ch], fill=PANEL_BG, outline=NAVY, width=1)
        
        draw_hero_scene(draw, cx + 1, cy + 1, hw - 2, 78, card["id"])
        
        ky = cy + 82
        font_kicker = get_font(SANS_BOLD, 10.5)
        font_tag = get_font(SANS_BOLD, 10)
        draw.text((cx + 8, ky), card["kicker"], fill=RED, font=font_kicker)
        tag_w = text_width(draw, card["tag"], font_tag)
        draw.text((cx + hw - tag_w - 8, ky), card["tag"], fill=NAVY, font=font_tag)
        
        hy = ky + 16
        h_font, h_lines = auto_fit(draw, card["headline"], SERIF_BOLD, hw - 16, 44, start_size=21, min_size=13)
        h_line_h = h_font.getmetrics()[0] + h_font.getmetrics()[1]
        headline_drawn_lines = h_lines[:2]
        headline_height = len(headline_drawn_lines) * h_line_h
        
        for idx, line in enumerate(headline_drawn_lines):
            draw.text((cx + 8, hy + idx * h_line_h), line, fill=NAVY, font=h_font)
        
        headline_bottom = hy + headline_height
        source_row_height = 20
        available_for_summary = (cy + ch - 8) - headline_bottom - 4 - source_row_height
        
        s_font_size = 10.5
        s_line_h = 12.0
        s_lines = []
        while s_font_size >= 9.0:
            s_font = get_font(SANS, s_font_size)
            s_lines = word_wrap(draw, card["summary"], s_font, hw - 16)
            lines_to_use = s_lines[:3]
            needed_height = len(lines_to_use) * s_line_h
            if needed_height <= available_for_summary:
                break
            s_font_size -= 0.5
            s_line_h -= 0.5
        else:
            s_font_size = 9.0
            s_line_h = 10.5
            s_font = get_font(SANS, s_font_size)
            s_lines = word_wrap(draw, card["summary"], s_font, hw - 16)[:3]
        
        sy = headline_bottom + 4
        for idx, line in enumerate(s_lines[:3]):
            draw.text((cx + 8, sy + int(idx * s_line_h)), line, fill=NAVY, font=s_font)
            
        summary_bottom = sy + len(s_lines[:3]) * s_line_h
        by_row = max(int(summary_bottom + 3), cy + ch - 22)
        if by_row > cy + ch - 20:
            by_row = cy + ch - 20
            
        src_text = f"SOURCE: {card['source']}"
        draw.text((cx + 8, by_row + 2), src_text, fill=GRAY_NAVY, font=get_font(SANS, 9.5))
        draw_badge(draw, cx + hw - 8, by_row, card["badge"], get_font(SANS_BOLD, 9))

    draw.line([16, 407, 1008, 407], fill=NAVY, width=2)
    
    # 7. NUMBERS STRIP y410-450
    draw.rectangle([16, 410, 1008, 450], fill=(252, 248, 238), outline=NAVY, width=1)
    draw.text((24, 423), "THE DAY\nIN NUMBERS", fill=NAVY, font=get_font(SANS_BOLD, 11))
    
    stat_chips = [
        ("96", "BUFFETT'S AGE"),
        ("18/18", "PERSIB POINTS"),
        ("$96", "BRENT PER BARREL"),
        ("2.8 BN", "GAIA OBJECTS MAPPED"),
        ("850", "LOK SABHA SEAT CAP"),
        ("$1.5 TN", "U.S. MILITARY BUDGET ASK"),
        ("100+", "FEARED DEAD AT SEA")
    ]
    chip_x = 145
    chip_w = 120
    for num, lbl in stat_chips:
        draw.text((chip_x, 413), num, fill=RED, font=get_font(SERIF_BOLD, 19))
        lbl_font = fit_chip_label(draw, lbl, chip_w - 4, start_size=8.5, min_size=8.0)
        draw.text((chip_x, 434), lbl, fill=NAVY, font=lbl_font)
        chip_x += 122

    draw.line([16, 453, 1008, 453], fill=NAVY, width=2)
    
    # 8. CARD ROW A y456-600 and CARD ROW B y606-750
    row_a_cards = [
        {
            "id": 4,
            "kicker": "4 · S.E. ASIA · INDONESIA — UNREST",
            "tag": "2 DEC",
            "headline": "17 dead in Papua unrest",
            "summary": "Crowds torched homes, shops and vehicles in Jayapura and Paniai around the independence anniversary.",
            "source": "Reuters",
            "badge": "CONFIRMED"
        },
        {
            "id": 5,
            "kicker": "5 · E. ASIA · CHINA — POLITICS",
            "tag": "ENDS 3 DEC",
            "headline": "Kim ends Beijing visit",
            "summary": "The first North Korean state visit to China since 1982 ends in talks; Xi pledges closer economic ties.",
            "source": "AP",
            "badge": "CONFIRMED"
        },
        {
            "id": 6,
            "kicker": "6 · S.E. ASIA · INDONESIA — POLITICS",
            "tag": "2 DEC",
            "headline": "Amran No.1, Sugiono No.2",
            "summary": "The MPR set the ballot for the vacant vice presidency; both men signed an integrity pact. Vote: 11 Dec.",
            "source": "Investor.id",
            "badge": "CONFIRMED"
        },
        {
            "id": 7,
            "kicker": "7 · MIDDLE EAST · IRAN — MARKETS",
            "tag": "2 DEC",
            "headline": "Brent tops $96 on Hormuz",
            "summary": "Attacks on shipping in the Strait of Hormuz pushed Brent crude above $96 a barrel.",
            "source": "Reuters",
            "badge": "CONFIRMED"
        },
        {
            "id": 8,
            "kicker": "8 · EUROPE · ESA — SCIENCE",
            "tag": "2 DEC",
            "headline": "Gaia maps 2.8bn objects",
            "summary": "ESA's Data Release 4 maps the Milky Way in 3D: 1.5 trillion observations and 23 new dormant black holes.",
            "source": "ESA",
            "badge": "OFFICIAL"
        }
    ]
    
    row_b_cards = [
        {
            "id": 9,
            "kicker": "9 · AFRICA · MAURITANIA — DISASTER",
            "tag": "2 DEC",
            "headline": "100+ feared dead at sea",
            "summary": "IOM says a Senegal boat bound for the Canaries ran out of food and water; the toll was reported on 2 Dec.",
            "source": "UN News",
            "badge": "REPORTED"
        },
        {
            "id": 10,
            "kicker": "10 · N. AMERICA · U.S. — POLITICS",
            "tag": "2 DEC",
            "headline": "$1.5tn defence 'cannot be cut'",
            "summary": "Trump urged Congress to pass the $1.5tn fiscal 2027 military budget, citing China's spending.",
            "source": "Defense Daily",
            "badge": "REPORTED"
        },
        {
            "id": 11,
            "kicker": "11 · EUROPE · FRANCE — POLITICS",
            "tag": "2 DEC",
            "headline": "PM weighs budget without vote",
            "summary": "PM Lecornu discussed forcing the 2027 budget through without a vote — a step toward Article 49.3.",
            "source": "Reuters",
            "badge": "CONFIRMED"
        },
        {
            "id": 12,
            "kicker": "12 · EUROPE · GERMANY — DEFENCE",
            "tag": "2 DEC",
            "headline": "Germany's $7bn space shield",
            "summary": "Berlin plans a EUR 6.7bn package to boost the armed forces' space defence, German media reported.",
            "source": "Reuters",
            "badge": "REPORTED"
        },
        {
            "id": 13,
            "kicker": "13 · OCEANIA · AUSTRALIA — WEATHER",
            "tag": "2 DEC",
            "headline": "Heatwave grips the east",
            "summary": "Severe-to-extreme heat in the east; Melbourne, Adelaide, Canberra and parts of Sydney passed 30C.",
            "source": "Weatherzone",
            "badge": "CONFIRMED"
        }
    ]

    def render_small_row(cards, start_y):
        cw = 190
        c_gap = 10
        ch = 144
        for i, card in enumerate(cards):
            cx = 16 + i * (cw + c_gap)
            cy = start_y
            draw.rectangle([cx, cy, cx + cw, cy + ch], fill=PANEL_BG, outline=NAVY, width=1)
            
            draw_small_scene(draw, cx + 1, cy + 1, cw - 2, 46, card["id"])
            
            ky = cy + 49
            max_kicker_w = cw - 12
            kicker_font = fit_single_line(draw, card["kicker"], SANS_BOLD, max_kicker_w, start_size=9.5, min_size=8.0)
            draw.text((cx + 6, ky), card["kicker"], fill=RED, font=kicker_font)
            
            hy = cy + 62
            by_row = cy + ch - 18
            available_h = (by_row - 2) - hy
            
            h_font_size = 15.0
            best_h_font = None
            best_h_lines = []
            best_s_font = None
            best_s_lines = []
            best_s_line_h = 0
            
            while h_font_size >= 10.0:
                h_font = get_font(SERIF_BOLD, h_font_size)
                h_lines = word_wrap(draw, card["headline"], h_font, cw - 12)[:2]
                h_lh = h_font.getmetrics()[0] + h_font.getmetrics()[1]
                h_height = len(h_lines) * h_lh
                
                s_font_size = 9.5
                while s_font_size >= 8.5:
                    s_font = get_font(SANS, s_font_size)
                    s_line_h = s_font_size * 1.05
                    s_lines = word_wrap(draw, card["summary"], s_font, cw - 12)
                    lines_to_use = s_lines[:3]
                    s_height = len(lines_to_use) * s_line_h
                    
                    if h_height + 3 + s_height <= available_h:
                        best_h_font = h_font
                        best_h_lines = h_lines
                        best_s_font = s_font
                        best_s_lines = lines_to_use
                        best_s_line_h = s_line_h
                        break
                    s_font_size -= 0.5
                else:
                    h_font_size -= 0.5
                    continue
                break
            else:
                best_h_font = get_font(SERIF_BOLD, 10.0)
                best_h_lines = word_wrap(draw, card["headline"], best_h_font, cw - 12)[:2]
                best_s_font = get_font(SANS, 8.5)
                best_s_line_h = 9.0
                best_s_lines = word_wrap(draw, card["summary"], best_s_font, cw - 12)[:3]
            
            h_lh = best_h_font.getmetrics()[0] + best_h_font.getmetrics()[1]
            for idx, line in enumerate(best_h_lines):
                draw.text((cx + 6, hy + idx * h_lh), line, fill=NAVY, font=best_h_font)
                
            headline_bottom = hy + len(best_h_lines) * h_lh
            sy = headline_bottom + 3
            for idx, line in enumerate(best_s_lines):
                draw.text((cx + 6, sy + int(idx * best_s_line_h)), line, fill=NAVY, font=best_s_font)
                
            src_text = f"SRC: {card['source']} · {card['tag']}"
            src_font = get_font(SANS, 8.5)
            while text_width(draw, src_text, src_font) > cw - 46 and src_font.size > 7.5:
                src_font = get_font(SANS, src_font.size - 0.5)
            draw.text((cx + 6, by_row + 2), src_text, fill=GRAY_NAVY, font=src_font)
            draw_badge(draw, cx + cw - 6, by_row, card["badge"], get_font(SANS_BOLD, 8))

    render_small_row(row_a_cards, 456)
    draw.line([16, 603, 1008, 603], fill=NAVY, width=1)
    render_small_row(row_b_cards, 606)
    draw.line([16, 753, 1008, 753], fill=NAVY, width=2)
    
    # 9. BOTTOM BAND y756-932
    draw.rectangle([16, 756, 346, 932], fill=(252, 248, 238), outline=NAVY, width=1)
    draw.text((22, 762), "WHERE IT HAPPENED — PINS = STORY NUMBERS", fill=NAVY, font=get_font(SANS_BOLD, 9.5))
    
    map_box = (22, 778, 340, 924)
    draw.rectangle(map_box, fill=MAP_BG, outline=NAVY, width=1)
    
    def lonlat_to_xy(lon, lat, box):
        x0, y0, x1, y1 = box
        mw = x1 - x0
        mh = y1 - y0
        nx = (lon - (-170)) / (190 - (-170))
        ny = (78 - lat) / (78 - (-58))
        return int(x0 + nx * mw), int(y0 + ny * mh)

    LAND_COLOR = (180, 165, 140)
    continents = [
        # North America
        [(-168, 70), (-140, 70), (-60, 70), (-55, 52), (-75, 45), (-82, 30), (-92, 16), (-115, 30), (-125, 48), (-140, 60), (-168, 65)],
        # South America
        [(-80, 12), (-70, 12), (-35, -5), (-38, -15), (-55, -52), (-75, -55), (-72, -35), (-81, -5)],
        # Europe
        [(-10, 36), (35, 36), (40, 50), (60, 55), (60, 70), (25, 70), (10, 60), (-5, 58), (-10, 50)],
        # British Isles
        [(-10, 58), (2, 58), (2, 50), (-10, 50)],
        # Africa
        [(-17, 35), (35, 32), (51, 12), (40, -10), (32, -35), (18, -35), (8, -5), (-15, 15)],
        # Asia
        [(40, 70), (180, 70), (180, 40), (145, 35), (105, 20), (75, 8), (60, 25), (45, 40), (40, 55)],
        # India
        [(68, 35), (88, 35), (82, 8), (70, 8)],
        # SE Asia / Indonesia
        [(95, 6), (141, 6), (141, -9), (95, -9)],
        # Australia
        [(113, -10), (153, -10), (153, -39), (113, -39)],
        # Greenland
        [(-55, 83), (-20, 83), (-18, 60), (-55, 60)]
    ]

    for poly in continents:
        pts = [lonlat_to_xy(lon, lat, map_box) for lon, lat in poly]
        draw.polygon(pts, fill=LAND_COLOR)

    pins = [
        (1, -96, 41), (2, 106, 21), (3, 30, 50), (4, 139, -4), (5, 116, 40),
        (6, 107, -6), (7, 56, 26), (8, -13, 35), (9, -10, 21), (10, -77, 39),
        (11, -4, 49), (12, 13, 57), (13, 151, -34)
    ]
    
    font_pin = get_font(SANS_BOLD, 9)
    for pnum, plon, plat in pins:
        px, py = lonlat_to_xy(plon, plat, map_box)
        draw.ellipse([px - 8, py - 8, px + 8, py + 8], fill=WHITE)
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED)
        tw = text_width(draw, str(pnum), font_pin)
        ascent, descent = font_pin.getmetrics()
        th = ascent + descent
        draw.text((px - tw / 2, py - th / 2 - 1), str(pnum), fill=WHITE, font=font_pin)

    also_stories = [
        "14 Malaysia: officers held in drug probe — Malay Mail",
        "15 Thailand: Chud Thai joins UNESCO list — VnExpress",
        "16 Indonesia: 5.5 quake off West Sumatra — Indonesia Issue",
        "17 Philippines: rock icon Dong Abay dies at 55 — ArchipelagoExpat",
        "18 Singapore PM Wong visits Ho Chi Minh City — Malay Mail",
        "19 Japan: parliament votes new oil routes — Japan Issue",
        "20 Japan: yen at four-month low, 160.9/$ — Japan Issue",
        "21 Taiwan: Lai pushes NT$10,000 AI dividend — Taiwan News",
        "22 India: upper house takes up 850-seat bill — SCC Online",
        "23 Pakistan PM Sharif meets Putin in Moscow — JetCopter",
        "24 Chess: Gukesh draws; Sindarov leads title match — Sportstar",
        "25 Cricket: South Africa beat Bangladesh by 6 wkts — Cricbuzz",
        "26 Norway: peace prize chief denied new term — Reuters",
        "27 Poland: Tusk accuses predecessors over Pegasus — Disclosure News",
        "28 UK Parliament bans smart glasses — Newsmriti",
        "29 Estonia shuts its Russian border — Newsmriti",
        "30 Real Madrid rout Sociedad 4-0 — GMA News",
        "31 Epstein estate's $35m settlement approved — Reuters",
        "32 Epstein files bill reaches Trump's desk — Newsmriti",
        "33 U.S. top court weighs state rifle bans — Newsmriti",
        "34 Nvidia bosses face Congress over AI chips — Reuters",
        "35 El Salvador: 563 face mass gang trial — Breitbart",
        "36 Lula presses Mercosur unity at summit — Skardu Times",
        "37 DR Congo halts cobalt exports — Disclosure News",
        "38 Nigeria deletes 2.4m voter entries — AllAfrica",
        "39 Hakimi named Africa's best player — Vanguard",
        "40 Senegal asks TikTok to act on boat content — Reuters",
        "41 UN: Turk urges action on Lebanon report — Reuters"
    ]

    draw.rectangle([358, 756, 1008, 932], fill=(252, 248, 238), outline=NAVY, width=1)
    draw.text((370, 762), "ALSO ON 3 DECEMBER — 28 MORE STORIES", fill=NAVY, font=get_font(SERIF_BOLD, 15))
    draw.line([370, 775, 996, 775], fill=RED, width=2)
    
    box_inner_height = 932 - 756
    header_height = 20
    line_height = (box_inner_height - header_height) / 14.0
    font_size = line_height - 1.5
    font_also = get_font(SANS, font_size)
    
    col1 = also_stories[:14]
    col2 = also_stories[14:]
    
    def draw_column(stories, x_start, y_start):
        y = float(y_start)
        for s in stories:
            draw.text((x_start, y), s, fill=NAVY, font=font_also)
            y += line_height

    draw_column(col1, 370, 776)
    draw_column(col2, 688, 776)

    draw.line([16, 935, 1008, 935], fill=NAVY, width=2)
    
    # 10. DATE CHECK y938-976
    draw.rectangle([16, 938, 1008, 976], fill=DATE_CHECK_BG, outline=DATE_CHECK_BORDER, width=1)
    dc_text_head = "DATE CHECK — NOT FROM THIS CYCLE, SO LEFT OUT: "
    font_dc_bold = get_font(SANS_BOLD, 10)
    font_dc_reg = get_font(SANS, 10)
    
    draw.text((24, 944), dc_text_head, fill=RED, font=font_dc_bold)
    head_w = text_width(draw, dc_text_head, font_dc_bold)
    
    dc_items1 = "✕ Myanmar school-bus crash, 24 dead — 29 Nov · ✕ Alaska M7.5 quake, tsunami warning — 29 Nov"
    draw.text((24 + head_w, 944), dc_items1, fill=NAVY, font=font_dc_reg)
    
    dc_items2 = "✕ Mexico M6.8 quake — 30 Nov · ✕ Michael Caine dies at 93 — 1 Dec"
    draw.text((24, 959), dc_items2, fill=NAVY, font=font_dc_reg)

    draw.line([16, 979, 1008, 979], fill=NAVY, width=1)
    
    # 11. FOOTER y982-1014
    f_line1 = "Every story happened or was first reported in the 2-3 Dec cycle; each card shows its date. Sources are named on every story."
    f_line2 = "HOW SURE: OFFICIAL = the authority's word · CONFIRMED = two or more outlets · REPORTED = one outlet. Scenes are drawn, not photographs."
    
    font_f = get_font(SANS, 10)
    fw1 = text_width(draw, f_line1, font_f)
    fw2 = text_width(draw, f_line2, font_f)
    
    draw.text((16 + (992 - fw1) // 2, 983), f_line1, fill=NAVY, font=font_f)
    draw.text((16 + (992 - fw2) // 2, 998), f_line2, fill=NAVY, font=font_f)
    
    output_path = "/output/entry.png"
    img.save(output_path, "PNG")
    print(f"Successfully generated {output_path}")

if __name__ == "__main__":
    main()

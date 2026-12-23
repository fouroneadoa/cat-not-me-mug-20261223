#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug - stdlib-only PNG renderer."""
import math, os, random, struct, zlib

SS = 2
W = H = 1024
SW = W * SS
buf = bytearray(SW * SW * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

def blend(px, py, col, a):
    if 0 <= px < SW and 0 <= py < SW:
        i = (py * SW + px) * 3
        buf[i] = int(buf[i] * (1-a) + col[0] * a)
        buf[i+1] = int(buf[i+1] * (1-a) + col[1] * a)
        buf[i+2] = int(buf[i+2] * (1-a) + col[2] * a)

def hline(y, x0, x1, col, a=1.0):
    y = int(y*SS); x0 = max(0, int(x0*SS)); x1 = min(SW-1, int(x1*SS))
    if y < 0 or y >= SW or x1 < x0:
        return
    if a >= 1.0:
        row = bytes(col) * (x1-x0+1)
        i = (y*SW+x0)*3
        buf[i:i+len(row)] = row
    else:
        for x in range(x0, x1+1):
            blend(x, y, col, a)

def ellipse(cx, cy, rx, ry, col, a=1.0):
    for yy in range(int((cy-ry)*SS), int((cy+ry)*SS)+1):
        t = (yy/SS - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1-t*t)
        hline(yy/SS, cx-dx, cx+dx, col, a)

def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*SS), int(max(ys)*SS)+1):
        y = yy/SS; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            hline(y, xs[i], xs[i+1], col, a)

def line(x1, y1, x2, y2, w, col, a=1.0):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * SS / max(1, w*SS*0.35)))
    for i in range(n+1):
        t = i/n
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, col, a)

def curve(pts, w, col, a=1.0):
    for p, q in zip(pts, pts[1:]):
        line(p[0], p[1], q[0], q[1], w, col, a)

def rrect(x, y, w, h, r, col, a=1.0):
    poly([(x+r, y), (x+w-r, y), (x+w, y+r), (x+w, y+h-r),
          (x+w-r, y+h), (x+r, y+h), (x, y+h-r), (x, y+r)], col, a)

def grad(y0, y1, top, bot):
    for yy in range(int(y0*SS), int(y1*SS)):
        t = (yy/SS-y0)/max(1, y1-y0)
        col = tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3))
        hline(yy/SS, 0, W, col)

# tiny stroke font, unit box, for the mug label
FONT = {
 'N': [[(0,1),(0,0),(1,1),(1,0)]],
 'O': [[(0.2,0),(0.8,0),(1,0.25),(1,0.75),(0.8,1),(0.2,1),(0,0.75),(0,0.25),(0.2,0)]],
 'T': [[(0,0),(1,0)],[(0.5,0),(0.5,1)]],
 'M': [[(0,1),(0,0),(0.5,0.55),(1,0),(1,1)]],
 'E': [[(1,0),(0,0),(0,1),(1,1)],[(0,0.5),(0.75,0.5)]],
 ' ': [],
}
def text(s, x, y, size, col, w=7):
    cx = x
    for ch in s:
        for stroke in FONT.get(ch, []):
            curve([(cx+px*size*0.72, y+py*size) for px, py in stroke], w, col)
        cx += size*0.92

def validate(w, h, nbytes):
    assert (w, h) == (1024, 1024), (w, h)
    assert 0 < nbytes <= 1048576, nbytes
    return True

def scene():
    rng = random.Random(7)
    # --- one world: golden morning kitchen, light from upper left ---
    grad(0, 640, C('f7e3bd'), C('eec493'))
    grad(640, 1024, C('9a6538'), C('6f4423'))
    # window + light shaft (background layer)
    rrect(56, 52, 300, 400, 18, C('fff3cf'))
    rrect(76, 72, 260, 360, 12, C('ffe9ae'))
    circle(150, 150, 46, C('fff8dc'))
    line(206, 72, 206, 432, 14, C('c98d54')); line(76, 252, 336, 252, 14, C('c98d54'))
    rrect(44, 40, 324, 424, 20, C('b57a42'), 0.0)
    poly([(120, 452), (356, 452), (760, 1024), (300, 1024)], C('ffe6b0'), 0.20)
    # wall shelf with jars (named, quiet background)
    line(690, 210, 970, 210, 16, C('a96f3c'))
    for jx, jc in [(724, 'c96f4a'), (806, '7fa08a'), (892, 'd9a441')]:
        rrect(jx, 138, 58, 70, 10, C(jc)); rrect(jx+6, 124, 46, 16, 6, C('8a5a34'))
    # table planks + grain
    for i, py in enumerate(range(668, 1024, 72)):
        line(0, py, 1024, py-18, 5, C('5d3a1e'), 0.55)
    for _ in range(260):
        gx, gy = rng.uniform(0, 1024), rng.uniform(648, 1010)
        line(gx, gy, gx+rng.uniform(24, 90), gy+rng.uniform(-3, 3), 2, C('7c5029'), 0.35)
    ellipse(430, 902, 330, 62, C('3d2412'), 0.35)   # cat shadow
    ellipse(790, 900, 230, 46, C('3d2412'), 0.35)   # mug shadow

    orange, dark, cream = C('e8893a'), C('b85c22'), C('fff1da')
    # tail curling round the front, striped
    curve([(610, 850), (660, 910), (560, 952), (400, 950), (300, 918)], 62, orange)
    for tx, ty in [(620, 892), (540, 934), (440, 944), (350, 928)]:
        line(tx, ty-26, tx+16, ty+26, 15, dark)
    # body: haunches, torso, cream chest
    ellipse(300, 790, 150, 165, orange); ellipse(560, 790, 150, 165, orange)
    ellipse(430, 700, 205, 265, orange)
    ellipse(430, 730, 128, 205, cream)
    for sx, sy in [(268, 640), (258, 720), (592, 640), (602, 720)]:
        curve([(sx, sy), (sx+34 if sx < 430 else sx-34, sy+26)], 17, dark)
    # front leg down (prim), raised paw with a coffee drop (the tell)
    ellipse(383, 782, 34, 40, orange); rrect(352, 780, 62, 148, 30, orange); ellipse(383, 930, 52, 30, cream)
    curve([(520, 720), (586, 760), (600, 700)], 58, orange)
    ellipse(604, 688, 46, 52, cream)
    for tx in (578, 604, 630):
        line(tx, 652, tx, 680, 6, C('caa27a'))
    ellipse(604, 758, 10, 16, C('4a2a18')); ellipse(604, 800, 6, 9, C('4a2a18'), 0.8)
    for tx in (356, 383, 410):
        line(tx, 912, tx, 938, 6, C('caa27a'))

    # head: big, expression is the joke
    poly([(268, 300), (300, 118), (420, 218)], orange)          # left ear
    poly([(592, 300), (560, 118), (440, 218)], orange)          # right ear
    poly([(300, 272), (318, 168), (386, 230)], C('f4a7a0'))
    poly([(560, 272), (542, 168), (474, 230)], C('f4a7a0'))
    ellipse(430, 380, 215, 195, orange)
    ellipse(430, 462, 150, 108, cream)                          # muzzle/chin
    curve([(322, 540), (430, 578), (538, 540)], 26, C('c73e4e')); circle(430, 574, 21, C('f2c14e')); circle(430, 580, 6, C('a8761c'))
    ellipse(268, 448, 62, 52, C('f6b26b'), 0.65); ellipse(592, 448, 62, 52, C('f6b26b'), 0.65)
    for sx in (356, 430, 504):                                  # forehead stripes
        curve([(sx, 206), (sx, 244)], 16, dark)
    # wide eyes glancing UP-RIGHT, away from the mug
    for ex in (348, 512):
        ellipse(ex, 368, 62, 72, C('ffffff'))
        ellipse(ex+20, 348, 34, 44, C('3f7d4e'))
        ellipse(ex+24, 346, 15, 30, C('1c1c22'))
        circle(ex+12, 328, 11, C('ffffff')); circle(ex+32, 366, 6, C('ffffff'))
    for bx in (348, 512):                                        # smooth raised brows
        curve([(bx-48+96*t/12, 276-20*math.sin(math.pi*t/12)) for t in range(13)], 9, dark)
    poly([(408, 452), (452, 452), (430, 478)], C('e56b7a'))      # nose
    curve([(430, 478), (430, 496), (404, 508)], 7, C('8a4a3a'))
    curve([(430, 496), (456, 508)], 7, C('8a4a3a'))              # tiny flat mouth
    for sgn in (-1, 1):                                          # whiskers
        for wy, tilt in [(452, -22), (478, 0), (504, 22)]:
            line(430+sgn*70, wy, 430+sgn*238, wy+tilt, 5, C('fff8ec'), 0.9)

    # --- evidence: spill, pawprints, toppled mug (foreground) ---
    coffee = C('4a2a18')
    ellipse(742, 918, 238, 54, coffee)
    ellipse(640, 890, 130, 36, coffee); ellipse(872, 884, 110, 30, coffee)
    ellipse(742, 910, 190, 38, C('6b3d20'))
    for sx, sy, sr in [(560, 856, 13), (606, 838, 9), (930, 838, 12), (962, 884, 8), (520, 900, 8)]:
        circle(sx, sy, sr, coffee)
    for px, py, pr in [(492, 812, 22)]:  # one coffee pawprint on the cream chest  # pawprint trail to cat
        ellipse(px, py, pr, pr*0.8, coffee, 0.85)
        for dx in (-pr, -pr//3, pr//3, pr):
            circle(px+dx, py-pr-4, pr//3, coffee, 0.85)
    # mug on its side, mouth toward viewer-left, handle up-right
    curve([(880, 706), (950, 716), (968, 768), (946, 820), (882, 828)], 36, C('177e7a'))
    poly([(668, 668), (896, 700), (884, 856), (656, 824)], C('1b918b'))
    poly([(668, 668), (896, 700), (892, 744), (664, 712)], C('25a89f'))
    ellipse(662, 746, 42, 82, C('0f5f5b'))
    ellipse(662, 746, 30, 66, coffee)
    ellipse(654, 720, 12, 26, C('7a4a26'))
    text('NOT ME', 706, 748, 44, C('ffffff'), 8)
    for bx, ba in [(706, 0.55), (790, 0.45)]:                    # smooth steam curls
        curve([(bx+22*math.sin(t/22), 642-t) for t in range(0, 121, 12)], 10, C('ffffff'), ba)
    # spoon + a few beans
    curve([(880, 946), (972, 972)], 13, C('c9ccd4')); ellipse(866, 942, 30, 17, C('dde1e8'))
    for bx, by in [(596, 946), (640, 968), (980, 918)]:
        ellipse(bx, by, 15, 10, coffee); curve([(bx-10, by), (bx, by-4), (bx+10, by)], 4, C('2c190d'))
    # hand-drawn grain over everything
    for _ in range(5200):
        blend(rng.randrange(SW), rng.randrange(SW), C('ffffff') if rng.random() < 0.5 else C('40260f'), 0.05)

def save(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y*SS+dy)*SW + x*SS)*3
                for dx in range(SS):
                    i = base + dx*3
                    r += buf[i]; g += buf[i+1]; b += buf[i+2]
            n = SS*SS
            raw += bytes((r//n, g//n, b//n))
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + chunk(b'IEND', b''))
    validate(W, H, len(png))
    with open(path, 'wb') as f:
        f.write(png)
    print('entry.png', W, H, len(png), 'bytes')

if __name__ == '__main__':
    scene()
    out = os.environ.get('MAKEFUN_OUTPUT_DIR') or os.environ.get('OUT_DIR') or '/output'
    os.makedirs(out, exist_ok=True)
    save(os.path.join(out, 'entry.png'))

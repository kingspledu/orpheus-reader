import os, json, glob
from PIL import Image

ROOT = r'C:\Users\고보민\.gemini\antigravity\scratch\orpheus-reader'
SHEETS_DIR = os.path.join(ROOT, 'raw_sheets')
OUT_DIR = os.path.join(ROOT, 'illustrations')
SCENES_JSON = os.path.join(ROOT, 'data', 'scenes.json')
MANIFEST_JS = os.path.join(ROOT, 'data', 'illustrations_manifest.js')

os.makedirs(SHEETS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

def is_white_row(px, y, x0, x1, thresh=240):
    step = max(1, (x1 - x0) // 120)
    xs = range(x0, x1, step)
    white = sum(1 for x in xs if all(c >= thresh for c in px[x, y][:3]))
    return (white / max(1, len(xs))) > 0.90

def is_white_col(px, x, y0, y1, thresh=240):
    step = max(1, (y1 - y0) // 120)
    ys = range(y0, y1, step)
    white = sum(1 for y in ys if all(c >= thresh for c in px[x, y][:3]))
    return (white / max(1, len(ys))) > 0.90

def trim_white_edges(im, inset=3):
    w, h = im.size
    px = im.load()
    x0, y0, x1, y1 = 0, 0, w, h
    while x0 < x1 - 10 and is_white_col(px, x0, y0, y1): x0 += 1
    while x1 > x0 + 10 and is_white_col(px, x1 - 1, y0, y1): x1 -= 1
    while y0 < y1 - 10 and is_white_row(px, y0, x0, x1): y0 += 1
    while y1 > y0 + 10 and is_white_row(px, y1 - 1, x0, x1): y1 -= 1
    return im.crop((min(x0+inset, x1-1), min(y0+inset, y1-1), max(x1-inset, x0+1), max(y1-inset, y0+1)))

def split_2x2_right_margin(im):
    w, h = im.size
    px = im.load()
    # Reverse-scan from 89% width to completely remove right 14% watermark margin
    gx1 = int(w * 0.89)
    while gx1 > int(w * 0.65) and is_white_col(px, gx1 - 1, int(h * 0.08), int(h * 0.92)):
        gx1 -= 1
    gx0 = 0
    while gx0 < int(w * 0.10) and is_white_col(px, gx0, int(h * 0.08), int(h * 0.92)):
        gx0 += 1
    gy0 = 0
    while gy0 < int(h * 0.10) and is_white_row(px, gy0, gx0, gx1):
        gy0 += 1
    gy1 = h
    while gy1 > int(h * 0.85) and is_white_row(px, gy1 - 1, gx0, gx1):
        gy1 -= 1

    grid = im.crop((gx0, gy0, gx1, gy1))
    gw, gh = grid.size
    gpx = grid.load()
    vx = [x for x in range(int(gw * 0.43), int(gw * 0.57)) if is_white_col(gpx, x, 5, gh - 5)]
    hy = [y for y in range(int(gh * 0.43), int(gh * 0.57)) if is_white_row(gpx, y, 5, gw - 5)]
    sx = (vx[0] + vx[-1]) // 2 if vx else gw // 2
    sy = (hy[0] + hy[-1]) // 2 if hy else gh // 2

    boxes = [(0, 0, sx, sy), (sx, 0, gw, sy), (0, sy, sx, gh), (sx, sy, gw, gh)]
    return [trim_white_edges(grid.crop(b), inset=3) for b in boxes]

def run_crop():
    with open(SCENES_JSON, encoding='utf-8') as f:
        scenes = json.load(f)['scenes']

    sheet_files = sorted(glob.glob(os.path.join(SHEETS_DIR, 'sheet_*.png')))
    cropped = 0
    for sf in sheet_files:
        base = os.path.basename(sf)
        # sheet_001.png -> scenes 0..3
        num = int(base.replace('sheet_', '').replace('.png', ''))
        start_idx = (num - 1) * 4
        im = Image.open(sf).convert('RGB')
        panels = split_2x2_right_margin(im)
        for j, panel in enumerate(panels):
            idx = start_idx + j
            if idx >= len(scenes):
                break
            sid = scenes[idx]['scene_id']
            out_path = os.path.join(OUT_DIR, f'{sid}.png')
            panel.save(out_path, 'PNG', optimize=True)
            cropped += 1

    # Rebuild illustrations_manifest.js
    manifest = {}
    for s in scenes:
        sid = s['scene_id']
        if os.path.exists(os.path.join(OUT_DIR, f'{sid}.png')):
            manifest[sid] = True
    with open(MANIFEST_JS, 'w', encoding='utf-8') as f:
        f.write('window.GENERATED_SCENES = ' + json.dumps(manifest) + ';\n')
    print(f'Cropped {cropped} panels from {len(sheet_files)} sheets. Total manifest scenes: {len(manifest)}/{len(scenes)}')

if __name__ == '__main__':
    run_crop()
